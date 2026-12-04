"""LLM access for LabKu: Anthropic Claude OR Google Gemini, chosen from the API key that is set.

Environment:
  ANTHROPIC_API_KEY            -> use Claude
  GEMINI_API_KEY (or GOOGLE_API_KEY) -> use Gemini
  LABKU_PROVIDER=auto|anthropic|gemini   (auto: Anthropic if its key is set, otherwise Gemini)
  LABKU_MODEL                  -> Claude model id
  GEMINI_MODEL                 -> force one Gemini model id (default: try a list, newest first)
  GEMINI_ENDPOINT=auto|studio|vertex   (auto tries Google AI Studio, then Vertex AI Express)
"""
from __future__ import annotations
import json
import os
import re
import time

import httpx

DEFAULT_MODEL = "claude-sonnet-5-5"
GEMINI_MODELS = ["gemini-3.6-flash", "gemini-3.5-flash", "gemini-2.5-flash"]   # tried in order on 404
STUDIO_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
VERTEX_URL = "https://aiplatform.googleapis.com/v1/publishers/google/models/{model}:generateContent"


class LLMError(RuntimeError):
    """Raised for provider errors. Messages never contain the API key."""


# ------------------------------------------------------------------ provider selection
def _env_key(*names: str):
    for n in names:
        v = (os.getenv(n) or "").strip().strip("\"'")
        if v:
            return v
    return None


def anthropic_key():
    return _env_key("ANTHROPIC_API_KEY")


def gemini_key():
    return _env_key("GEMINI_API_KEY", "GOOGLE_API_KEY")


def provider():
    """'anthropic', 'gemini' or None (no key -> rule-based mode)."""
    forced = os.getenv("LABKU_PROVIDER", "auto").strip().lower()
    if forced == "anthropic":
        return "anthropic" if anthropic_key() else None
    if forced == "gemini":
        return "gemini" if gemini_key() else None
    if anthropic_key():
        return "anthropic"
    return "gemini" if gemini_key() else None


def get_api_key():
    p = provider()
    return anthropic_key() if p == "anthropic" else gemini_key() if p == "gemini" else None


def get_model() -> str:
    if provider() == "gemini":
        return os.getenv("GEMINI_MODEL") or _state["model"] or GEMINI_MODELS[0]
    return os.getenv("LABKU_MODEL", DEFAULT_MODEL)


def parse_json_loose(text: str) -> dict:
    """Parse a JSON object from model output, tolerating ```json fences and stray prose."""
    t = text.strip()
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t, flags=re.IGNORECASE)
    try:
        return json.loads(t)
    except json.JSONDecodeError:
        start, end = t.find("{"), t.rfind("}")
        if start != -1 and end > start:
            return json.loads(t[start:end + 1])
        raise


# ------------------------------------------------------------------ Anthropic
def get_client():
    import anthropic
    key = anthropic_key()
    if not key:
        raise RuntimeError("ANTHROPIC_API_KEY is not set")
    return anthropic.Anthropic(api_key=key)


# ------------------------------------------------------------------ Gemini (REST)
_state = {"endpoint": None, "model": None}      # remembers what worked, to avoid retrying every call


def _http() -> httpx.Client:
    return httpx.Client(timeout=httpx.Timeout(120.0, connect=15.0))


def _parts(content) -> list[dict]:
    """Convert Anthropic-style content (str or [{'type': image|document|text}]) to Gemini parts."""
    if isinstance(content, str):
        return [{"text": content}]
    parts = []
    for b in content:
        if b.get("type") == "text":
            parts.append({"text": b["text"]})
        elif b.get("type") in ("image", "document"):
            src = b["source"]
            parts.append({"inlineData": {"mimeType": src["media_type"], "data": src["data"]}})
    return parts


def _gemini_text(data: dict) -> str:
    fb = data.get("promptFeedback", {})
    cands = data.get("candidates") or []
    if not cands:
        raise LLMError(f"gemini returned no answer (blocked: {fb.get('blockReason', 'unknown')})")
    parts = cands[0].get("content", {}).get("parts", [])
    text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
    if not text.strip():
        raise LLMError(f"gemini returned empty text (finish: {cands[0].get('finishReason', 'unknown')})")
    return text


def _err(r: httpx.Response, key: str) -> str:
    try:
        msg = r.json().get("error", {}).get("message", "") or r.text
    except Exception:  # noqa: BLE001
        msg = r.text
    return str(msg).replace(key, "***")[:240]


def _send(client: httpx.Client, ep: str, model: str, key: str, body: dict) -> httpx.Response:
    url = (STUDIO_URL if ep == "studio" else VERTEX_URL).format(model=model)
    headers, params = {"Content-Type": "application/json"}, None
    if ep == "studio":
        headers["x-goog-api-key"] = key            # header, so the key stays out of URLs and logs
    else:
        params = {"key": key}                      # Vertex AI Express requires ?key=
    for attempt in (0, 1):
        try:
            r = client.post(url, headers=headers, params=params, json=body)
        except httpx.HTTPError as e:
            raise LLMError(f"gemini network error: {type(e).__name__}") from None
        if r.status_code in (429, 500, 503) and attempt == 0:
            time.sleep(1.5)
            continue
        return r
    return r


def _gemini_generate(body: dict) -> str:
    key = gemini_key()
    if not key:
        raise LLMError("GEMINI_API_KEY is not set")
    forced_model = os.getenv("GEMINI_MODEL")
    models = [forced_model] if forced_model else list(GEMINI_MODELS)
    if _state["model"] in models:
        models.remove(_state["model"]); models.insert(0, _state["model"])
    forced_ep = os.getenv("GEMINI_ENDPOINT", "auto").strip().lower()
    endpoints = [forced_ep] if forced_ep in ("studio", "vertex") else ["studio", "vertex"]
    if _state["endpoint"] in endpoints:
        endpoints.remove(_state["endpoint"]); endpoints.insert(0, _state["endpoint"])
    last: LLMError | None = None
    with _http() as client:
        for model in models:
            model_missing = False
            for ep in endpoints:
                r = _send(client, ep, model, key, body)
                if r.status_code == 200:
                    _state.update(endpoint=ep, model=model)
                    return _gemini_text(r.json())
                last = LLMError(f"gemini {r.status_code} ({ep}, {model}): {_err(r, key)}")
                if r.status_code in (401, 403):
                    continue                       # wrong endpoint for this key type -> try the other one
                if r.status_code == 404:
                    model_missing = True           # model retired/unknown -> try the next model
                    continue
                raise last                         # 400/429/5xx: retrying elsewhere will not help
            if not model_missing:
                break                              # auth failed on every endpoint; other models will not fix it
    raise last or LLMError("gemini request failed")


def _gen_config(max_tokens: int, json_mode: bool) -> dict:
    # Gemini 3 models "think" and thinking tokens count toward the limit, so leave generous room.
    cfg = {"maxOutputTokens": max(max_tokens * 2, 4096), "temperature": 0.2 if json_mode else 0.4}
    if json_mode:
        cfg["responseMimeType"] = "application/json"
    return cfg


# ------------------------------------------------------------------ public API
def complete_json(system: str, content, max_tokens: int = 3000) -> dict:
    if provider() == "gemini":
        body = {"systemInstruction": {"parts": [{"text": system}]},
                "contents": [{"role": "user", "parts": _parts(content)}],
                "generationConfig": _gen_config(max_tokens, True)}
        return parse_json_loose(_gemini_generate(body))
    client = get_client()
    msg = client.messages.create(model=get_model(), max_tokens=max_tokens, system=system,
                                 messages=[{"role": "user", "content": content}])
    return parse_json_loose("".join(b.text for b in msg.content if getattr(b, "type", "") == "text"))


def complete_text(system: str, messages: list[dict], max_tokens: int = 500) -> str:
    if provider() == "gemini":
        body = {"systemInstruction": {"parts": [{"text": system}]},
                "contents": [{"role": "model" if m["role"] == "assistant" else "user", "parts": [{"text": m["content"]}]} for m in messages],
                "generationConfig": _gen_config(max_tokens, False)}
        return _gemini_generate(body)
    client = get_client()
    msg = client.messages.create(model=get_model(), max_tokens=max_tokens, system=system, messages=messages)
    return "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
