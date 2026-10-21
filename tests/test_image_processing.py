import io
from unittest.mock import patch

import pytest
from PIL import Image

from utils import image_processing as ip


def _png_bytes(color=(255, 0, 0, 255), size=(40, 30)) -> bytes:
    buf = io.BytesIO()
    Image.new("RGBA", size, color).save(buf, format="PNG")
    return buf.getvalue()


def test_load_valid_image():
    img = ip.load_image_from_bytes(_png_bytes(), "x.png")
    assert img.size == (40, 30)


def test_load_invalid_image_bytes():
    with pytest.raises(ip.ImageProcessingError):
        ip.load_image_from_bytes(b"this is not an image", "x.png")


def test_load_rejects_wrong_extension():
    from utils.validation import ValidationError

    with pytest.raises(ValidationError):
        ip.load_image_from_bytes(_png_bytes(), "x.gif")


def test_transparent_png_roundtrip_preserves_alpha():
    img = Image.new("RGBA", (10, 10), (0, 255, 0, 0))  # fully transparent
    data = ip.image_to_bytes(img, format="PNG")
    back = Image.open(io.BytesIO(data))
    assert back.mode == "RGBA"
    assert back.getpixel((0, 0))[3] == 0


def test_checkerboard_preview_is_opaque_rgb():
    img = Image.new("RGBA", (20, 20), (255, 0, 0, 128))
    preview = ip.composite_on_checkerboard(img)
    assert preview.mode == "RGB"
    assert preview.size == (20, 20)


def test_resize_and_composite_shrinks_and_centres():
    fg = Image.new("RGBA", (400, 400), (255, 0, 0, 255))
    bg = Image.new("RGB", (100, 100), (0, 0, 255))
    out = ip.resize_and_composite(fg, bg)
    assert out.size == (100, 100)
    assert out.mode == "RGB"
    # Foreground (red, shrunk to 90x90, bottom-centred) covers the centre.
    assert out.getpixel((50, 50)) == (255, 0, 0)
    # Top row remains background (foreground is bottom-aligned, 90 tall).
    assert out.getpixel((50, 0)) == (0, 0, 255)


def test_resize_and_composite_rejects_empty_background():
    with pytest.raises(ip.ImageProcessingError):
        ip.resize_and_composite(Image.new("RGBA", (10, 10)), Image.new("RGB", (0, 0)))


def _fake_remove(image):
    # Stand-in for rembg.remove: returns a transparent version, no model / network.
    out = Image.new("RGBA", image.size, (0, 0, 0, 0))
    return out


def test_remove_background_with_mocked_rembg():
    with patch.object(ip, "_get_rembg_remove", return_value=_fake_remove):
        result = ip.remove_background(Image.new("RGB", (12, 12), (10, 20, 30)))
    assert result.mode == "RGBA"
    assert result.getpixel((0, 0))[3] == 0


def test_remove_background_missing_dependency_is_clear_error():
    def _missing():
        raise ip.BackgroundRemovalError("rembg not installed (mocked)")

    with patch.object(ip, "_get_rembg_remove", side_effect=_missing):
        with pytest.raises(ip.BackgroundRemovalError):
            ip.remove_background(Image.new("RGB", (8, 8)))


def test_remove_background_model_failure_is_clear_error():
    def _boom(image):
        raise RuntimeError("model download failed (mocked)")

    with patch.object(ip, "_get_rembg_remove", return_value=_boom):
        with pytest.raises(ip.BackgroundRemovalError):
            ip.remove_background(Image.new("RGB", (8, 8)))
