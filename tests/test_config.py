import os
from unittest.mock import patch

from utils.config import DEFAULT_IMAGE_MODEL, DEFAULT_LLM_MODEL, get_settings


def test_defaults_and_not_configured_without_token():
    with patch.dict(os.environ, {}, clear=True):
        s = get_settings()
    assert s.hf_llm_model == DEFAULT_LLM_MODEL
    assert s.hf_image_model == DEFAULT_IMAGE_MODEL
    assert s.is_llm_configured is False
    assert s.is_image_configured is False
    assert s.request_timeout_seconds > 0


def test_env_overrides_and_configured_with_token():
    env = {"HF_TOKEN": "hf_example", "HF_LLM_MODEL": "org/custom-model"}
    with patch.dict(os.environ, env, clear=True):
        s = get_settings()
    assert s.is_llm_configured is True
    assert s.hf_llm_model == "org/custom-model"
