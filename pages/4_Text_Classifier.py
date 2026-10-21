"""LLM Text Classifier page -- structured, validated model output."""
import json

import streamlit as st

from utils.ai_provider import AIProvider, AIProviderError
from utils.config import get_settings
from utils.ui import apply_custom_css, privacy_notice, setup_instructions, sidebar_branding
from utils.validation import MAX_TEXT_CHARS, ValidationError, validate_categories, validate_text_input

PRESETS = {
    "Customer reviews (sentiment)": ["positive", "negative", "neutral"],
    "Student feedback": ["praise", "complaint", "suggestion", "question"],
    "Creative briefs": ["branding", "social media", "video", "print", "other"],
}

st.set_page_config(page_title="Text Classifier · AI Creative Studio", page_icon="🏷️", layout="wide")
apply_custom_css(st)
sidebar_branding(st)

st.title("🏷️ LLM Text Classifier")
st.write(f"Classify a review, feedback, or brief (up to {MAX_TEXT_CHARS:,} characters). Predictions are model opinions, not guaranteed facts.")

settings = get_settings()
if not settings.is_llm_configured:
    setup_instructions(st, "Text classification")

preset_name = st.selectbox("Category preset", [*PRESETS.keys(), "Custom categories"])
if preset_name == "Custom categories":
    custom = st.text_input("Categories (comma-separated)", placeholder="e.g. bug report, feature request, praise")
    categories = [c.strip() for c in custom.split(",")] if custom else []
else:
    categories = PRESETS[preset_name]
    st.write("Categories:", ", ".join(categories))

text = st.text_area("Text to classify", height=180, placeholder="Paste a customer review, student feedback, or a creative brief...")

if st.button("Classify", type="primary", disabled=not settings.is_llm_configured):
    try:
        cleaned = validate_text_input(text, max_chars=settings.max_text_chars)
        allowed = validate_categories(categories)
        with st.spinner("Asking the language model to classify..."):
            result = AIProvider(settings=settings).classify_text(cleaned, allowed)
    except (ValidationError, AIProviderError) as exc:
        st.error(str(exc))
    else:
        st.metric("Predicted category", result["category"])
        if result["reasoning"]:
            st.write("**Reasoning:**", result["reasoning"])
        if result["themes"]:
            st.write("**Extracted themes:**", ", ".join(result["themes"]))
        st.download_button(
            "Download result (.json)",
            data=json.dumps(result, indent=2).encode("utf-8"),
            file_name="classification.json",
            mime="application/json",
        )
        st.caption("Model-generated prediction -- review it before acting on it.")

privacy_notice(st)
