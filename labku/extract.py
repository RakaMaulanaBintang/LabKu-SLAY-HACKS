"""Stage 1: vision extraction (photo/PDF -> structured JSON)."""
from __future__ import annotations
import base64
import io
from PIL import Image
from .llm import complete_json
from .prompts import EXTRACTION_SYSTEM

MAX_SIDE = 2000
MAX_BYTES = 4_500_000  # API image limit is ~5 MB


def prepare_image(data: bytes) -> tuple[bytes, str]:
    """Downscale / re-encode big photos so they fit API limits. Returns (bytes, media_type)."""
    img = Image.open(io.BytesIO(data))
    img = img.convert("RGB")
    if max(img.size) > MAX_SIDE:
        img.thumbnail((MAX_SIDE, MAX_SIDE))
    quality = 90
    while True:
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=quality)
        if buf.tell() <= MAX_BYTES or quality <= 40:
            return buf.getvalue(), "image/jpeg"
        quality -= 15


def build_content(data: bytes, filename: str) -> list[dict]:
    ext = filename.lower().rsplit(".", 1)[-1] if "." in filename else ""
    if ext == "pdf":
        block = {"type": "document", "source": {
            "type": "base64", "media_type": "application/pdf",
            "data": base64.standard_b64encode(data).decode()}}
    elif ext in {"jpg", "jpeg", "png", "webp", "gif"}:
        img_bytes, mt = prepare_image(data)
        block = {"type": "image", "source": {
            "type": "base64", "media_type": mt,
            "data": base64.standard_b64encode(img_bytes).decode()}}
    else:
        raise ValueError(f"Unsupported file type: .{ext}")
    return [block, {"type": "text", "text": "Extract this lab report as JSON following the schema."}]


def sanitize_report(raw: dict) -> dict:
    """Keep only expected fields; drop anything that could be personal data."""
    params = []
    for p in raw.get("parameters", []) or []:
        if not isinstance(p, dict) or not p.get("name"):
            continue
        params.append({
            "name": str(p.get("name")).strip(),
            "value": p.get("value"),
            "unit": p.get("unit"),
            "ref_low": p.get("ref_low"),
            "ref_high": p.get("ref_high"),
            "confidence": p.get("confidence", 1.0),
        })
    return {"report_date": raw.get("report_date"), "lab_name": raw.get("lab_name"), "parameters": params}


def extract_report(data: bytes, filename: str) -> dict:
    raw = complete_json(EXTRACTION_SYSTEM, build_content(data, filename), max_tokens=4000)
    return sanitize_report(raw)
