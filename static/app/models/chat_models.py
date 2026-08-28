from typing import List, Optional
from pydantic import BaseModel, Field, field_validator


class MessagePart(BaseModel):
    """Represents a single turn in a conversation."""
    role: str = Field(..., description="Role of the sender: 'user' or 'model'/'assistant'")
    content: str = Field(..., min_length=1, description="Message text content")

    @field_validator("role")
    @classmethod
    def normalize_role(cls, value: str) -> str:
        normalized = value.strip().lower()
        if normalized in {"user", "human"}:
            return "user"
        return "model"

    @field_validator("content")
    @classmethod
    def validate_content(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Message content cannot be empty")
        return cleaned


class ChatRequest(BaseModel):
    """Payload sent by the frontend for generating responses."""
    message: str = Field(..., min_length=1, description="Current user prompt")
    api_key: Optional[str] = Field(default=None, description="Optional override API key")
    history: List[MessagePart] = Field(default_factory=list, description="Previous conversation turns")
    system_prompt: str = Field(
        default="You are a helpful, smart, and friendly AI assistant.",
        description="Base system instruction for the LLM",
    )
    model: Optional[str] = Field(default=None, description="Model identifier (e.g. gemini-2.5-flash)")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0, description="Sampling temperature")
    max_output_tokens: Optional[int] = Field(default=4096, ge=64, le=32768, description="Max response tokens")

    @field_validator("message")
    @classmethod
    def validate_message(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("User message cannot be empty")
        return cleaned

    @field_validator("system_prompt")
    @classmethod
    def validate_system_prompt(cls, value: str) -> str:
        cleaned = value.strip()
        return cleaned or "You are a helpful, smart, and friendly AI assistant."


class ChatResponse(BaseModel):
    """Response returned for synchronous chat endpoint."""
    response: str
    model: str
    intent: Optional[str] = None


class IntentResponse(BaseModel):
    """Intent classification result."""
    intent: str
    confidence: float
    recommended_system_prompt: str


class ModelInfo(BaseModel):
    """Information for a supported Gemini model."""
    id: str
    alias: Optional[str] = None
    name: str
    badge: str
    description: str
    is_default: bool = False


class HealthResponse(BaseModel):
    """Backend status response."""
    status: str
    api_key_configured: bool
    default_model: str
    masked_key: Optional[str] = None
    available_models: List[ModelInfo] = Field(default_factory=list)
