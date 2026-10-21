"""Background Remover page -- real rembg processing, transparent PNG out."""
import streamlit as st

from utils.image_processing import (
    BackgroundRemovalError,
    ImageProcessingError,
    composite_on_checkerboard,
    image_to_bytes,
    load_image_from_bytes,
    remove_background,
)
from utils.ui import apply_custom_css, privacy_notice, sidebar_branding
from utils.validation import ValidationError

st.set_page_config(page_title="Background Remover · AI Creative Studio", page_icon="🖼️", layout="wide")
apply_custom_css(st)
sidebar_branding(st)

st.title("🖼️ Background Remover")
st.write("Upload a PNG, JPG, or JPEG (max 10 MB). The background is removed locally with rembg (CPU).")

uploaded = st.file_uploader("Choose an image", type=["png", "jpg", "jpeg"])

if uploaded is None:
    st.info("No image yet -- upload one above to see the original, a live status, and the transparent result.")
else:
    try:
        original = load_image_from_bytes(uploaded.getvalue(), uploaded.name)
    except (ValidationError, ImageProcessingError) as exc:
        st.error(str(exc))
    else:
        st.image(original, caption="Original image", use_container_width=True)
        if st.button("Remove background", type="primary"):
            with st.spinner("Removing background... the model downloads once on first use, which can be slow."):
                try:
                    result = remove_background(original)
                except BackgroundRemovalError as exc:
                    # Honest failure: no fabricated result is shown.
                    st.error(str(exc))
                else:
                    st.success("Done -- previewed on a checkerboard so transparency is visible.")
                    st.image(
                        composite_on_checkerboard(result),
                        caption="Result preview (checkerboard = transparent)",
                        use_container_width=True,
                    )
                    st.download_button(
                        "Download transparent PNG",
                        data=image_to_bytes(result, format="PNG"),
                        file_name="background_removed.png",
                        mime="image/png",
                    )

privacy_notice(st)
