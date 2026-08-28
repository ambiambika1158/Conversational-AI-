import pytest
from app.config import Config
from app.models.chat_models import MessagePart
from app.services.gemini_service import GeminiService
from app.utils.error_handlers import APIError, format_gemini_error


def test_model_alias_resolution():
    assert Config.resolve_model_name("gemini-3.5-flash") == "gemini-3.5-flash"
    assert Config.resolve_model_name("gemini-flash") == "gemini-3.5-flash"
    assert Config.resolve_model_name("3.5-flash") == "gemini-3.5-flash"
    assert Config.resolve_model_name(None) == Config.GEMINI_MODEL


def test_missing_api_key_raises_api_error():
    with pytest.raises(APIError) as exc_info:
        GeminiService.generate_response(
            api_key="",
            message="Hello Gemini",
            history=[],
        )
    assert exc_info.value.status_code == 400
    assert "missing" in exc_info.value.message.lower()


def test_format_gemini_error_translation():
    err_invalid_key = Exception("API_KEY_INVALID: Key not recognized")
    msg = format_gemini_error(err_invalid_key)
    assert "Invalid Gemini API Key" in msg

    err_quota = Exception("RESOURCE_EXHAUSTED: 429 quota exceeded")
    msg_quota = format_gemini_error(err_quota)
    assert "rate limit or quota exceeded" in msg_quota


def test_generate_stream_empty_key_yields_error():
    stream = GeminiService.generate_stream(
        api_key="",
        message="Hello",
        history=[],
    )
    first_chunk = next(stream)
    assert "error" in first_chunk
