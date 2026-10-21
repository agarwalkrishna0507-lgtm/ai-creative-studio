"""AI Creative Studio -- home / dashboard.

Run with:  streamlit run app.py
Pages (in ./pages) provide the four tools. This page is only a dashboard:
branding, feature cards with real navigation, and a privacy notice.
No fake analytics or decorative dead buttons are shown.
"""
import streamlit as st

from utils.ui import (
    apply_custom_css,
    feature_card,
    privacy_notice,
    render_hero,
    sidebar_branding,
)

st.set_page_config(page_title="AI Creative Studio", page_icon="🎨", layout="wide")
apply_custom_css(st)
sidebar_branding(st)
render_hero(st)

st.subheader("What would you like to do?")

col1, col2 = st.columns(2)
with col1:
    feature_card(
        st, "🖼️", "Background Remover",
        "Upload a PNG or JPG and download a genuine transparent PNG. "
        "Powered by the rembg model, running locally on CPU.",
    )
    st.page_link("pages/1_Background_Remover.py", label="Open Background Remover →")
with col2:
    feature_card(
        st, "🌄", "AI Background Generator",
        "Describe a new scene, generate it with a hosted text-to-image model, "
        "and composite your cut-out subject over it.",
    )
    st.page_link("pages/2_Background_Generator.py", label="Open Background Generator →")

col3, col4 = st.columns(2)
with col3:
    feature_card(
        st, "✍️", "LLM Text Summarizer",
        "Paste text and get a concise, standard, or detailed summary from a "
        "hosted large language model. Verify important claims yourself.",
    )
    st.page_link("pages/3_Text_Summarizer.py", label="Open Text Summarizer →")
with col4:
    feature_card(
        st, "🏷️", "LLM Text Classifier",
        "Classify reviews, feedback, or briefs into your own categories -- "
        "with the model's reasoning and extracted themes.",
    )
    st.page_link("pages/4_Text_Classifier.py", label="Open Text Classifier →")

st.divider()
st.markdown(
    "**Getting started:** The Background Remover works with no API key. "
    "The generator, summarizer, and classifier need a free Hugging Face "
    "token in a local `.env` file -- each page shows exact setup steps "
    "when no token is configured."
)
privacy_notice(st)
