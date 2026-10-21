"""Image helpers built on Pillow.

``rembg`` is imported lazily inside :func:`remove_background` so that:
  * the app (and the tests) start fine when rembg / its model is absent, and
  * a missing dependency or a model-download failure surfaces as a clear
    :class:`BackgroundRemovalError` instead of a crash or a fabricated result.
"""
from __future__ import annotations

import io

from PIL import Image, UnidentifiedImageError

from utils.validation import ValidationError, validate_image_upload


class ImageProcessingError(Exception):
    """A user-safe image processing failure."""


class BackgroundRemovalError(ImageProcessingError):
    """Background removal could not be completed (never faked)."""


def load_image_from_bytes(data: bytes, filename: str = "image.png") -> Image.Image:
    """Validate and decode image bytes into a PIL Image (a copy, safe to use)."""
    validate_image_upload(filename, data)
    try:
        image = Image.open(io.BytesIO(data))
        image.load()
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ImageProcessingError(
            "That file could not be read as an image. Please try a valid PNG or JPG."
        ) from exc
    # Detach from the underlying buffer so callers can reuse the image freely.
    return image.copy()


def image_to_bytes(image: Image.Image, format: str = "PNG") -> bytes:
    """Encode a PIL Image to bytes. PNG output preserves transparency."""
    buffer = io.BytesIO()
    save_image = image
    if format.upper() == "JPEG" and image.mode in ("RGBA", "LA", "P"):
        # JPEG has no alpha channel; flatten onto white instead of failing.
        background = Image.new("RGB", image.size, (255, 255, 255))
        background.paste(image, mask=image.convert("RGBA").getchannel("A"))
        save_image = background
    save_image.save(buffer, format=format)
    return buffer.getvalue()


def make_checkerboard(size: tuple[int, int], square: int = 16) -> Image.Image:
    """Create a grey/white checkerboard used to reveal transparency."""
    width, height = size
    board = Image.new("RGB", size, (255, 255, 255))
    grey = (192, 192, 192)
    pixels = board.load()
    for y in range(height):
        for x in range(width):
            if ((x // square) + (y // square)) % 2 == 0:
                pixels[x, y] = grey
    return board


def composite_on_checkerboard(image: Image.Image, square: int = 16) -> Image.Image:
    """Composite an (possibly transparent) image over a checkerboard preview."""
    rgba = image.convert("RGBA")
    board = make_checkerboard(rgba.size, square=square).convert("RGBA")
    board.alpha_composite(rgba)
    return board.convert("RGB")


def resize_and_composite(
    foreground: Image.Image,
    background: Image.Image,
    *,
    max_foreground_fraction: float = 0.9,
) -> Image.Image:
    """Resize a foreground sensibly and composite it, bottom-centred,
    over a background. Returns an RGB image the size of the background.

    The foreground is scaled to fit within ``max_foreground_fraction`` of
    the background in both dimensions (never upscaled beyond its own size
    unless it is very small relative to the background is *not* assumed --
    we only ever shrink to fit, preserving aspect ratio).
    """
    if background.width <= 0 or background.height <= 0:
        raise ImageProcessingError("Background image has an invalid size.")
    if foreground.width <= 0 or foreground.height <= 0:
        raise ImageProcessingError("Foreground image has an invalid size.")

    fg = foreground.convert("RGBA")
    max_w = max(1, int(background.width * max_foreground_fraction))
    max_h = max(1, int(background.height * max_foreground_fraction))
    if fg.width > max_w or fg.height > max_h:
        fg.thumbnail((max_w, max_h), Image.LANCZOS)

    canvas = background.convert("RGBA")
    x = (canvas.width - fg.width) // 2
    y = canvas.height - fg.height  # sit on the bottom edge, like a product shot
    canvas.alpha_composite(fg, dest=(x, y))
    return canvas.convert("RGB")


def _get_rembg_remove():
    """Lazy seam for rembg -- patched / stubbed in tests, imported on demand."""
    try:
        from rembg import remove  # type: ignore

        return remove
    except Exception as exc:  # ImportError or a broken onnxruntime install
        raise BackgroundRemovalError(
            "Background removal is unavailable: the 'rembg' package (or its "
            "CPU runtime 'onnxruntime') is not installed correctly. "
            "Install the project requirements and try again."
        ) from exc


def remove_background(image: Image.Image) -> Image.Image:
    """Remove the background with rembg and return a transparent RGBA image.

    Raises BackgroundRemovalError on missing dependency, model download
    failure, or any rembg error -- it never returns a fabricated result.
    """
    remover = _get_rembg_remove()
    try:
        result = remover(image.convert("RGBA"))
    except BackgroundRemovalError:
        raise
    except Exception as exc:
        raise BackgroundRemovalError(
            "Background removal failed. This can happen if the rembg model "
            "could not be downloaded on first use, or the image is unusual. "
            f"Details: {exc}"
        ) from exc

    # rembg may return a PIL Image or raw bytes depending on version/config.
    if isinstance(result, (bytes, bytearray)):
        try:
            result_image = Image.open(io.BytesIO(bytes(result)))
            result_image.load()
            result = result_image
        except Exception as exc:
            raise BackgroundRemovalError("rembg returned unreadable output.") from exc
    if not isinstance(result, Image.Image):
        raise BackgroundRemovalError("rembg returned an unexpected result type.")
    return result.convert("RGBA")
