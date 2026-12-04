"""Render docs/architecture.png (3:2) for the Devpost gallery."""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1500, 1000
def F(s, b=False):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if b else "")
    return ImageFont.truetype(p, s) if os.path.exists(p) else ImageFont.load_default()

img = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(img)
d.text((60, 40), "LabKu pipeline", fill="#0F766E", font=F(44, True))
d.text((60, 100), "The code decides normal / abnormal. The LLM only explains.", fill="#475569", font=F(24))

steps = [
    ("1  Upload", "Photo or PDF\n(processed in memory)", "#E2E8F0", "#0F172A"),
    ("2  Extract", "Vision model -> JSON\nvalue, unit, range,\nconfidence per field", "#CCFBF1", "#0F172A"),
    ("3  Verify", "Low-confidence values\nshown to the user\nfor correction", "#FEF9C3", "#0F172A"),
    ("4  Validate", "Deterministic rules\nnormal / attention / urgent\n(unit-tested code)", "#DCFCE7", "#0F172A"),
    ("5  Explain", "LLM gets validated numbers\nONLY (no name, no image)\nplain language + 5 questions", "#DBEAFE", "#0F172A"),
    ("6  Show", "Green / yellow / red cards\nFamily Mode, trends,\ndoctor questions", "#F3E8FF", "#0F172A"),
]
bw, bh, gx, gy = 400, 250, 90, 120
for i, (t, body, bg, fg) in enumerate(steps):
    col, row = i % 3, i // 3
    x, y = 60 + col * (bw + gx), 220 + row * (bh + gy)
    d.rounded_rectangle((x, y, x + bw, y + bh), 24, fill=bg, outline="#94A3B8", width=3)
    d.text((x + 28, y + 24), t, fill="#0F766E", font=F(34, True))
    d.multiline_text((x + 28, y + 90), body, fill=fg, font=F(25), spacing=10)
    if col < 2:
        ax = x + bw + 10
        d.line((ax, y + bh // 2, ax + gx - 20, y + bh // 2), fill="#0F766E", width=6)
        d.polygon([(ax + gx - 20, y + bh // 2 - 14), (ax + gx - 20, y + bh // 2 + 14), (ax + gx, y + bh // 2)], fill="#0F766E")
d.text((60, 920), "Guardrails: no diagnosis, no medication advice, uncertainty shown, synthetic test data only.", fill="#334155", font=F(24))
os.makedirs("docs", exist_ok=True)
img.save("docs/architecture.png")
