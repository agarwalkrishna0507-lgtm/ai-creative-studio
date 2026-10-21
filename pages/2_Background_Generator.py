"""AI Background Generator page.

Flow: upload -> (optionally) remove original background with rembg ->
generate a new background with a hosted text-to-image model -> composite.
If the hosted API is not configured / unavailable, setup instructions are
shown and no fake 'generated' image is presented as real.
"""
import streamlit as st

from utils.ai_provider import AIProvider, AIProviderError
from utils.config import get_settings
from utils.image_processing import (
    ImageProcessingError,
    composite_on_checkerboard,
    image_to_bytes,
    load_image_from_bytes,
    remove_background,
    resize_and_composite,
)
from utils.ui import apply_custom_css, privacy_notice, setup_instructions, sidebar_branding
from utils.validation import ValidationError

PRESET_PROMPTS = {
    "Studio": "clean professional photography studio background, soft gradient, studio lighting",
    "Nature": "lush green forest background, soft sunlight through trees, shallow depth of field",
    "Office": "modern bright office background, blurred desks and windows, professional",
    "Premium product": "premium product photography background, elegant podium, soft shadows, luxury lighting",
}

st.set_page_config(page_title="Background Generator · AI Creative Studio", page_icon="🌄", layout="wide")
apply_custom_css(st)
sidebar_branding(st)

st.title("🌄 AI Background Generator")
st.write("Generate a new background from a prompt and composite your subject over it.")

settings = get_settings()
if not settings.is_image_configured:
    setup_instructions(st, "Background generation")

preset = st.selectbox("Preset prompt (optional)", ["-- Custom --", *PRESET_PROMPTS.keys()])
default_prompt = PRESET_PROMPTS.get(preset, "")
prompt = st.text_area("Background prompt", value=default_prompt, placeholder="e.g. a sunset beach with palm trees")
uploaded = st.file_uploader("Subject image (PNG, JPG, JPEG -- max 10 MB)", type=["png", "jpg", "jpeg"])

if uploaded is not None:
    try:
        original = load_image_from_bytes(uploaded.getvalue(), uploaded.name)
    except (ValidationError, ImageProcessingError) as exc:
        st.error(str(exc))
        original = None
    if original is not None:
        st.image(original, caption="Before: original image", use_container_width=True)

if st.button("Generate background", type="primary", disabled=not settings.is_image_configured):
    if not prompt.strip():
        st.error("Please write a background prompt (or pick a preset) first.")
    elif uploaded is None:
        st.error("Please upload a subject image first.")
    else:
        try:
            subject = load_image_from_bytes(uploaded.getvalue(), uploaded.name)
            with st.spinner("Generating the background image..."):
                background = AIProvider(settings=settings).generate_background_image(prompt)
            with st.spinner("Removing the original background and compositing..."):
                try:
                    cutout = remove_background(subject)
                except ImageProcessingError:
                    # Compositing a cut-out is best-effort: if rembg is
                    # unavailable we say so, and composite the original
                    # resized image rather than inventing a cut-out.
                    st.warning(
                        "Background removal was unavailable, so the original "
                        "image was resized over the generated background instead of a cut-out."
                    )
                    cutout = subject.convert("RGBA")
                final = resize_and_composite(cutout, background)
            st.success("Done -- this is a genuine generated background from the hosted model.")
            col_before, col_after = st.columns(2)
            with col_before:
                st.image(subject, caption="Before", use_container_width=True)
            with col_after:
                st.image(final, caption="After: generated background + subject", use_container_width=True)
            st.download_button(
                "Download final image (PNG)",
                data=image_to_bytes(final, format="PNG"),
                file_name="generated_background.png",
                mime="image/png",
            )
        except AIProviderError as exc:
            st.error(str(exc))
        except (ValidationError, ImageProcessingError) as exc:
            st.error(str(exc))

st.caption(
    "Limitations: hosted text-to-image models can be rate-limited, slow on "
    "first use, and may not support every prompt or model on the free tier. "
    "Quality and style vary by the configured model (HF_IMAGE_MODEL)."
)
privacy_notice(st)
