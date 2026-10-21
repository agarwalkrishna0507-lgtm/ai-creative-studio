# PPT Outline — JECRC CSE Industrial Training Presentation
## AI Creative Studio

> **Placeholders — fill in, do not invent:** Student: [STUDENT NAME] ·
> Roll Number: [ROLL NUMBER] · Coordinator: [COORDINATOR NAME] ·
> Training dates: [START DATE] – [END DATE] · Organization: IBM SkillsBuild
>
> **Vision / Mission & CO1–CO6:** The institutional Vision/Mission text and
> the CO1–CO6 course-outcome statements were **not supplied** with this
> project. Copy them **verbatim** from the official JECRC CSE college
> template into the slides/sections marked below — do not paraphrase or
> fabricate them.
> - Slide/section: *Institutional Vision & Mission* → [PASTE EXACT TEXT FROM COLLEGE TEMPLATE]
> - Slide/section: *Course Outcomes CO1–CO6* → [PASTE EXACT CO1, CO2, CO3, CO4, CO5, CO6 FROM COLLEGE TEMPLATE]

## Slide list

1. **Title** — AI Creative Studio; [STUDENT NAME], [ROLL NUMBER]; JECRC CSE Industrial Training; IBM SkillsBuild.
2. **Institutional Vision & Mission** — [PASTE EXACT TEXT FROM COLLEGE TEMPLATE].
3. **Course Outcomes CO1–CO6** — [PASTE EXACT TEXT FROM COLLEGE TEMPLATE].
4. **Course & Organization Profile** — IBM SkillsBuild; *Generative AI Essentials: Using LLMs to Work with Data*; what the course covers.
5. **Introduction & Problem Statement** — scattered AI tools, no integrated beginner product, LLM integration is rarely taught end-to-end.
6. **Background / State-of-the-Art Comparison** — online removers vs. desktop editors vs. local LLMs vs. notebooks vs. this project (table from PROJECT_REPORT.md).
7. **Tools & Technology** — Python, Streamlit, Pillow, rembg + ONNX Runtime (CPU), Hugging Face Inference Providers, pytest.
8. **Objectives & Workflow** — the four tools; user journey upload/paste → validate → process → preview/download.
9. **System Architecture & DFD** — UI → validation → services → local model / hosted APIs; config via environment. Draw as a diagram.
10. **Module 1 — Background Remover** — rembg, checkerboard preview, transparent PNG.
11. **Module 2 — AI Background Generator** — prompt presets, text-to-image, compositing.
12. **Module 3 — LLM Text Summarizer** — concise/standard/detailed modes.
13. **Module 4 — LLM Text Classifier** — configurable categories, structured JSON, reasoning & themes.
14. **Screenshots** — ⚠️ Capture genuine screenshots **after running the app** (`streamlit run app.py`): dashboard, each of the four tools, one real result per tool. Do not use mockups.
15. **Testing & Actual Results** — pytest with mocked rembg/HF; local verification: **33 passed** (Python 3.12.3); full requirements install verified (rembg 2.0.59 + onnxruntime 1.19.2) and a real unmocked background-removal run produced a genuine transparent PNG; hosted LLM/image calls verified against fake clients only (no token used).
16. **Work Plan** — Week/phase table: setup → remover → LLM tools → generator → tests → docs ([ADJUST DATES TO [START DATE] – [END DATE]]).
17. **Limitations & Future Scope** — token/rate limits, rembg edge cases, no login/batch in v1; future: batch, more providers, PDF export.
18. **References** — Streamlit, rembg, Pillow, Hugging Face, ONNX Runtime, IBM SkillsBuild course.
19. **Conclusion / Thank You** — what was built, what was learned, thank coordinator & institution.
