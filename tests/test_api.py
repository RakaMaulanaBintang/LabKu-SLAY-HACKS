import io
import json
import os
import re

import pytest
from fastapi.testclient import TestClient

os.environ.pop("ANTHROPIC_API_KEY", None)
from server import main  # noqa: E402
from labku.locales import strings  # noqa: E402

client = TestClient(main.app)
ROOT = os.path.dirname(os.path.dirname(__file__))


@pytest.fixture(autouse=True)
def no_key(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setattr(main, "get_api_key", lambda: None)


def sample(name="bu_ani_2026_03"):
    return client.get(f"/api/samples/{name}").json()


def test_config_lists_languages_and_samples():
    c = client.get("/api/config").json()
    assert c["ai"] is False and len(c["languages"]) >= 22 and len(c["samples"]) == 3
    assert any(l["code"] == "ar" and l["rtl"] for l in c["languages"])


def test_locale_endpoint_and_unknown_code_falls_back():
    assert client.get("/api/locale/id").json()["nav_ask"] == "Tanya Dokter"
    assert client.get("/api/locale/xx").json()["nav_ask"] == "Ask the Doctor"


def test_sample_path_traversal_is_blocked():
    assert client.get("/api/samples/..%2F..%2Frequirements").status_code == 404


def test_analyze_rules_mode_returns_complete_payload():
    r = client.post("/api/analyze", json={"reports": [sample()], "language": "id", "style": "standard"}).json()
    assert r["mode"] == "rules" and r["stats"]["total"] == 9
    assert len(r["explanation"]["questions_for_doctor"]) == 5
    assert all(q["question"] for q in r["explanation"]["questions_for_doctor"])
    ldl = next(x for x in r["results"] if x["name"] == "LDL")
    assert ldl["status"] == "urgent" and ldl["needs_verification"]
    assert ldl["bar"]["active"] == 2 and len(ldl["bar"]["segments"]) == 3
    assert r["stats"]["needs_verification"] == 1


def test_analyze_picks_latest_report_and_builds_trend():
    reps = [sample("bu_ani_2026_03"), sample("bu_ani_2025_03"), sample("bu_ani_2025_09")]
    r = client.post("/api/analyze", json={"reports": reps}).json()
    assert r["report"]["report_date"] == "2026-03-10"
    assert len(r["trend"]["ldl"]) == 3 and r["trend"]["ldl"][0][0] == "2025-03-12"


def test_analyze_validates_input():
    assert client.post("/api/analyze", json={"reports": []}).status_code == 422


def test_analyze_uses_llm_when_available_and_falls_back_on_error(monkeypatch):
    monkeypatch.setattr(main, "get_api_key", lambda: "k")
    monkeypatch.setattr(main, "explain_with_llm", lambda res, lang, style: {"summary": "S", "parameters": [], "questions_for_doctor": []})
    ok = client.post("/api/analyze", json={"reports": [sample()]}).json()
    assert ok["mode"] == "ai" and ok["explanation"]["summary"] == "S"

    def boom(*a, **k):
        raise RuntimeError("down")
    monkeypatch.setattr(main, "explain_with_llm", boom)
    bad = client.post("/api/analyze", json={"reports": [sample()]}).json()
    assert bad["mode"] == "rules" and bad["warning"] == "ai_failed" and bad["explanation"]["summary"]


def test_extract_requires_key_and_checks_type_and_size(monkeypatch):
    f = {"file": ("a.png", io.BytesIO(b"x"), "image/png")}
    assert client.post("/api/extract", files=f).status_code == 503
    monkeypatch.setattr(main, "get_api_key", lambda: "k")
    assert client.post("/api/extract", files={"file": ("a.exe", io.BytesIO(b"x"), "application/octet-stream")}).status_code == 415
    monkeypatch.setattr(main, "MAX_UPLOAD", 10)
    assert client.post("/api/extract", files={"file": ("a.png", io.BytesIO(b"x" * 50), "image/png")}).status_code == 413


def test_chat_fallback_answers_about_a_named_test_and_declines_diagnosis():
    res = client.post("/api/analyze", json={"reports": [sample()]}).json()["results"]
    a = client.post("/api/chat", json={"message": "Apa arti LDL saya?", "results": res, "language": "id"}).json()
    assert "LDL" in a["reply"] and a["mode"] == "rules"
    b = client.post("/api/chat", json={"message": "Apakah saya kena diabetes? Obat apa?", "results": res, "language": "id"}).json()
    assert "tidak bisa mendiagnosis" in b["reply"]
    c = client.post("/api/chat", json={"message": "x" * 900, "results": res}).status_code
    assert c == 422


def test_chat_alias_matching_uses_whole_words():
    res = client.post("/api/analyze", json={"reports": [sample()]}).json()["results"]
    # "pasti" contains "ast" (an alias of SGOT/AST) but must not be treated as naming that test
    r = client.post("/api/chat", json={"message": "Apakah ini pasti berbahaya?", "results": res, "language": "id"}).json()["reply"]
    assert "SGOT" not in r and "enzim" not in r
    assert "Kolesterol Total" in client.post("/api/chat", json={"message": "jelaskan kolesterol total", "results": res}).json()["reply"]


def test_frontend_is_served():
    assert "LabKu" in client.get("/").text
    assert client.get("/js/app.js").status_code == 200 and client.get("/css/tailwind.css").status_code == 200


def test_every_translation_key_used_by_the_frontend_exists():
    js = open(os.path.join(ROOT, "web", "js", "app.js"), encoding="utf-8").read()
    used = set(re.findall(r"\bt\('([a-z0-9_]+)'", js)) | set(re.findall(r"\bt\(\{[^}]*\}\[[^\]]*\] \|\| '([a-z_]+)'\)", js))
    used.discard("z_")   # dynamic: t('z_' + segment.kind) -> every kind build_bar can emit must exist
    used |= {"src_pdf", "src_photo", "src_sample", "z_normal", "z_attention", "z_urgent", "z_low", "z_high"}
    en, idn = strings("en"), strings("id")
    missing = sorted(k for k in used if k not in en or k not in idn)
    assert missing == []


def test_full_flow_with_gemini_provider(monkeypatch):
    """Upload -> extract -> analyze -> chat, all through the Gemini code path (HTTP mocked)."""
    import httpx
    from PIL import Image
    from labku import llm

    monkeypatch.setenv("GEMINI_API_KEY", "AQ.fake-key")
    monkeypatch.setattr(main, "get_api_key", llm.get_api_key)
    llm._state.update(endpoint=None, model=None)
    seen = []

    def handler(request: httpx.Request):
        body = json.loads(request.content)
        system = body["systemInstruction"]["parts"][0]["text"]
        seen.append(system[:40])
        if "data-extraction engine" in system:
            assert any("inlineData" in p for p in body["contents"][0]["parts"])        # the image really was sent
            out = {"report_date": "2026-05-01", "lab_name": "Lab X", "patient_name": "Jane Doe", "parameters": [
                {"name": "LDL", "value": 150, "unit": "mg/dL", "ref_low": None, "ref_high": 100, "confidence": 0.95}]}
        elif "calm, kind health-literacy" in system:
            sent = body["contents"][0]["parts"][0]["text"]
            assert "Jane" not in sent and "patient_name" not in sent                   # no identifiers reach the explainer
            out = {"summary": "Ringkasan AI", "parameters": [{"name": "LDL", "explanation": "Penjelasan AI", "causes": "Sebab AI"}],
                   "questions_for_doctor": [{"topic": "LDL", "question": "Q-AI 1"}]}
        else:
            return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": "Jawaban asisten"}]}}]})
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": json.dumps(out)}]}}]})

    monkeypatch.setattr(llm, "_http", lambda: httpx.Client(transport=httpx.MockTransport(handler)))

    buf = io.BytesIO(); Image.new("RGB", (40, 40), "white").save(buf, "PNG")
    rep = client.post("/api/extract", files={"file": ("lab.png", buf.getvalue(), "image/png")}).json()
    assert rep["parameters"][0]["name"] == "LDL" and "patient_name" not in rep and rep["source"] == "photo"

    cfg = client.get("/api/config").json()
    assert cfg["ai"] and cfg["provider"] == "gemini"

    a = client.post("/api/analyze", json={"reports": [rep], "language": "id"}).json()
    assert a["mode"] == "ai" and a["explanation"]["summary"] == "Ringkasan AI"
    assert a["explanation"]["parameters"][0]["causes"] == "Sebab AI"
    assert len(a["explanation"]["questions_for_doctor"]) == 5          # padded from the fallback to always give 5

    c = client.post("/api/chat", json={"message": "halo", "results": a["results"], "language": "id"}).json()
    assert c == {"reply": "Jawaban asisten", "mode": "ai"}
    assert len(seen) == 3
