# Legacy export for backward compatibility
from app.models.chat_models import (
    MessagePart,
    ChatRequest,
    ChatResponse,
    IntentResponse,
    ModelInfo,
    HealthResponse,
)

__all__ = [
    "MessagePart",
    "ChatRequest",
    "ChatResponse",
    "IntentResponse",
    "ModelInfo",
    "HealthResponse",
]
