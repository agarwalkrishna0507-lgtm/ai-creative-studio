# AI Creative Studio

A Streamlit web app combining image editing, AI background generation, and
LLM-based text summarization & classification. Built as a student project
aligned with IBM SkillsBuild — *Generative AI Essentials: Using LLMs to
Work with Data* (summarizing and classifying text with LLMs).

> No IBM Granite model is integrated in this project. The LLM and
> text-to-image features use Hugging Face Inference Providers with
> configurable model IDs (see `utils/config.py`).

## Features actually implemented

| Tool | What it does | Needs API key? |
|---|---|---|
| Background Remover | Upload PNG/JPG, remove background with `rembg` (CPU), preview on a checkerboard, download a genuine transparent PNG | No |
| AI Background Generator | Prompt (+ studio/nature/office/premium presets) → hosted text-to-image background, rembg cut-out composited over it, before/after + download | Yes — `HF_TOKEN` |
| LLM Text Summarizer | Pasted text → concise / standard / detailed summary, downloadable `.txt` | Yes — `HF_TOKEN` |
| LLM Text Classifier | Configurable categories + presets (incl. positive/negative/neutral review sentiment), structured JSON result with reasoning & themes, downloadable `.json` | Yes — `HF_TOKEN` |

The app **starts with no API keys**. Pages that need a token show setup
instructions instead of failing, and no feature ever substitutes a
fabricated result for a failed model call — errors are shown honestly.

## Architecture

```
app.py                         Dashboard (branding, 4 feature cards, privacy notice)
pages/
  1_Background_Remover.py      rembg workflow
  2_Background_Generator.py    text-to-image + compositing workflow
  3_Text_Summarizer.py         LLM summary workflow
  4_Text_Classifier.py         LLM classification workflow
utils/
  config.py        Env-driven Settings (models, token, timeouts, limits)
  validation.py    Image / text / category validation (framework-free)
  image_processing.py  Pillow helpers + lazy rembg wrapper
  ai_provider.py   HF Inference provider (summarize / classify / generate)
  ui.py            Shared CSS, hero, cards, privacy & setup notices
tests/             pytest suite — all external APIs and rembg are mocked
```

Data flow: UI page → validation → utility/provider → result or a clear,
user-safe error → preview/download. Nothing is stored permanently; uploads
and text are processed in memory for the session.

## Prerequisites

- Python 3.11 or 3.12
- Windows (PowerShell instructions below), macOS, or Linux
- ~8 GB RAM is enough; background removal runs on CPU
- Optional: a free Hugging Face account/token for the AI features

## Setup — Windows PowerShell (exact steps)

```powershell
# 1. Go to the project folder
cd ai-creative-studio

# 2. Create and activate a virtual environment
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
# If activation is blocked: Set-ExecutionPolicy -Scope Process Bypass

# 3. Install dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt

# 4. (Optional, for AI features) configure your token
Copy-Item .env.example .env
notepad .env        # set HF_TOKEN=hf_...  (free: huggingface.co/settings/tokens)

# 5. Run the app
streamlit run app.py
```

Then open http://localhost:8501 in your browser.

macOS / Linux: `python3 -m venv .venv && source .venv/bin/activate`, then
steps 3–5 are the same.

## Configuration (`.env`)

| Variable | Default | Meaning |
|---|---|---|
| `HF_TOKEN` | *(empty)* | Hugging Face token; enables LLM + image generation |
| `HF_LLM_MODEL` | `Qwen/Qwen2.5-7B-Instruct` | Hosted LLM model ID |
| `HF_IMAGE_MODEL` | `black-forest-labs/FLUX.1-schnell` | Hosted text-to-image model ID |
| `AI_REQUEST_TIMEOUT_SECONDS` | `60` | Timeout for AI calls |
| `MAX_IMAGE_BYTES` | `10485760` | Upload size limit (10 MB) |
| `MAX_TEXT_CHARS` | `20000` | Pasted-text limit |

Never commit `.env` — it is in `.gitignore`. `.env.example` contains only
placeholder names.

## Run the tests

```powershell
python -m pytest -q
```

Tests mock rembg and all Hugging Face calls, so they need no token, no
network, and no model download.

**Actual local test result (Python 3.12.3): `33 passed`.** Streamlit
1.40.2 was also installed locally and `streamlit run app.py` served the
dashboard with HTTP 200. A full `pip install -r requirements.txt` was
also verified, including `rembg` 2.0.59 + `onnxruntime` 1.19.2, and a
real (unmocked) background-removal run succeeded: the u2net model
downloaded on first use and produced a genuine transparent PNG
(RGBA output, alpha range 0–255, background pixels transparent).

## Troubleshooting

| Problem | Fix |
|---|---|
| `rembg` / `onnxruntime` import error | Re-run `pip install -r requirements.txt` inside the activated venv; check the version note in `requirements.txt`. |
| First background removal is very slow | rembg downloads its model once (~170 MB) on first use; later runs are faster. You need internet for that first download. |
| "AI features need a Hugging Face token" | Create `.env` from `.env.example`, set `HF_TOKEN`, restart Streamlit. |
| 401 / 403 from Hugging Face | Token is wrong/expired, or the model needs access accepted on its HF model page. |
| 429 / rate limited | Free tiers are limited — wait and retry; never assume unlimited free access. |
| Port 8501 already in use | `streamlit run app.py --server.port 8502` |
| PowerShell blocks venv activation | `Set-ExecutionPolicy -Scope Process Bypass` in that window. |

## AI limitations & privacy

- Hosted models may be slow, rate-limited, unavailable, or cost money
  beyond free tiers — the provider's terms apply. Model IDs are
  configurable because availability changes.
- LLM summaries/classifications can be wrong — verify important claims;
  classifications are predictions, not facts.
- The app stores nothing permanently and has no login/database. Text and
  prompts sent to Hugging Face are processed by Hugging Face under its
  privacy policy — don't paste sensitive personal data.
- Image generation quality/style varies by model and prompt; a failed
  generation shows an error, never a placeholder passed off as real.

## Deployment — Streamlit Community Cloud

**Live app (deployed from this repo, `main` / `app.py`, verified
2026-10-21): https://ai-creative-studio-dap3hiwstaqwzhwv62mbd2.streamlit.app/**

To redeploy / deploy your own copy:

1. Push this repository to GitHub (without `.env`).
2. Go to share.streamlit.io → New app → select the repo, branch `main`,
   and `app.py`.
3. **Important:** in Advanced settings, set the **Python version to
   3.12**. Streamlit's newer default Python (3.14) cannot install
   `onnxruntime==1.19.2` / `rembg==2.0.59` (no matching wheels) and the
   build fails with "Error installing requirements".
4. Optionally, in the app's **Settings → Secrets**, add
   `HF_TOKEN = "hf_..."` (and any model overrides) to enable the hosted
   AI features. Do not put the token in code. Without it, the app still
   starts and the Background Remover works.
5. Deploy. Note Community Cloud resources are limited; rembg's first-use
   model download happens on the hosted instance too.

## Viva quick notes

- *Why rembg locally but LLM hosted?* Background removal has a small,
  reliable CPU model; LLMs are far too large for an 8 GB laptop, so they
  are called through a hosted inference API.
- *How is classification made reliable?* The prompt demands JSON only,
  and `parse_classification_response` validates the JSON, the category,
  and the allowed-category list before anything is displayed.
