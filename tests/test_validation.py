import pytest

from utils.validation import (
    MAX_IMAGE_BYTES,
    ValidationError,
    validate_categories,
    validate_image_upload,
    validate_text_input,
)


def test_valid_image_upload_passes():
    validate_image_upload("photo.jpg", b"\x89PNG-ish small payload")


def test_image_upload_rejects_bad_extension():
    with pytest.raises(ValidationError):
        validate_image_upload("notes.txt", b"hello")


def test_image_upload_rejects_empty_and_missing():
    with pytest.raises(ValidationError):
        validate_image_upload("a.png", b"")
    with pytest.raises(ValidationError):
        validate_image_upload(None, b"data")


def test_image_upload_rejects_oversized():
    with pytest.raises(ValidationError):
        validate_image_upload("big.png", b"x" * (MAX_IMAGE_BYTES + 1))


def test_text_input_strips_and_returns():
    assert validate_text_input("  hello world  ") == "hello world"


def test_text_input_rejects_empty():
    for bad in ("", "   ", None):
        with pytest.raises(ValidationError):
            validate_text_input(bad)


def test_text_input_rejects_too_long():
    with pytest.raises(ValidationError):
        validate_text_input("a" * 101, max_chars=100)


def test_categories_clean_dedupe_and_validate():
    assert validate_categories([" positive ", "negative", "positive", ""]) == ["positive", "negative"]
    with pytest.raises(ValidationError):
        validate_categories([])
    with pytest.raises(ValidationError):
        validate_categories(["x" * 61])
