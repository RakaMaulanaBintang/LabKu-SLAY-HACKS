"""Generate 3 SYNTHETIC lab reports (JSON + PNG) for the fictional 'Bu Ani'. No real patient data."""
import json
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(__file__), "..", "sample_data")

def row(name, value, unit, lo, hi, conf=0.98):
    return {"name": name, "value": value, "unit": unit, "ref_low": lo, "ref_high": hi, "confidence": conf}

REPORTS = {
    "bu_ani_2025_03": {"report_date": "2025-03-12", "lab_name": "Klinik Sehat Contoh", "parameters": [
        row("Hemoglobin", 12.8, "g/dL", 12.0, 15.5), row("Leukosit", 7.1, "10^3/uL", 4.0, 11.0),
        row("Glukosa Puasa", 98, "mg/dL", 70, 100), row("Kolesterol Total", 205, "mg/dL", None, 200),
        row("LDL", 118, "mg/dL", None, 100), row("HDL", 52, "mg/dL", 40, None),
        row("Trigliserida", 140, "mg/dL", None, 150), row("SGPT", 28, "U/L", None, 41), row("Kreatinin", 0.8, "mg/dL", 0.5, 1.1)]},
    "bu_ani_2025_09": {"report_date": "2025-09-18", "lab_name": "Klinik Sehat Contoh", "parameters": [
        row("Hemoglobin", 12.5, "g/dL", 12.0, 15.5), row("Leukosit", 6.8, "10^3/uL", 4.0, 11.0),
        row("Glukosa Puasa", 106, "mg/dL", 70, 100), row("Kolesterol Total", 226, "mg/dL", None, 200),
        row("LDL", 138, "mg/dL", None, 100), row("HDL", 47, "mg/dL", 40, None),
        row("Trigliserida", 162, "mg/dL", None, 150), row("SGPT", 31, "U/L", None, 41), row("Kreatinin", 0.9, "mg/dL", 0.5, 1.1)]},
    "bu_ani_2026_03": {"report_date": "2026-03-10", "lab_name": "Klinik Sehat Contoh", "parameters": [
        row("Hemoglobin", 11.6, "g/dL", 12.0, 15.5), row("Leukosit", 7.4, "10^3/uL", 4.0, 11.0),
        row("Glukosa Puasa", 118, "mg/dL", 70, 100), row("Kolesterol Total", 248, "mg/dL", None, 200),
        row("LDL", 165, "mg/dL", None, 100, 0.72), row("HDL", 42, "mg/dL", 40, None),
        row("Trigliserida", 188, "mg/dL", None, 150), row("SGPT", 36, "U/L", None, 41), row("Kreatinin", 0.9, "mg/dL", 0.5, 1.1)]},
}

def font(size, bold=False):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def fmt_ref(lo, hi):
    return f"{lo} - {hi}" if lo is not None and hi is not None else (f"< {hi}" if hi is not None else f"> {lo}")

def render(rep, path):
    W, H = 900, 140 + 52 * (len(rep["parameters"]) + 2)
    img = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(img)
    d.text((40, 30), rep["lab_name"].upper(), fill="#0F766E", font=font(26, True))
    d.text((40, 70), f"HASIL PEMERIKSAAN LABORATORIUM  |  Tanggal: {rep['report_date']}  |  Pasien: (contoh fiktif)", fill="#334155", font=font(15))
    y = 120
    for i, h in enumerate(["Pemeriksaan", "Hasil", "Satuan", "Nilai Rujukan"]):
        d.text((40 + [0, 330, 470, 640][i], y), h, fill="black", font=font(17, True))
    d.line((40, y + 32, W - 40, y + 32), fill="#94A3B8", width=2)
    y += 46
    for p in rep["parameters"]:
        d.text((40, y), p["name"], fill="black", font=font(17))
        d.text((370, y), str(p["value"]), fill="black", font=font(17, True))
        d.text((510, y), p["unit"], fill="#475569", font=font(16))
        d.text((680, y), fmt_ref(p["ref_low"], p["ref_high"]), fill="#475569", font=font(16))
        y += 46
    d.text((40, H - 38), "Dokumen contoh sintetis untuk demo LabKu. Bukan data pasien asli.", fill="#94A3B8", font=font(13))
    img.save(path)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, rep in REPORTS.items():
        with open(os.path.join(OUT, f"{name}.json"), "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=2, ensure_ascii=False)
        render(rep, os.path.join(OUT, f"{name}.png"))
    print("generated", list(REPORTS))
