from typing import Any, Dict
from app.utils.logger import logger


class APIError(Exception):
    """Custom application API Exception."""

    def __init__(self, message: str, status_code: int = 400, details: Any = None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.details = details

    def to_dict(self) -> Dict[str, Any]:
        result = {"error": self.message, "status_code": self.status_code}
        if self.details:
            result["details"] = self.details
        return result


def format_gemini_error(exc: Exception) -> str:
    """Translate raw SDK exceptions into helpful, user-facing error messages."""
    error_str = str(exc)
    logger.error(f"Gemini API Exception: {error_str}")

    if "API_KEY_INVALID" in error_str or "API key not valid" in error_str or "400" in error_str and "key" in error_str.lower():
        return "Invalid Gemini API Key. Please verify your GEMINI_API_KEY in the .env file or input field."
    if "RESOURCE_EXHAUSTED" in error_str or "429" in error_str or "quota" in error_str.lower():
        return "Gemini API rate limit or quota exceeded. Please wait a few moments before sending another request."
    if "PERMISSION_DENIED" in error_str or "403" in error_str:
        return "Access denied to the specified Gemini model. Ensure your API key has permissions for this model."
    if "NOT_FOUND" in error_str or "404" in error_str:
        return f"The requested model was not found. Please try switching to 'gemini-2.5-flash' or 'gemini-1.5-flash'."
    if "SAFETY" in error_str or "blocked" in error_str.lower():
        return "Response was blocked by safety filters. Please rephrase your prompt."
    if "timed out" in error_str.lower() or "timeout" in error_str.lower():
        return "Request timed out while contacting Gemini API. Please check your network connection and retry."

    return f"Gemini API Error: {error_str}"
