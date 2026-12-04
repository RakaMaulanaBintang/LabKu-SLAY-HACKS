"""LabKu web server (FastAPI). Run:  python run.py   or   uvicorn server.main:app --reload"""
from __future__ import annotations
import glob
import json
import os
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

load_dotenv()

from labku.chat import chat_with_llm, fallback_chat
from labku.explain import STYLES, explain_with_llm, fallback_explanation
from labku.extract import extract_report
from labku.llm import get_api_key, get_model, provider
from labku.locales import CODES, LANGUAGES, strings
from labku.validate import build_trend, validate_report

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(ROOT, "web")
SAMPLES = os.path.join(ROOT, "sample_data")
MAX_UPLOAD = 10 * 1024 * 1024
ALLOWED_EXT = {"pdf", "png", "jpg", "jpeg", "webp"}

app = FastAPI(title="LabKu", version="0.2.0", docs_url="/api/docs", redoc_url=None, openapi_url="/api/openapi.json")


def has_key() -> bool:
    return bool(get_api_key())


# ------------------------------------------------------------------ models
class AnalyzeIn(BaseModel):
    reports: list[dict[str, Any]] = Field(min_length=1, max_length=6)
    language: str = "id"
    style: str = "standard"


class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=800)
    results: list[dict[str, Any]] = Field(max_length=80)
    history: list[dict[str, Any]] = Field(default_factory=list, max_length=20)
    language: str = "id"
    style: str = "standard"


def _lang(code: str) -> str:
    return code if code in CODES else "en"


def _style(s: str) -> str:
    return s if s in STYLES else "standard"


# ------------------------------------------------------------------ API
@app.get("/api/config")
def config():
    samples = []
    for f in sorted(glob.glob(os.path.join(SAMPLES, "*.json"))):
        with open(f, encoding="utf-8") as fh:
            d = json.load(fh)
        samples.append({"id": os.path.basename(f)[:-5], "date": d.get("report_date"), "lab": d.get("lab_name")})
    return {
        "ai": has_key(), "provider": provider() if has_key() else None, "model": get_model() if has_key() else None,
        "languages": [{"code": c, "native": n, "rtl": r, "ui": c in ("en", "id") or strings(c)["nav_ask"] != strings("en")["nav_ask"]}
                      for c, n, _e, r in LANGUAGES],
        "samples": samples, "max_upload_mb": MAX_UPLOAD // (1024 * 1024),
    }


@app.get("/api/locale/{code}")
def locale(code: str):
    return strings(_lang(code))


@app.get("/api/samples/{sample_id}")
def sample(sample_id: str):
    path = os.path.join(SAMPLES, os.path.basename(sample_id) + ".json")      # basename blocks path traversal
    if not os.path.isfile(path):
        raise HTTPException(404, "sample_not_found")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


@app.post("/api/extract")
async def extract(file: UploadFile = File(...)):
    if not has_key():
        raise HTTPException(503, "no_key")
    name = file.filename or ""
    ext = name.lower().rsplit(".", 1)[-1] if "." in name else ""
    if ext not in ALLOWED_EXT:
        raise HTTPException(415, "bad_type")
    data = await file.read(MAX_UPLOAD + 1)
    if len(data) > MAX_UPLOAD:
        raise HTTPException(413, "too_large")
    try:
        report = extract_report(data, name)
    except Exception as e:  # noqa: BLE001 - surface a safe message, keep details in server logs
        print("extract failed:", repr(e))
        raise HTTPException(502, "extract_failed")
    report["source"] = "pdf" if ext == "pdf" else "photo"
    report["filename"] = name
    return report


@app.post("/api/analyze")
def analyze(body: AnalyzeIn):
    lang, style = _lang(body.language), _style(body.style)
    reports = sorted(body.reports, key=lambda r: r.get("report_date") or "")
    latest = reports[-1]
    results = validate_report(latest)
    mode, warning = "rules", None
    if has_key():
        try:
            explanation, mode = explain_with_llm(results, lang, style), "ai"
        except Exception as e:  # noqa: BLE001
            print("explain failed:", repr(e))
            explanation, warning = fallback_explanation(results, lang), "ai_failed"
    else:
        explanation = fallback_explanation(results, lang)
    confs = [r["confidence"] for r in results]
    return {
        "report": {k: latest.get(k) for k in ("report_date", "lab_name", "source", "filename")},
        "results": results, "explanation": explanation, "mode": mode, "warning": warning,
        "trend": build_trend(reports),
        "stats": {"total": len(results), "avg_confidence": round(sum(confs) / len(confs), 3) if confs else 0,
                  "needs_verification": sum(1 for r in results if r["needs_verification"])},
    }


@app.post("/api/chat")
def chat(body: ChatIn):
    lang, style = _lang(body.language), _style(body.style)
    if has_key():
        try:
            return {"reply": chat_with_llm(body.message, body.results, body.history, lang, style), "mode": "ai"}
        except Exception as e:  # noqa: BLE001
            print("chat failed:", repr(e))
    return {"reply": fallback_chat(body.message, body.results, lang), "mode": "rules"}


# ------------------------------------------------------------------ frontend
@app.get("/")
def index():
    return FileResponse(os.path.join(WEB, "index.html"))


app.mount("/", StaticFiles(directory=WEB), name="web")
