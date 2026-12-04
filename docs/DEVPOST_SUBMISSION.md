# Devpost fields (copy/paste)

## Project overview page
**Project name (<=60):** `LabKu: Lab Results, Explained Simply`

**Elevator pitch (<=200):**
`LabKu is an AI companion that reads your lab report, explains every result in plain language, flags what needs attention, and prepares questions to ask your doctor. It never diagnoses.`

**Thumbnail (3:2):** screenshot of the colored result cards (take it from the running app with the sample reports).

## Project details -> "About the project" (Markdown)

```markdown
## Inspiration
Lab reports are full of numbers and abbreviations like SGPT, LDL, and HbA1c that most people can't read. Doctor visits are short, so patients often leave either needlessly anxious about one slightly-off number, or unaware that a result needs follow-up. This hits older adults hardest, and the family members who help care for them from far away. We wanted something like a friend who happens to be a doctor: someone who explains the report calmly and helps you walk into the consultation prepared.

## What it does
You upload a photo or PDF of a lab report and LabKu:
- **Reads every parameter** (name, value, unit, reference range)
- **Flags results** green (normal), yellow (worth attention) or red (discuss with a doctor soon)
- **Explains each result in plain language**, in 21 languages, including Indonesian, English, Javanese and Arabic
- **Prepares 5 questions to ask your doctor**
- **Family Mode:** large text and warm wording for older readers
- **Confidence scores:** hard-to-read values are shown to the user to verify instead of being guessed
- **Chat assistant** grounded in your validated results (declines diagnosis and medicine questions)
- **Trend view** across several reports

LabKu never diagnoses and never recommends medication. It explains and prepares; the doctor decides.

## How we built it
A staged pipeline, not just a chatbot:
1. **Extraction:** a vision-capable Gemini model turns the photo/PDF into structured JSON with a per-field confidence score.
2. **Verification:** low-confidence values appear in an editable table for the user to correct.
3. **Deterministic validation:** plain Python compares each value to its reference range. Normal/abnormal is decided by inspectable, unit-tested rules, not by the LLM.
4. **Explanation:** the LLM receives only the validated numbers (no patient name, no image) and writes the explanation and doctor questions. The system prompt forbids diagnosis, medication advice and certainty claims. A rule-based fallback guarantees a complete result if the model fails.
5. **Interface:** a three-page web app (Summary, Lab Parameters, Ask the Doctor) with range bars, value-verification cards, a grounded chat assistant, Family Mode and 22 languages.

**Stack:** Python, FastAPI, vanilla JavaScript, Tailwind CSS, Lucide icons, Google Gemini API (vision + text; Claude also supported), Pillow, pytest.

## Responsible AI
- Not a diagnostic tool; disclaimer shown on every screen
- Uncertainty is shown (confidence scores, user verification)
- Critical normal/abnormal decisions are made by deterministic code, not the LLM
- Files are processed in memory and not stored by LabKu; the explanation step never receives the patient's name or the image
- All testing used synthetic lab reports
- Known limits: blurry photos, unusual layouts, reference ranges that differ between labs

## Challenges we ran into
TODO: write YOUR real experience. Ideas that match how this was built: keeping the model from drifting into diagnosis, extracting reliably from tilted or low-quality photos, deciding where the line between "code decides" and "LLM explains" should sit.

## Accomplishments that we're proud of
TODO: only list what you actually finished and measured (e.g. photo-to-explanation time, number of unit tests, languages that work).

## What we learned
TODO: your real lessons. Example: separating "what is true" (deterministic rules) from "how to say it" (LLM) made the system both safer and easier to test.

## What's next for LabKu
- Clinician review of the rule thresholds and reference ranges
- Voice mode for older users
- More regional languages
- Exportable summary for the appointment
```

## Built with (tags)
`python`, `fastapi`, `javascript`, `tailwindcss`, `gemini-api`, `google-gemini`, `llm`, `computer-vision`, `ocr`, `nlp`, `prompt-engineering`, `pillow`, `healthcare`, `responsible-ai`

## Try it out links
- Live app: TODO (Render / Hugging Face URL)
- GitHub: TODO

## Image gallery (3:2, up to 15)
1. Upload + sample selection  2. Verify table with a low-confidence row  3. Colored result cards (screenshots in docs/screenshots/)
4. Doctor questions  5. Family Mode (pick "Family mode" in the sidebar)  6. Trend chart (select all 3 samples)
7. `docs/architecture.png`

## Video
YouTube/Vimeo link, 2-4 min. See `docs/DEMO_VIDEO_SCRIPT.md`.
