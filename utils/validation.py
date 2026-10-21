"""Input validation shared by the UI pages and the test-suite.

Validation is deliberately framework-free (no Streamlit imports) so it can
be unit-tested without a running app or any network access.
"""
from __future__ import annotations

ALLOWED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg"}
ALLOWED_IMAGE_MIME_TYPES = {"image/png", "image/jpeg"}
MAX_IMAGE_BYTES = 10 * 1024 * 1024  # 10 MB -- friendly for an 8 GB laptop
MAX_TEXT_CHARS = 20_000
MIN_TEXT_CHARS = 1
MAX_CATEGORIES = 20
MAX_CATEGORY_CHARS = 60


class ValidationError(ValueError):
    """Raised when user input fails validation, with a user-safe message."""


def validate_image_upload(filename: str | None, data: bytes | None) -> None:
    """Validate an uploaded image's name, extension and size.

    Raises ValidationError with a clear message on any problem.
    """
    if not filename:
        raise ValidationError("No file was selected.")
    if data is None or len(data) == 0:
        raise ValidationError("The uploaded file is empty.")
    if len(data) > MAX_IMAGE_BYTES:
        mb = MAX_IMAGE_BYTES / (1024 * 1024)
        raise ValidationError(f"Image is too large. Please use a file under {mb:.0f} MB.")
    ext = ""
    if "." in filename:
        ext = "." + filename.rsplit(".", 1)[-1].lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        allowed = ", ".join(sorted(ALLOWED_IMAGE_EXTENSIONS))
        raise ValidationError(f"Unsupported file type '{ext or filename}'. Allowed: {allowed}.")


def validate_text_input(text: str | None, *, max_chars: int = MAX_TEXT_CHARS) -> str:
    """Validate pasted text; returns the stripped text on success."""
    if text is None or not text.strip():
        raise ValidationError("Please enter some text first -- the input is empty.")
    cleaned = text.strip()
    if len(cleaned) > max_chars:
        raise ValidationError(
            f"Text is too long ({len(cleaned)} characters). "
            f"Please keep it under {max_chars} characters."
        )
    return cleaned


def validate_categories(categories: list[str] | None) -> list[str]:
    """Validate / clean a classifier category list; returns cleaned list."""
    if not categories:
        raise ValidationError("Please provide at least one category.")
    cleaned: list[str] = []
    for cat in categories:
        if cat is None:
            continue
        value = str(cat).strip()
        if not value:
            continue
        if len(value) > MAX_CATEGORY_CHARS:
            raise ValidationError(
                f"Category '{value[:20]}...' is too long (max {MAX_CATEGORY_CHARS} characters)."
            )
        if value not in cleaned:
            cleaned.append(value)
    if not cleaned:
        raise ValidationError("Please provide at least one non-empty category.")
    if len(cleaned) > MAX_CATEGORIES:
        raise ValidationError(f"Too many categories (max {MAX_CATEGORIES}).")
    return cleaned
