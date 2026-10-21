"""Shared Streamlit styling / layout helpers.

Keeps the dashboard and all four pages visually coherent. This module is
the only place that owns the colour palette and card CSS.
"""
from __future__ import annotations

PALETTE = {
    "primary": "#6C4CF1",      # violet -- creative, but professional
    "primary_dark": "#4B2FD6",
    "accent": "#00BFA6",       # teal accent for highlights / success
    "ink": "#17203A",          # main text
    "muted": "#5B6478",        # secondary text
    "card_bg": "#FFFFFF",
    "page_bg": "#F6F7FB",
    "border": "#E3E6F0",
}

_CSS = f"""
<style>
  .stApp {{ background: {PALETTE['page_bg']}; }}
  h1, h2, h3 {{ color: {PALETTE['ink']}; letter-spacing: -0.01em; }}
  p, li, label {{ color: {PALETTE['ink']}; }}
  .acs-hero {{
    background: linear-gradient(120deg, {PALETTE['primary_dark']}, {PALETTE['primary']});
    border-radius: 18px; padding: 2rem 2.2rem; color: #fff; margin-bottom: 1.2rem;
  }}
  .acs-hero h1 {{ color: #fff; margin: 0 0 .4rem 0; font-size: 2.1rem; }}
  .acs-hero p {{ color: #E9E6FF; margin: 0; font-size: 1.02rem; }}
  .acs-card {{
    background: {PALETTE['card_bg']}; border: 1px solid {PALETTE['border']};
    border-radius: 14px; padding: 1.1rem 1.2rem; height: 100%;
  }}
  .acs-card h3 {{ margin-top: 0; }}
  .acs-card p {{ color: {PALETTE['muted']}; }}
  .acs-privacy {{
    background: #FFF8E6; border: 1px solid #F2DF9E; border-radius: 10px;
    padding: .8rem 1rem; color: #5C4A00; font-size: .92rem;
  }}
  .acs-setup {{
    background: #EEF2FF; border: 1px solid #C7D2FE; border-radius: 10px;
    padding: .8rem 1rem; color: #263269; font-size: .95rem;
  }}
</style>
"""


def apply_custom_css(st) -> None:
    st.markdown(_CSS, unsafe_allow_html=True)


def render_hero(st, title: str = "AI Creative Studio", subtitle: str | None = None) -> None:
    subtitle = subtitle or (
        "Remove and generate image backgrounds, and use an LLM to summarise "
        "and classify text -- in one beginner-friendly studio."
    )
    st.markdown(
        f'<div class="acs-hero"><h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )


def feature_card(st, icon: str, title: str, description: str) -> None:
    st.markdown(
        f'<div class="acs-card"><h3>{icon} {title}</h3><p>{description}</p></div>',
        unsafe_allow_html=True,
    )


def privacy_notice(st) -> None:
    st.markdown(
        '<div class="acs-privacy"><strong>Privacy:</strong> Images and text you '
        "process are handled in memory for this session and are not stored by "
        "this app. Text / prompts sent to a hosted AI provider are processed "
        "by that provider under its own privacy policy -- avoid pasting "
        "sensitive personal data.</div>",
        unsafe_allow_html=True,
    )


def setup_instructions(st, feature: str = "This AI feature") -> None:
    """Shown (instead of a fake result) when HF_TOKEN is not configured."""
    st.markdown(
        f'<div class="acs-setup"><strong>{feature} needs setup.</strong><br>'
        "1. Create a free Hugging Face token at huggingface.co/settings/tokens<br>"
        "2. Copy <code>.env.example</code> to <code>.env</code> and set "
        "<code>HF_TOKEN</code><br>"
        "3. Restart the app. All non-AI features keep working without a token.</div>",
        unsafe_allow_html=True,
    )


def sidebar_branding(st) -> None:
    with st.sidebar:
        st.markdown("## 🎨 AI Creative Studio")
        st.caption("Use the pages above to open a tool. Everything runs from this sidebar navigation.")
        st.divider()
        st.markdown(
            "**Tools**\n"
            "- Background Remover\n"
            "- Background Generator\n"
            "- Text Summarizer\n"
            "- Text Classifier"
        )
