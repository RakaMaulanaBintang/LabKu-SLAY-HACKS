# LabKu - Lab results, explained simply

> *Hasil lab kamu, dijelaskan seperti oleh teman yang dokter.* Built for **SLAY HACKS 2026**.

LabKu turns a lab report (photo or PDF) into plain-language explanations, a validated overview, range bars, and ready-to-ask
questions for your doctor, plus a grounded chat assistant. **It never diagnoses and never recommends medication.**

![Pipeline](docs/architecture.png)

## Pages

| Page | What it does |
|---|---|
| **Ringkasan** (Summary) | Upload / sample presets, 4 status tiles, filterable parameter cards, 5 doctor questions |
| **Parameter Lab** | 4-step pipeline status, value verification for low-confidence readings, range bars, "what it means" + "common causes", validated data table, trend across reports |
| **Tanya Dokter** | Chat grounded in your validated results (no diagnosis), tickable 5-question checklist, copy notes |

Also: 22 languages (right-to-left Arabic included), Family Mode (large text), sidebar always visible on desktop and a menu button on mobile.

## How it works

1. **Extract** - a vision-capable model (Gemini or Claude) reads the photo/PDF into JSON (name, value, unit, range, per-field confidence).
2. **Verify** - low-confidence values get a correction card; confirming re-runs the analysis.
3. **Validate** - plain Python (`labku/validate.py`) decides normal / attention / urgent and builds the range bar. The LLM never makes this call.
4. **Explain** - the LLM receives only validated numbers (no patient name, no image) and writes explanations, common causes and doctor questions.
5. **Chat** - answers only from the validated results; diagnosis/medicine questions are politely declined.

Without an API key everything except reading uploaded files still works, using rule-based text (Indonesian/English) and the sample reports.

## Run locally

```bash
python -m venv .venv && .venv\Scripts\activate        # Mac/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt              # needs Python 3.10+
copy .env.example .env                                 # Mac/Linux: cp .env.example .env  -> add GEMINI_API_KEY (or ANTHROPIC_API_KEY)
python scripts/check_ai.py                             # optional: tests your key and shows which model works
python run.py                                          # opens http://localhost:8000
```

No Node.js needed: the compiled Tailwind CSS is included. To change the design, edit the classes in `web/js/app.js`, then:

```bash
npm install && npm run build:css      # or: npm run watch:css
```

## AI provider (Gemini or Claude)

Set **one** key in `.env`: `GEMINI_API_KEY` (Google AI Studio; keys starting with `AIza` or `AQ.`) or `ANTHROPIC_API_KEY` (`sk-ant-...`).
For Gemini, LabKu tries Google AI Studio first, then Vertex AI Express (some `AQ.` keys are Vertex keys), and falls back to older models
(`gemini-3.6-flash` -> `3.5-flash` -> `2.5-flash`) if one is retired. Override with `GEMINI_MODEL` / `GEMINI_ENDPOINT` / `LABKU_PROVIDER`.
Run `python scripts/check_ai.py` to verify your key. Secrets stay in `.env` (git-ignored) or in the host's environment settings; error messages never include the key.

## Tests

```bash
pytest -q      # 56 tests: validation, range bars, API, chat guardrails, upload limits, translations, Gemini/Claude request shapes (mocked)
```

## Deploy

Not Streamlit anymore: this is a FastAPI app, so use any Python host.
- **Render** (free): push to a public GitHub repo, *New > Blueprint*, pick the repo (uses `render.yaml`), then set `ANTHROPIC_API_KEY`.
- **Docker / Hugging Face Spaces / Railway**: a `Dockerfile` is included (set the `PORT` variable if the host requires, e.g. 7860).
- Open the URL in a private window to confirm judges can use it without logging in. Free hosts sleep when idle: open it once just before the demo.

## Project layout

```
run.py                      Start script
server/main.py              FastAPI: /api/config, /locale, /samples, /extract, /analyze, /chat + serves web/
labku/                      Core: extract, validate (+range bars), explain, chat, prompts, reference_ranges, locales, llm (Gemini + Claude)
web/                        index.html, js/app.js (3 pages), js/icons.js (Lucide), css/ (compiled Tailwind)
tailwind.config.js          Design tokens (from the supplied design files)
sample_data/                3 SYNTHETIC reports (JSON + PNG) for the fictional "Bu Ani"
tests/  scripts/  docs/     pytest suite, generators, Devpost text + video script + screenshots
```

## Languages

Explanations in 22 languages: Indonesian, English, Javanese, Sundanese, Minangkabau, Malay, Chinese, Japanese, Korean, Arabic, Hindi, Spanish,
French, German, Portuguese, Russian, Thai, Vietnamese, Turkish, Filipino, Dutch, Italian. English and Indonesian have a fully translated
interface; 11 more translate the main labels (nav, buttons, family mode) and the rest fall back to Indonesian (regional languages) or English.
Translations were written for this project and should be reviewed by native speakers. Rule-based text (no API key) exists only in Indonesian/English.

## Responsible AI and honest limitations

- Not a diagnostic tool; prompts forbid naming diseases and medication advice; the chat declines diagnosis/medicine questions.
- Uncertainty is shown (confidence per field, verification cards); safety-relevant status is deterministic and unit-tested.
- The uploaded image **is** sent to the AI provider (Google or Anthropic) so it can be read. LabKu stores nothing, but users may crop out names/IDs first.
- Fallback reference ranges and the 20% attention threshold are demo heuristics; ranges printed on the report always win. Needs clinician review.
- No rate limiting or authentication: put it behind one before any public, real-data use. Not validated by medical professionals; not a medical device.

## License
MIT
