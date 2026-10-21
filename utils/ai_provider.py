"""Hosted AI provider code -- kept completely separate from the UI.

Uses Hugging Face Inference Providers via ``huggingface_hub.InferenceClient``
(imported lazily). Configuration comes from :mod:`utils.config`.

Design rules enforced here:
  * No hardcoded tokens; a missing token raises MissingCredentialsError.
  * Every external call has a timeout from Settings.
  * A failed call raises AIProviderError -- results are never fabricated.
  * Classification output is parsed as structured JSON and validated;
    malformed model output raises AIProviderError instead of being shown
    as if it were a valid prediction.
"""
from __future__ import annotations

import json
import re
from typing import Any, Callable, Optional

from PIL import Image

from utils.config import Settings, get_settings
from utils.validation import validate_categories, validate_text_input


class AIProviderError(Exception):
    """A user-safe AI provider failure."""


class MissingCredentialsError(AIProviderError):
    """No HF_TOKEN configured -- the UI should show setup instructions."""

    SETUP_MESSAGE = (
        "AI features need a Hugging Face token. Create a free token at "
        "https://huggingface.co/settings/tokens, copy .env.example to .env, "
        "set HF_TOKEN=..., and restart the app. No token is ever stored by "
        "the app itself."
    )

    def __init__(self, message: str | None = None):
        super().__init__(message or self.SETUP_MESSAGE)


SUMMARY_MODES = {
    "concise": {
        "instruction": "Summarise the text in 2-3 short sentences. Keep only the essentials.",
        "max_tokens": 180,
    },
    "standard": {
        "instruction": "Summarise the text in one clear paragraph (about 5-7 sentences).",
        "max_tokens": 350,
    },
    "detailed": {
        "instruction": (
            "Write a detailed summary covering the main points, supporting "
            "details, and conclusion, in 2-3 short paragraphs."
        ),
        "max_tokens": 600,
    },
}


def _extract_chat_content(response: Any) -> str:
    """Pull message text out of the shapes InferenceClient / mocks return."""
    # Object style: response.choices[0].message.content
    choices = getattr(response, "choices", None)
    if choices:
        message = getattr(choices[0], "message", None)
        content = getattr(message, "content", None) if message is not None else None
        if isinstance(content, str) and content.strip():
            return content
    # Dict style: {"choices": [{"message": {"content": "..."}}]}
    if isinstance(response, dict):
        try:
            content = response["choices"][0]["message"]["content"]
            if isinstance(content, str) and content.strip():
                return content
        except (KeyError, IndexError, TypeError):
            pass
        if isinstance(response.get("generated_text"), str):
            return response["generated_text"]
    if isinstance(response, str) and response.strip():
        return response
    raise AIProviderError("The AI service returned an empty or unexpected response.")


def parse_classification_response(raw: Any, categories: list[str] | None = None) -> dict:
    """Parse + validate a classification response into structured data.

    Accepts a JSON string (optionally wrapped in ```json fences) or a dict.
    Returns {"category": str, "reasoning": str, "themes": [str, ...]}.
    Raises AIProviderError on malformed JSON, a missing category, or a
    category that is not in the allowed list (when one is supplied).
    """
    data: Any = raw
    if isinstance(raw, str):
        text = raw.strip()
        # Strip a markdown code fence if the model added one.
        fence = re.match(r"^```(?:json)?\s*(.*?)\s*```$", text, flags=re.DOTALL)
        if fence:
            text = fence.group(1).strip()
        # Tolerate leading/trailing prose by extracting the outermost object.
        if not text.startswith("{"):
            start, end = text.find("{"), text.rfind("}")
            if start == -1 or end == -1 or end <= start:
                raise AIProviderError("The AI service did not return valid JSON.")
            text = text[start : end + 1]
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise AIProviderError("The AI service returned malformed JSON.") from exc
    if not isinstance(data, dict):
        raise AIProviderError("The AI service returned an unexpected classification format.")

    category = data.get("category")
    if not isinstance(category, str) or not category.strip():
        raise AIProviderError("The AI response did not include a category.")
    category = category.strip()
    if categories and category not in categories:
        raise AIProviderError(
            f"The AI returned category '{category}', which is not one of the requested categories."
        )
    reasoning = data.get("reasoning", "")
    if not isinstance(reasoning, str):
        reasoning = str(reasoning)
    themes = data.get("themes", [])
    if isinstance(themes, str):
        themes = [themes]
    if not isinstance(themes, list):
        themes = []
    themes = [str(t).strip() for t in themes if str(t).strip()]
    return {"category": category, "reasoning": reasoning.strip(), "themes": themes}


class AIProvider:
    """Thin, testable wrapper around the hosted inference client.

    ``client`` / ``client_factory`` are injection seams for tests: pass a
    fake client and no network, token, or huggingface_hub install is needed
    for the call-path tests.
    """

    def __init__(
        self,
        settings: Settings | None = None,
        client: Any = None,
        client_factory: Optional[Callable[[], Any]] = None,
    ):
        self.settings = settings or get_settings()
        self._client = client
        self._client_factory = client_factory

    # -- client plumbing -------------------------------------------------
    def _require_token(self) -> None:
        if not self.settings.hf_token:
            raise MissingCredentialsError()

    def _make_client(self) -> Any:
        if self._client is not None:
            return self._client
        if self._client_factory is not None:
            self._client = self._client_factory()
            return self._client
        self._require_token()
        try:
            from huggingface_hub import InferenceClient
        except Exception as exc:
            raise AIProviderError(
                "The 'huggingface_hub' package is not installed. "
                "Install the project requirements and try again."
            ) from exc
        self._client = InferenceClient(
            provider="auto",
            api_key=self.settings.hf_token,
            timeout=self.settings.request_timeout_seconds,
        )
        return self._client

    def _call_llm(self, prompt: str, *, max_tokens: int = 350) -> str:
        self._require_token()
        client = self._make_client()
        try:
            response = client.chat_completion(
                messages=[{"role": "user", "content": prompt}],
                model=self.settings.hf_llm_model,
                max_tokens=max_tokens,
                timeout=self.settings.request_timeout_seconds,
            )
        except MissingCredentialsError:
            raise
        except Exception as exc:
            raise AIProviderError(
                "The AI text service could not be reached or returned an "
                f"error. Please try again later. Details: {exc}"
            ) from exc
        return _extract_chat_content(response)

    # -- public features ---------------------------------------------------
    def summarize_text(self, text: str, mode: str = "standard") -> str:
        cleaned = validate_text_input(text, max_chars=self.settings.max_text_chars)
        if mode not in SUMMARY_MODES:
            raise AIProviderError(f"Unknown summary mode '{mode}'.")
        spec = SUMMARY_MODES[mode]
        prompt = (
            f"{spec['instruction']}\n\nText to summarise:\n\"\"\"\n{cleaned}\n\"\"\"\n\nSummary:"
        )
        result = self._call_llm(prompt, max_tokens=int(spec["max_tokens"]))
        if not result.strip():
            raise AIProviderError("The AI service returned an empty summary.")
        return result.strip()

    def classify_text(self, text: str, categories: list[str]) -> dict:
        cleaned = validate_text_input(text, max_chars=self.settings.max_text_chars)
        allowed = validate_categories(categories)
        prompt = (
            "Classify the text into exactly one of these categories: "
            + ", ".join(allowed)
            + ".\nRespond with JSON only, in exactly this shape:\n"
            '{"category": "<one category>", "reasoning": "<one or two sentences>", '
            '"themes": ["<theme>", "<theme>"]}\n\nText:\n\"\"\"\n'
            + cleaned
            + '\n"""'
        )
        raw = self._call_llm(prompt, max_tokens=300)
        return parse_classification_response(raw, categories=allowed)

    def generate_background_image(self, prompt: str) -> Image.Image:
        if not prompt or not prompt.strip():
            raise AIProviderError("Please write a background prompt first.")
        self._require_token()
        client = self._make_client()
        try:
            result = client.text_to_image(
                prompt.strip(),
                model=self.settings.hf_image_model,
                timeout=self.settings.request_timeout_seconds,
            )
        except MissingCredentialsError:
            raise
        except Exception as exc:
            raise AIProviderError(
                "The hosted image service could not generate an image. It may "
                "be unavailable, rate-limited, or the configured model may not "
                f"support text-to-image. Details: {exc}"
            ) from exc
        if isinstance(result, Image.Image):
            return result.convert("RGB")
        raise AIProviderError("The image service returned an unexpected result type.")
