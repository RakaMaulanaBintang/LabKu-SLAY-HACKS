"""Stage 4: LLM explanation of ALREADY-VALIDATED results (+ offline rule-based fallback)."""
from __future__ import annotations
import json
from .llm import complete_json
from .locales import ENGLISH
from .prompts import EXPLAIN_SYSTEM
from .reference_ranges import PARAMS

STYLES = ["standard", "simple", "family"]
_FALLBACK_ID = {"id", "jv", "su", "ms", "min"}   # rule-based text is Indonesian for these, English otherwise


def _payload_row(r: dict) -> dict:
    return {k: r[k] for k in ("name", "value", "unit", "ref_low", "ref_high", "status", "direction", "needs_verification")}


def explain_with_llm(results: list[dict], language: str, style: str) -> dict:
    """`language` is a code from labku.locales. Only validated, de-identified numbers are sent."""
    request = {"language": ENGLISH.get(language, "English"), "style": style, "results": [_payload_row(r) for r in results]}
    out = complete_json(EXPLAIN_SYSTEM, json.dumps(request, ensure_ascii=False), max_tokens=4500)
    return normalize_explanation(out, results, language)


def _topic_for(question: str, results: list[dict]) -> str:
    q = question.lower()
    for r in results:
        if r["name"].lower() in q:
            return r["name"]
    return ""


def normalize_explanation(out: dict, results: list[dict], language: str) -> dict:
    """Guarantee a complete, well-formed structure even if the model drifted."""
    fb = fallback_explanation(results, language)
    fb_p = {p["name"]: p for p in fb["parameters"]}
    got = {p.get("name"): p for p in out.get("parameters", []) if isinstance(p, dict)}
    params = []
    for r in results:
        g, f = got.get(r["name"], {}), fb_p[r["name"]]
        params.append({"name": r["name"], "explanation": str(g.get("explanation") or f["explanation"]),
                       "causes": str(g.get("causes") or f["causes"])})
    qs = []
    for q in out.get("questions_for_doctor", []):
        if isinstance(q, str) and q.strip():
            qs.append({"topic": _topic_for(q, results), "question": q.strip()})
        elif isinstance(q, dict) and str(q.get("question", "")).strip():
            qs.append({"topic": str(q.get("topic", "")).strip(), "question": str(q["question"]).strip()})
    qs = qs[:5]
    have = {q["question"] for q in qs}
    for q in fb["questions_for_doctor"]:
        if len(qs) >= 5:
            break
        if q["question"] not in have:
            qs.append(q)
    return {"summary": str(out.get("summary") or fb["summary"]), "parameters": params, "questions_for_doctor": qs}


# ---------------------------------------------------------------- offline fallback
_T = {
    "en": {
        "normal": "Your result is within the reference range.",
        "high": "Your result is above the reference range. This is often related to everyday factors, which only your doctor can sort out.",
        "low": "Your result is below the reference range. This can be related to many everyday factors, which only your doctor can sort out.",
        "unknown": "We could not assess this result automatically. Please check it against the paper report.",
        "verify": " Please double-check this reading against your paper report.",
        "causes_none": "Only your doctor can tell what is behind this value.",
        "summary": "{n} results were read. {ok} are in the normal range and {bad} are outside it. This is an explanation, not a diagnosis. Please review it with your doctor.",
        "q_param": "My {name} is {dir} - what could explain this, and does it need follow-up?",
        "q_general": [("Priorities", "Which of these results matter most for me right now?"),
                      ("Repeat tests", "Should I repeat any of these tests, and when?"),
                      ("Medicines & habits", "Do my medications or daily habits affect these results?"),
                      ("Lifestyle", "Which everyday changes would you suggest for me?"),
                      ("Follow-up", "When should I come back for a check-up?")],
        "high_w": "high", "low_w": "low",
    },
    "id": {
        "normal": "Hasil Anda berada dalam rentang normal.",
        "high": "Hasil Anda di atas rentang normal. Ini sering berkaitan dengan hal sehari-hari; hanya dokter yang bisa memastikan penyebabnya.",
        "low": "Hasil Anda di bawah rentang normal. Ini bisa berkaitan dengan banyak hal sehari-hari; hanya dokter yang bisa memastikan penyebabnya.",
        "unknown": "Hasil ini tidak dapat dinilai otomatis. Mohon cocokkan dengan hasil lab kertas Anda.",
        "verify": " Mohon cek ulang angka ini dengan hasil lab kertas Anda.",
        "causes_none": "Hanya dokter yang bisa memastikan penyebab nilai ini.",
        "summary": "Ada {n} hasil yang terbaca. {ok} berada di rentang normal dan {bad} di luar rentang. Ini penjelasan, bukan diagnosis. Mohon bahas dengan dokter.",
        "q_param": "{name} saya {dir} - apa kemungkinan penyebabnya, dan perlukah tindak lanjut?",
        "q_general": [("Prioritas", "Hasil mana yang paling penting untuk saya saat ini?"),
                      ("Ulang tes", "Apakah ada pemeriksaan yang perlu diulang, dan kapan?"),
                      ("Obat & kebiasaan", "Apakah obat atau kebiasaan harian saya memengaruhi hasil ini?"),
                      ("Gaya hidup", "Perubahan kebiasaan apa yang Dokter sarankan untuk saya?"),
                      ("Kontrol", "Kapan saya perlu kontrol kembali?")],
        "high_w": "tinggi", "low_w": "rendah",
    },
}


def fallback_explanation(results: list[dict], language: str) -> dict:
    """Rule-based explanation from the glossary (Demo mode / LLM failure).
    Indonesian for id/jv/su/ms/min, English for every other language."""
    L = "id" if language in _FALLBACK_ID else "en"
    t = _T[L]
    params, bad = [], [r for r in results if r["status"] in ("attention", "urgent")]
    for r in results:
        d = PARAMS.get(r["canonical"], {})
        text = t["unknown"] if r["status"] == "unknown" else t["normal"] if r["status"] == "normal" else t[r["direction"]]
        if r["needs_verification"]:
            text += t["verify"]
        params.append({"name": r["name"], "explanation": (d.get(L, "") + " " + text).strip(),
                       "causes": d.get("c", {}).get(L, t["causes_none"])})
    qs = []
    for r in bad[:5]:
        val = f"{r['value']:g} {r['unit'] or ''}".strip()
        qs.append({"topic": f"{r['name']} · {val}",
                   "question": t["q_param"].format(name=r["name"], dir=t["high_w"] if r["direction"] == "high" else t["low_w"])})
    for topic, q in t["q_general"]:
        if len(qs) >= 5:
            break
        qs.append({"topic": topic, "question": q})
    ok = sum(1 for r in results if r["status"] == "normal")
    return {"summary": t["summary"].format(n=len(results), ok=ok, bad=len(bad)), "parameters": params, "questions_for_doctor": qs}
