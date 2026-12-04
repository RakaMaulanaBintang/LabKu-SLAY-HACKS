import glob, json, os
from labku.llm import parse_json_loose
from labku.extract import sanitize_report
from labku.validate import validate_report
from labku.explain import fallback_explanation, normalize_explanation

SAMPLES = sorted(glob.glob(os.path.join(os.path.dirname(__file__), "..", "sample_data", "*.json")))


def test_parse_json_with_fences_and_prose():
    assert parse_json_loose('```json\n{"a": 1}\n```') == {"a": 1}
    assert parse_json_loose('Here you go: {"a": 2} thanks') == {"a": 2}


def test_sanitize_drops_patient_identifiers():
    raw = {"patient_name": "Jane Doe", "report_date": "2026-01-01", "parameters": [{"name": "LDL", "value": 1, "patient_id": "X1"}]}
    clean = sanitize_report(raw)
    assert "patient_name" not in clean and "patient_id" not in clean["parameters"][0]


def test_samples_validate_and_fallback_is_complete():
    assert SAMPLES
    for f in SAMPLES:
        rep = json.load(open(f, encoding="utf-8"))
        res = validate_report(rep)
        for lang in ("id", "en", "jv", "ja", "ar"):
            exp = fallback_explanation(res, lang)
            assert len(exp["questions_for_doctor"]) == 5
            assert {p["name"] for p in exp["parameters"]} == {r["name"] for r in res}


def test_normalize_fills_gaps_when_llm_is_incomplete():
    rep = json.load(open(SAMPLES[-1], encoding="utf-8"))
    res = validate_report(rep)
    out = normalize_explanation({"summary": "", "parameters": [], "questions_for_doctor": ["Q1"]}, res, "en")
    assert len(out["questions_for_doctor"]) == 5 and all(p["explanation"] for p in out["parameters"])


def test_latest_sample_flags_ldl_urgent_and_low_confidence():
    rep = json.load(open([f for f in SAMPLES if "2026" in f][0], encoding="utf-8"))
    by = {r["name"]: r for r in validate_report(rep)}
    assert by["LDL"]["status"] == "urgent" and by["LDL"]["needs_verification"]
    assert by["HDL"]["status"] == "normal"


def test_locales_cover_many_languages_and_fall_back():
    from labku.locales import CODES, strings
    assert len(CODES) >= 20
    en = strings("en")
    for code in CODES:
        s = strings(code)
        assert set(s) == set(en)          # every key present (fallback fills gaps)
        assert all(v for v in s.values())
    assert strings("ja")["s1"] != en["s1"]                 # translated UI
    assert strings("su")["nav_ask"] == strings("id")["nav_ask"]   # regional languages fall back to Indonesian
    assert strings("it")["nav_ask"] == en["nav_ask"]         # others fall back to English
