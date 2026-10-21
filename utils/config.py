"""Central, environment-driven configuration.

All AI provider settings come from environment variables (optionally via a
local ``.env`` file loaded with python-dotenv). No tokens are hardcoded and
no token is ever shown in the UI or logs.

The app must start with *no* API keys configured: ``is_llm_configured`` /
``is_image_configured`` let the UI show setup instructions instead of
failing.
"""
from __future__ import annotations

import os
from dataclasses import dataclass

# Sensible, currently-available defaults on Hugging Face Inference Providers.
# Both are overridable via environment variables -- model IDs are never
# scattered through the codebase, only referenced here.
DEFAULT_LLM_MODEL = "Qwen/Qwen2.5-7B-Instruct"
DEFAULT_IMAGE_MODEL = "black-forest-labs/FLUX.1-schnell"


def _load_dotenv() -> None:
    """Load a local .env if python-dotenv is installed; never fail without it."""
    try:
        from dotenv import load_dotenv

        load_dotenv()
    except Exception:
        # python-dotenv is optional at import time; environment variables
        # set in the shell / hosting platform still work.
        pass


def _get_int(name: str, default: int) -> int:
    try:
        return int(os.environ.get(name, "") or default)
    except (TypeError, ValueError):
        return default


@dataclass(frozen=True)
class Settings:
    """Immutable snapshot of configuration read from the environment."""

    hf_token: str = ""
    hf_llm_model: str = DEFAULT_LLM_MODEL
    hf_image_model: str = DEFAULT_IMAGE_MODEL
    request_timeout_seconds: int = 60
    # Input limits (also enforced in utils.validation)
    max_image_bytes: int = 10 * 1024 * 1024  # 10 MB
    max_text_chars: int = 20_000

    @property
    def is_llm_configured(self) -> bool:
        return bool(self.hf_token.strip())

    @property
    def is_image_configured(self) -> bool:
        # The same HF token is used for hosted text-to-image.
        return bool(self.hf_token.strip())


def get_settings() -> Settings:
    """Build Settings from the current environment (re-read on each call)."""
    _load_dotenv()
    return Settings(
        hf_token=os.environ.get("HF_TOKEN", "").strip(),
        hf_llm_model=os.environ.get("HF_LLM_MODEL", "").strip() or DEFAULT_LLM_MODEL,
        hf_image_model=os.environ.get("HF_IMAGE_MODEL", "").strip() or DEFAULT_IMAGE_MODEL,
        request_timeout_seconds=_get_int("AI_REQUEST_TIMEOUT_SECONDS", 60),
        max_image_bytes=_get_int("MAX_IMAGE_BYTES", 10 * 1024 * 1024),
        max_text_chars=_get_int("MAX_TEXT_CHARS", 20_000),
    )
