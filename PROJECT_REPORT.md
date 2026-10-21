# Project Report — AI Creative Studio

**Course alignment:** IBM SkillsBuild — *Generative AI Essentials: Using LLMs to Work with Data*
**Training context:** JECRC CSE Industrial Training — *[STUDENT NAME], [ROLL NUMBER], [COORDINATOR], [DATES] (fill in from the college template — no details are invented here)*

## Abstract

AI Creative Studio is a single Streamlit web application that combines
classical image processing (Pillow), a local CPU segmentation model
(rembg) for background removal, a hosted text-to-image model for
background generation, and a hosted large language model (LLM) for text
summarization and classification. It demonstrates the core idea of the
course — using LLMs to work with data — by summarizing and classifying
unstructured text through a hosted inference API, with structured-output
parsing and validation. The application runs on an ordinary 8 GB RAM
laptop, starts without any paid credentials, and never presents a
fabricated result when a model call fails.

## Introduction

Generative AI tools are usually scattered across separate websites, each
with its own account and workflow. Students learning the subject also
rarely see how an LLM call is integrated responsibly: configuration,
timeouts, structured output, error handling, and privacy. This project
packages four representative tools into one coherent, explainable
product that can be demonstrated live and defended in a viva.

## Problem Statement

Beginners need a single, lightweight application that (a) performs a real
image task locally, (b) uses hosted generative models for tasks too large
to run locally, (c) teaches LLM summarization/classification end-to-end,
and (d) fails honestly and instructively when credentials, models, or the
network are unavailable.

## Objectives

1. Remove image backgrounds locally and export genuine transparent PNGs.
2. Generate new backgrounds from text prompts with a hosted model and
   composite a subject over them.
3. Summarize pasted text with an LLM in three length modes.
4. Classify text into configurable categories with validated, structured
   LLM output (category, reasoning, themes).
5. Keep setup reproducible on Windows with a venv and `.env` config.
6. Cover core logic with automated tests that need no network or payment.

## Background / Comparison with Existing Approaches

| Approach | Strengths | Weaknesses vs. this project |
|---|---|---|
| Online background-remover websites | Easy, good quality | Upload privacy, paywalls, no learning value, no code access |
| Desktop editors (Photoshop/GIMP) | Powerful | Manual, heavyweight, no AI text features |
| Running LLMs locally (e.g. small open models) | Private, offline | Too slow / large for an 8 GB laptop; weaker quality |
| Raw API scripts / notebooks | Flexible | No usable UI, no validation/error UX for non-programmers |
| **This project** | One UI; local rembg + hosted LLM/image models; validated structured output; tested | Needs internet + token for hosted features; free-tier limits apply |

## Tools and Technologies

Python 3.12, Streamlit 1.40.2 (UI), Pillow 11.0.0 (images), rembg 2.0.59
+ onnxruntime 1.19.2 (CPU background removal), huggingface_hub 0.26.2
(Inference Providers client), python-dotenv, requests, pytest 8.3.3.
Default models (configurable): LLM `Qwen/Qwen2.5-7B-Instruct`,
image `black-forest-labs/FLUX.1-schnell`.

## System Requirements

- OS: Windows 10/11, macOS, or Linux
- RAM: 8 GB recommended; CPU only, no GPU required
- Disk: ~1 GB for dependencies + ~170 MB one-time rembg model download
- Internet: required for hosted AI features and first rembg download
- Optional: free Hugging Face token for AI features

## Architecture and Data Flow

Layered design: **UI pages** (Streamlit) → **validation** (pure Python)
→ **services** (`image_processing`, `ai_provider`) → **external resources**
(local rembg/onnxruntime; Hugging Face Inference Providers over HTTPS).
Configuration flows one way, from environment → `utils/config.Settings`
→ services; model IDs and tokens exist in exactly one place.

Data flow (classification example): paste text → `validate_text_input`
(empty/length checks) → prompt built with the allowed categories and a
JSON-only contract → LLM call with timeout → `parse_classification_response`
validates JSON shape and category → UI renders category, reasoning and
themes, or shows the provider error unchanged in meaning.

## Methodology

Agile-style incremental build: (1) repository/structure and configuration,
(2) background removal, (3) summarization/classification, (4) background
generation/compositing, (5) validation, error handling and tests,
(6) documentation. External calls were isolated behind provider classes
with injection seams so they could be unit-tested with fakes.

## Module Implementation

- `app.py` — dashboard: branding, four feature cards with real page
  links, getting-started note, privacy notice. No fake analytics.
- `pages/1_Background_Remover.py` — upload validation, original preview,
  spinner, checkerboard preview of the transparent result, PNG download;
  rembg failures show an error, never a fake image.
- `pages/2_Background_Generator.py` — preset/custom prompts, hosted
  generation, rembg cut-out compositing (`resize_and_composite`,
  bottom-centred, aspect preserved, shrink-to-fit), before/after,
  download; explicit warning if compositing falls back to the resized
  original because rembg is unavailable.
- `pages/3_Text_Summarizer.py` — three modes with distinct prompts/token
  budgets, download, "verify important claims" labelling.
- `pages/4_Text_Classifier.py` — presets + custom categories, structured
  result display, JSON download, "prediction, not fact" labelling.
- `utils/config.py`, `validation.py`, `image_processing.py`,
  `ai_provider.py`, `ui.py` — see README architecture table.

## Testing Methodology and Results

pytest, with all external systems faked: rembg is replaced via the
`_get_rembg_remove` seam, and the HF client is replaced with a fake
implementing `chat_completion` / `text_to_image`. Coverage: valid/invalid
images, transparent PNG round-trip, compositing geometry, empty/oversized
text, category cleaning, classification parsing (good, fenced, malformed,
unknown category), missing credentials, and API failure handling.

**Actual results from the local verification run (Python 3.12.3,
pytest 8.3.3): 33 passed, 0 failed** via `python -m pytest -q`.
`python -m compileall` over all project `.py` files succeeded. Streamlit
1.40.2 served the dashboard locally with HTTP 200. A full requirements
install was also verified, including `rembg` 2.0.59 + `onnxruntime`
1.19.2, and a real (unmocked) background-removal run succeeded: the
u2net model downloaded on first use (~176 MB) and, on a 320×320 test
image, produced a genuine transparent PNG (RGBA, alpha range 0–255,
82.6% of pixels mostly transparent — the background around the subject).
Limitation: the hosted LLM and text-to-image calls were verified only
against fake clients locally, because no Hugging Face token was used in
verification; they must be run once with a real `HF_TOKEN`.

## Limitations

- Hosted AI features need a token, internet, and are subject to free-tier
  rate limits, model availability, and possible provider costs.
- rembg quality varies with hair, transparency, and low-contrast subjects.
- Generated backgrounds vary in style/quality and may not perfectly match
  foreground lighting/perspective; compositing is 2-D, not relighting.
- LLM outputs can be factually wrong and classifications are opinions.
- No login, history, or batch processing in version 1 (by design).

## Future Scope

Batch image processing; background blur/replace without generation;
more providers (including an IBM Granite / watsonx option if licensed
access is provided); summary evaluation (ROUGE) page; exportable PDF
reports; user accounts and saved projects; Docker packaging.

## Conclusion

The project delivers all four planned tools in one tested, documented,
honestly-failing application, and demonstrates the course outcomes —
LLM-based summarization and classification of data — in working code
rather than slides alone.

## References

1. Streamlit documentation — https://docs.streamlit.io
2. rembg — https://github.com/danielgatis/rembg
3. Pillow documentation — https://pillow.readthedocs.io
4. Hugging Face Inference Providers / InferenceClient — https://huggingface.co/docs/huggingface_hub
5. ONNX Runtime — https://onnxruntime.ai
6. IBM SkillsBuild — Generative AI Essentials: Using LLMs to Work with Data (course material)
7. pytest documentation — https://docs.pytest.org
