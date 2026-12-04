"""Deterministic validation: the *code* decides normal/abnormal, never the LLM.

Status levels (heuristic, reviewable, unit-tested):
  normal     -> inside the reference range
  attention  -> outside range, but within ATTENTION_LIMIT (20%) of the nearest bound
  urgent     -> beyond ATTENTION_LIMIT of the nearest bound ("discuss with a doctor soon")
  unknown    -> value or range could not be determined
"""
from __future__ import annotations
import math
import re
from typing import Any, Optional
from .reference_ranges import PARAMS, canonical_key, normalize

ATTENTION_LIMIT = 0.20          # more than 20% beyond the bound -> red
LOW_CONFIDENCE = 0.80           # below this the user must verify the reading


def to_number(x: Any) -> Optional[float]:
    """Parse numbers like 12.5, '12,5', '<5', ' 140 '. Returns None if impossible."""
    if x is None or isinstance(x, bool):
        return None
    if isinstance(x, (int, float)):
        f = float(x)
        return None if (math.isnan(f) or math.isinf(f)) else f   # NaN from empty table cells
    s = str(x).strip().replace(",", ".")
    m = re.search(r"-?\d+(?:\.\d+)?", s)
    return float(m.group()) if m else None


def validate_parameter(p: dict) -> dict:
    name = str(p.get("name", "")).strip()
    key = canonical_key(name)
    value = to_number(p.get("value"))
    low, high = to_number(p.get("ref_low")), to_number(p.get("ref_high"))
    range_source = "report" if (low is not None or high is not None) else None

    if range_source is None and key:
        d = PARAMS[key]
        low, high = d["low"], d["high"]
        range_source = "default" if (low is not None or high is not None) else None

    unit = p.get("unit") or (PARAMS[key]["unit"] if key else "")
    conf = p.get("confidence")
    conf = float(conf) if isinstance(conf, (int, float)) and not isinstance(conf, bool) else 1.0

    status, direction, dev = "unknown", None, 0.0
    if value is not None and range_source is not None:
        if high is not None and value > high:
            direction = "high"
            dev = (value - high) / high if high else 1.0
        elif low is not None and value < low:
            direction = "low"
            dev = (low - value) / low if low else 1.0
        if direction is None:
            status = "normal"
        else:
            status = "attention" if dev <= ATTENTION_LIMIT else "urgent"

    bar = build_bar(value, low, high) if status != "unknown" else None
    return {
        "name": name, "canonical": key or normalize(name), "known": key is not None,
        "value": value, "unit": unit, "ref_low": low, "ref_high": high,
        "range_source": range_source, "status": status, "direction": direction,
        "deviation_pct": round(dev * 100, 1), "confidence": conf,
        "needs_verification": conf < LOW_CONFIDENCE or value is None, "bar": bar,
    }


def build_bar(value: float, low: Optional[float], high: Optional[float]) -> Optional[dict]:
    """Three segments for the range bar + index of the one the value falls in.
    One-sided ranges: normal / attention / urgent (same 20% rule as the status).
    Two-sided ranges: low / normal / high."""
    def r(x):
        return None if x is None else round(x, 2)
    if low is None and high is not None:
        lim = high * (1 + ATTENTION_LIMIT)
        segs = [("normal", None, high), ("attention", high, lim), ("urgent", lim, None)]
        active = 0 if value <= high else 1 if value <= lim else 2
    elif high is None and low is not None:
        lim = low * (1 - ATTENTION_LIMIT)
        segs = [("urgent", None, lim), ("attention", lim, low), ("normal", low, None)]
        active = 2 if value >= low else 1 if value >= lim else 0
    elif low is not None and high is not None:
        segs = [("low", None, low), ("normal", low, high), ("high", high, None)]
        active = 0 if value < low else 2 if value > high else 1
    else:
        return None
    return {"segments": [{"kind": k, "lo": r(a), "hi": r(b)} for k, a, b in segs], "active": active}


def validate_report(report: dict) -> list[dict]:
    return [validate_parameter(p) for p in report.get("parameters", [])]


def build_trend(reports: list[dict]) -> dict[str, list[tuple[str, float]]]:
    """Map canonical key -> [(date, value)] for parameters present in 2+ reports."""
    series: dict[str, list[tuple[str, float]]] = {}
    for r in sorted(reports, key=lambda r: r.get("report_date") or ""):
        for res in validate_report(r):
            if res["value"] is not None:
                series.setdefault(res["canonical"], []).append((r.get("report_date") or "?", res["value"]))
    return {k: v for k, v in series.items() if len(v) >= 2}


STATUS_META = {
    "normal":    {"color": "#16A34A", "bg": "#F0FDF4", "en": "Normal", "id": "Normal"},
    "attention": {"color": "#CA8A04", "bg": "#FEFCE8", "en": "Worth attention", "id": "Perlu diperhatikan"},
    "urgent":    {"color": "#DC2626", "bg": "#FEF2F2", "en": "Discuss with a doctor soon", "id": "Segera bahas dengan dokter"},
    "unknown":   {"color": "#6B7280", "bg": "#F3F4F6", "en": "Could not assess", "id": "Tidak dapat dinilai"},
}
