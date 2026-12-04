import pytest
from labku.validate import to_number, validate_parameter, build_trend
from labku.reference_ranges import canonical_key


def p(name, value, lo=None, hi=None, conf=0.99):
    return {"name": name, "value": value, "unit": "mg/dL", "ref_low": lo, "ref_high": hi, "confidence": conf}


def test_normal_inside_range():
    assert validate_parameter(p("LDL", 90, None, 100))["status"] == "normal"


def test_attention_small_deviation():
    r = validate_parameter(p("LDL", 115, None, 100))   # 15% above
    assert r["status"] == "attention" and r["direction"] == "high"


def test_urgent_large_deviation():
    assert validate_parameter(p("LDL", 165, None, 100))["status"] == "urgent"


def test_low_value():
    r = validate_parameter(p("HDL", 30, 40, None))     # 25% below
    assert r["direction"] == "low" and r["status"] == "urgent"


def test_boundary_is_normal():
    assert validate_parameter(p("LDL", 100, None, 100))["status"] == "normal"


def test_report_range_beats_default():
    r = validate_parameter(p("Glukosa Puasa", 110, 70, 125))
    assert r["status"] == "normal" and r["range_source"] == "report"


def test_default_range_used_when_missing():
    r = validate_parameter(p("Kolesterol Total", 230))
    assert r["range_source"] == "default" and r["status"] == "attention"


def test_unknown_parameter_without_range():
    assert validate_parameter(p("Mystery marker", 5))["status"] == "unknown"


def test_missing_value_needs_verification():
    r = validate_parameter(p("LDL", None, None, 100))
    assert r["status"] == "unknown" and r["needs_verification"]


def test_low_confidence_flags_verification():
    assert validate_parameter(p("LDL", 90, None, 100, conf=0.5))["needs_verification"]


@pytest.mark.parametrize("raw,expected", [("12,5", 12.5), (" 140 ", 140.0), ("<5", 5.0), (None, None), ("abc", None), (True, None), (float("nan"), None), (float("inf"), None)])
def test_to_number(raw, expected):
    assert to_number(raw) == expected


@pytest.mark.parametrize("name,key", [("SGPT", "alt"), ("Kolesterol LDL Direct", "ldl"), ("HbA1c", "hba1c"), ("Foo", None)])
def test_aliases(name, key):
    assert canonical_key(name) == key


def test_trend_needs_two_points():
    reports = [{"report_date": "2025-01-01", "parameters": [p("LDL", 100, None, 100)]},
               {"report_date": "2025-06-01", "parameters": [p("LDL", 120, None, 100), p("HDL", 50, 40, None)]}]
    t = build_trend(reports)
    assert list(t) == ["ldl"] and t["ldl"] == [("2025-01-01", 100.0), ("2025-06-01", 120.0)]


def test_nan_range_from_empty_table_cell_is_treated_as_missing():
    r = validate_parameter({"name": "LDL", "value": 165, "ref_low": float("nan"), "ref_high": 100, "confidence": 1})
    assert r["ref_low"] is None and r["status"] == "urgent"
    # both bounds NaN must fall back to the default range, not silently become "normal"
    r2 = validate_parameter({"name": "LDL", "value": 165, "ref_low": float("nan"), "ref_high": float("nan"), "confidence": 1})
    assert r2["range_source"] == "default" and r2["status"] == "urgent"
