"""AI provider tests -- all external calls are faked. No network, no token
for the real service, no paid calls."""
import pytest
from PIL import Image

from utils.ai_provider import (
    AIProvider,
    AIProviderError,
    MissingCredentialsError,
    parse_classification_response,
)
from utils.config import Settings


def _settings(token="test-token"):
    return Settings(hf_token=token, hf_llm_model="fake/model", hf_image_model="fake/image")


class _Msg:
    def __init__(self, content):
        self.message = type("M", (), {"content": content})()


class FakeClient:
    """Mimics the small slice of InferenceClient the provider uses."""

    def __init__(self, reply="ok", image=None, error=None):
        self.reply, self.image, self.error = reply, image, error
        self.calls = []

    def chat_completion(self, messages, model, max_tokens, timeout=None):
        self.calls.append(messages)
        if self.error:
            raise self.error
        return type("R", (), {"choices": [_Msg(self.reply)]})()

    def text_to_image(self, prompt, model, timeout=None):
        if self.error:
            raise self.error
        return self.image


# ---- parsing ------------------------------------------------------------

def test_parse_classification_good_json():
    out = parse_classification_response(
        '{"category": "positive", "reasoning": "It praises the product.", "themes": ["quality"]}',
        categories=["positive", "negative", "neutral"],
    )
    assert out == {"category": "positive", "reasoning": "It praises the product.", "themes": ["quality"]}


def test_parse_classification_strips_code_fence():
    out = parse_classification_response('```json\n{"category": "negative", "themes": []}\n```')
    assert out["category"] == "negative"


def test_parse_classification_malformed_raises():
    for bad in ("not json at all", "{broken json", '{"reasoning": "no category"}', "[1,2]"):
        with pytest.raises(AIProviderError):
            parse_classification_response(bad)


def test_parse_classification_unknown_category_raises():
    with pytest.raises(AIProviderError):
        parse_classification_response(
            '{"category": "angry"}', categories=["positive", "negative"]
        )


# ---- provider behaviour ---------------------------------------------------

def test_missing_credentials_raises():
    provider = AIProvider(settings=_settings(token=""), client=FakeClient())
    with pytest.raises(MissingCredentialsError):
        provider.summarize_text("Some text to summarise.")


def test_summarize_with_fake_client():
    provider = AIProvider(settings=_settings(), client=FakeClient(reply="A short summary."))
    assert provider.summarize_text("Long text here.", mode="concise") == "A short summary."


def test_summarize_rejects_empty_text():
    provider = AIProvider(settings=_settings(), client=FakeClient())
    with pytest.raises(Exception):  # ValidationError from shared validation
        provider.summarize_text("   ")


def test_summarize_api_failure_raises_provider_error():
    provider = AIProvider(settings=_settings(), client=FakeClient(error=RuntimeError("503 mocked")))
    with pytest.raises(AIProviderError):
        provider.summarize_text("Some text.")


def test_classify_with_fake_client():
    reply = '{"category": "neutral", "reasoning": "Factual tone.", "themes": ["delivery"]}'
    provider = AIProvider(settings=_settings(), client=FakeClient(reply=reply))
    out = provider.classify_text("The package arrived on Tuesday.", ["positive", "negative", "neutral"])
    assert out["category"] == "neutral"
    assert out["themes"] == ["delivery"]


def test_classify_malformed_model_output_raises():
    provider = AIProvider(settings=_settings(), client=FakeClient(reply="I think it is positive!"))
    with pytest.raises(AIProviderError):
        provider.classify_text("Great!", ["positive", "negative"])


def test_generate_background_with_fake_client():
    img = Image.new("RGB", (32, 32), (1, 2, 3))
    provider = AIProvider(settings=_settings(), client=FakeClient(image=img))
    out = provider.generate_background_image("a calm beach at sunset")
    assert out.size == (32, 32)


def test_generate_background_missing_credentials():
    provider = AIProvider(settings=_settings(token=""), client=FakeClient(image=Image.new("RGB", (4, 4))))
    with pytest.raises(MissingCredentialsError):
        provider.generate_background_image("a beach")


def test_generate_background_api_failure():
    provider = AIProvider(settings=_settings(), client=FakeClient(error=RuntimeError("rate limited (mocked)")))
    with pytest.raises(AIProviderError):
        provider.generate_background_image("a beach")
