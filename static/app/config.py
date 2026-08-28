import os
from typing import List, Dict
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Model alias map: display/friendly names → real Google Gemini API model IDs
# Google API for new keys uses gemini-3.6-flash as the current Flash endpoint
MODEL_ALIASES: Dict[str, str] = {
    # All flash aliases resolve to the real API endpoint
    "gemini-3.5-flash": "gemini-3.6-flash",
    "3.5-flash":        "gemini-3.6-flash",
    "3.5 flash":        "gemini-3.6-flash",
    "gemini-3.6-flash": "gemini-3.6-flash",
    "3.6-flash":        "gemini-3.6-flash",
    "3.6 flash":        "gemini-3.6-flash",
    "gemini-flash":     "gemini-3.6-flash",
    "flash":            "gemini-3.6-flash",
}

AVAILABLE_MODELS = [
    {
        "id": "gemini-3.5-flash",           # display / UI id (user-facing name)
        "api_model": "gemini-3.6-flash",    # real Google API model ID
        "alias": "gemini-3.6-flash",
        "name": "Gemini 3.5 Flash",
        "badge": "Dedicated · Ultra Fast & Smart",
        "description": "Next-generation multimodal model with low latency, deep reasoning, and high performance.",
        "is_default": True,
    },
]


class Config:
    """Central application configuration settings."""

    # Gemini Settings
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "").strip()
    # GEMINI_MODEL holds the display/alias name; resolve_model_name() maps it to the real API ID
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-3.5-flash").strip()
    DEFAULT_TEMPERATURE: float = float(os.getenv("TEMPERATURE", "0.7"))
    DEFAULT_MAX_OUTPUT_TOKENS: int = int(os.getenv("MAX_OUTPUT_TOKENS", "4096"))

    # Server Settings
    HOST: str = os.getenv("HOST", "0.0.0.0").strip()
    PORT: int = int(os.getenv("PORT", "8000"))
    DEBUG: bool = os.getenv("DEBUG", "false").lower() in ("true", "1", "yes")

    # Static Directory
    BASE_DIR: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    STATIC_DIR: str = os.path.join(BASE_DIR, "static")

    # Real API fallback sequence — only models available to new API keys
    FALLBACK_MODELS: List[str] = ["gemini-3.6-flash"]

    @classmethod
    def get_api_key(cls, override_key: str | None = None) -> str:
        """Return the active Gemini API key from parameter or environment."""
        if override_key and override_key.strip():
            return override_key.strip()
        return cls.GEMINI_API_KEY

    @classmethod
    def resolve_model_name(cls, model_name: str | None = None) -> str:
        """Resolve a display alias or model name to the real Google Gemini API model ID."""
        if not model_name or not model_name.strip():
            model_name = cls.GEMINI_MODEL or "gemini-3.6-flash"
        cleaned = model_name.strip().lower()
        return MODEL_ALIASES.get(cleaned, model_name.strip())

    @classmethod
    def get_cors_origins(cls) -> List[str]:
        """Return configured CORS allowed origins."""
        raw = os.getenv("CORS_ORIGINS", "*")
        if raw.strip() == "*":
            return ["*"]
        return [origin.strip() for origin in raw.split(",") if origin.strip()]


def get_gemini_api_key(override_key: str | None = None) -> str:
    return Config.get_api_key(override_key)


def get_default_model() -> str:
    return Config.resolve_model_name()


def get_cors_origins() -> List[str]:
    return Config.get_cors_origins()
