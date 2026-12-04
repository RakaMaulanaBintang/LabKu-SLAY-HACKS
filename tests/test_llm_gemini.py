import base64
import json

import httpx
import pytest

from labku import llm

KEY = "AQ.test-secret-key-123"


@pytest.fixture(autouse=True)
def env(monkeypatch):
    for k in ("ANTHROPIC_API_KEY", "GOOGLE_API_KEY", "GEMINI_MODEL", "GEMINI_ENDPOINT", "LABKU_PROVIDER"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("GEMINI_API_KEY", KEY)
    llm._state.update(endpoint=None, model=None)
    monkeypatch.setattr(llm.time, "sleep", lambda s: None)


def mock(monkeypatch, handler):
    calls = []

    def wrapped(request: httpx.Request):
        calls.append(request)
        return handler(request)
    monkeypatch.setattr(llm, "_http", lambda: httpx.Client(transport=httpx.MockTransport(wrapped)))
    return calls


def ok(text):
    return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": text}]}, "finishReason": "STOP"}]})


def test_provider_selection(monkeypatch):
    assert llm.provider() == "gemini"
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-x")
    assert llm.provider() == "anthropic"                 # auto prefers Anthropic when both exist
    monkeypatch.setenv("LABKU_PROVIDER", "gemini")
    assert llm.provider() == "gemini"
    monkeypatch.delenv("GEMINI_API_KEY"); monkeypatch.delenv("ANTHROPIC_API_KEY")
    assert llm.provider() is None and llm.get_api_key() is None


def test_key_is_trimmed_of_quotes_and_spaces(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", '  "AQ.abc"  ')
    assert llm.gemini_key() == "AQ.abc"


def test_studio_request_shape_with_image_and_json_mode(monkeypatch):
    calls = mock(monkeypatch, lambda r: ok('```json\n{"a": 1}\n```'))
    img = base64.b64encode(b"png").decode()
    content = [{"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": img}}, {"type": "text", "text": "extract"}]
    assert llm.complete_json("SYS", content, max_tokens=1000) == {"a": 1}
    r = calls[0]
    body = json.loads(r.content)
    assert r.url.host == "generativelanguage.googleapis.com" and r.url.path.endswith("gemini-3.6-flash:generateContent")
    assert r.headers["x-goog-api-key"] == KEY and KEY not in str(r.url)       # key only in the header
    assert body["systemInstruction"]["parts"][0]["text"] == "SYS"
    assert body["contents"][0]["parts"][0]["inlineData"] == {"mimeType": "image/jpeg", "data": img}
    assert body["generationConfig"]["responseMimeType"] == "application/json"
    assert body["generationConfig"]["maxOutputTokens"] >= 2000


def test_pdf_is_sent_as_inline_data(monkeypatch):
    calls = mock(monkeypatch, lambda r: ok("{}"))
    llm.complete_json("S", [{"type": "document", "source": {"type": "base64", "media_type": "application/pdf", "data": "QQ=="}}], 100)
    assert json.loads(calls[0].content)["contents"][0]["parts"][0]["inlineData"]["mimeType"] == "application/pdf"


def test_falls_back_to_vertex_express_when_studio_rejects_the_key(monkeypatch):
    def handler(r):
        if r.url.host == "generativelanguage.googleapis.com":
            return httpx.Response(401, json={"error": {"message": "ACCESS_TOKEN_TYPE_UNSUPPORTED"}})
        return ok('{"ok": true}')
    calls = mock(monkeypatch, handler)
    assert llm.complete_json("S", "hi") == {"ok": True}
    v = calls[1]
    assert v.url.host == "aiplatform.googleapis.com" and v.url.path.startswith("/v1/publishers/google/models/")
    assert v.url.params["key"] == KEY
    llm.complete_json("S", "again")                       # remembered: goes straight to vertex now
    assert len(calls) == 3 and calls[2].url.host == "aiplatform.googleapis.com"


def test_retired_model_falls_back_to_next_model(monkeypatch):
    def handler(r):
        return httpx.Response(404, json={"error": {"message": "model not found"}}) if "3.6" in r.url.path else ok("{}")
    calls = mock(monkeypatch, handler)
    llm.complete_json("S", "hi")
    assert any("gemini-3.5-flash" in c.url.path for c in calls)
    assert llm.get_model() == "gemini-3.5-flash"


def test_forced_model_and_endpoint(monkeypatch):
    monkeypatch.setenv("GEMINI_MODEL", "gemini-x"); monkeypatch.setenv("GEMINI_ENDPOINT", "vertex")
    calls = mock(monkeypatch, lambda r: ok("{}"))
    llm.complete_json("S", "hi")
    assert len(calls) == 1 and calls[0].url.host == "aiplatform.googleapis.com" and "gemini-x" in calls[0].url.path


def test_errors_never_leak_the_api_key(monkeypatch):
    mock(monkeypatch, lambda r: httpx.Response(400, json={"error": {"message": f"bad request for key {KEY}"}}))
    with pytest.raises(llm.LLMError) as e:
        llm.complete_json("S", "hi")
    assert KEY not in str(e.value) and "***" in str(e.value) and "400" in str(e.value)


def test_auth_failure_on_both_endpoints_raises_once_without_trying_other_models(monkeypatch):
    calls = mock(monkeypatch, lambda r: httpx.Response(403, json={"error": {"message": "API_KEY_SERVICE_BLOCKED"}}))
    with pytest.raises(llm.LLMError, match="403"):
        llm.complete_json("S", "hi")
    assert len(calls) == 2                                # studio + vertex, same model only


def test_transient_error_is_retried_once(monkeypatch):
    seq = iter([httpx.Response(503, json={"error": {"message": "overloaded"}}), ok('{"x": 1}')])
    calls = mock(monkeypatch, lambda r: next(seq))
    assert llm.complete_json("S", "hi") == {"x": 1} and len(calls) == 2


def test_thought_parts_are_skipped_and_blocked_prompts_raise(monkeypatch):
    mock(monkeypatch, lambda r: httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": "thinking...", "thought": True}, {"text": "answer"}]}}]}))
    assert llm.complete_text("S", [{"role": "user", "content": "hi"}]) == "answer"
    mock(monkeypatch, lambda r: httpx.Response(200, json={"promptFeedback": {"blockReason": "SAFETY"}}))
    with pytest.raises(llm.LLMError, match="SAFETY"):
        llm.complete_text("S", [{"role": "user", "content": "hi"}])


def test_chat_roles_are_mapped_to_gemini_roles(monkeypatch):
    calls = mock(monkeypatch, lambda r: ok("reply"))
    llm.complete_text("S", [{"role": "user", "content": "q1"}, {"role": "assistant", "content": "a1"}, {"role": "user", "content": "q2"}])
    roles = [c["role"] for c in json.loads(calls[0].content)["contents"]]
    assert roles == ["user", "model", "user"]


def test_network_failure_is_reported_safely(monkeypatch):
    def boom(r):
        raise httpx.ConnectError("dns failed for https://x?key=" + KEY)
    mock(monkeypatch, boom)
    with pytest.raises(llm.LLMError) as e:
        llm.complete_json("S", "hi")
    assert KEY not in str(e.value)
