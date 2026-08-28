import json
from typing import Generator, List, Optional

from app.config import Config
from app.models.chat_models import MessagePart
from app.services.nlp_service import NLPService
from app.utils.error_handlers import APIError, format_gemini_error
from app.utils.logger import logger


class GeminiService:
    """Service wrapper for Google Gemini API using the modern google-genai SDK exclusively."""

    @classmethod
    def _get_model_candidates(cls, requested_model: Optional[str] = None) -> List[str]:
        """Return ordered list of real API model IDs to try, primary first then fallbacks."""
        primary = Config.resolve_model_name(requested_model)
        candidates = [primary]
        for fallback in Config.FALLBACK_MODELS:
            resolved_fallback = Config.resolve_model_name(fallback)
            if resolved_fallback not in candidates:
                candidates.append(resolved_fallback)
        return candidates

    @classmethod
    def _build_chat_history(cls, history: List[MessagePart]):
        """Convert MessagePart list into google-genai Content objects for chat history."""
        from google.genai import types
        chat_history = []
        for item in history:
            role = "user" if item.role == "user" else "model"
            chat_history.append(
                types.Content(role=role, parts=[types.Part.from_text(text=item.content)])
            )
        return chat_history

    @classmethod
    def generate_response(
        cls,
        api_key: str,
        message: str,
        history: List[MessagePart],
        system_prompt: str = "You are a helpful, smart, and friendly AI assistant.",
        model_name: Optional[str] = None,
        temperature: float = 0.7,
        max_output_tokens: int = 4096,
    ) -> dict:
        """Generate a complete synchronous response from Gemini via the Chat API."""
        if not api_key:
            raise APIError(
                message="Gemini API key is missing. Configure GEMINI_API_KEY in your .env file or settings.",
                status_code=400,
            )

        try:
            from google import genai
            from google.genai import types
        except ImportError as exc:
            raise APIError(
                message="'google-genai' package is not installed. Run: pip install google-genai",
                status_code=500,
            ) from exc

        intent, confidence = NLPService.detect_intent(message)
        effective_system_prompt = NLPService.build_system_prompt(system_prompt, intent)
        pruned_history = NLPService.prune_conversation_memory(history)
        candidate_models = cls._get_model_candidates(model_name)

        last_error = None
        client = genai.Client(api_key=api_key)

        for target_model in candidate_models:
            logger.info(f"Attempting Gemini Chat: model={target_model}, intent={intent} (conf={confidence:.2f})")
            try:
                config = types.GenerateContentConfig(
                    system_instruction=effective_system_prompt or None,
                    temperature=temperature,
                    max_output_tokens=max_output_tokens,
                )

                chat_history = cls._build_chat_history(pruned_history)

                # Use Chat.send_message — Google-recommended approach for conversational AI
                chat = client.chats.create(model=target_model, config=config, history=chat_history)
                response = chat.send_message(message)

                response_text = getattr(response, "text", None) or "No response returned by Gemini."
                return {
                    "response": response_text,
                    "model": target_model,
                    "intent": intent,
                }

            except Exception as exc:
                err_msg = str(exc)
                logger.warning(f"Gemini Chat model={target_model} error: {err_msg}")
                last_error = exc
                if "NOT_FOUND" in err_msg or "404" in err_msg:
                    logger.info(f"Model '{target_model}' not available, trying next candidate...")
                    continue
                # Non-404: surface immediately
                raise APIError(message=format_gemini_error(exc), status_code=500) from exc

        # All candidates exhausted
        friendly_err = format_gemini_error(last_error) if last_error else \
            "No available Gemini model could process your request. Please check your API key."
        raise APIError(message=friendly_err, status_code=500)

    @classmethod
    def generate_stream(
        cls,
        api_key: str,
        message: str,
        history: List[MessagePart],
        system_prompt: str = "You are a helpful, smart, and friendly AI assistant.",
        model_name: Optional[str] = None,
        temperature: float = 0.7,
        max_output_tokens: int = 4096,
    ) -> Generator[str, None, None]:
        """Stream SSE response chunks from Gemini via Chat.send_message_stream.

        Iterates through candidate models so a 404 automatically retries with the next model.
        """
        if not api_key:
            yield f"data: {json.dumps({'error': 'Gemini API key is missing. Set GEMINI_API_KEY in .env or settings.'})}\n\n"
            return

        try:
            from google import genai
            from google.genai import types
        except ImportError:
            err = "google-genai package not installed. Run: pip install google-genai"
            yield f"data: {json.dumps({'error': err})}\n\n"
            return

        intent, confidence = NLPService.detect_intent(message)
        effective_system_prompt = NLPService.build_system_prompt(system_prompt, intent)
        pruned_history = NLPService.prune_conversation_memory(history)
        candidate_models = cls._get_model_candidates(model_name)

        # Emit intent metadata immediately for frontend badge rendering
        yield f"data: {json.dumps({'meta': {'intent': intent, 'confidence': confidence, 'model': candidate_models[0]}})}\n\n"

        last_error = None
        client = genai.Client(api_key=api_key)

        for target_model in candidate_models:
            logger.info(f"Attempting Gemini stream: model={target_model}, intent={intent} (conf={confidence:.2f})")
            try:
                config = types.GenerateContentConfig(
                    system_instruction=effective_system_prompt or None,
                    temperature=temperature,
                    max_output_tokens=max_output_tokens,
                )

                chat_history = cls._build_chat_history(pruned_history)

                # Use Chat.send_message_stream — Google-recommended approach
                chat = client.chats.create(model=target_model, config=config, history=chat_history)
                stream = chat.send_message_stream(message)

                for chunk in stream:
                    text = getattr(chunk, "text", None)
                    if text:
                        yield f"data: {json.dumps({'text': text})}\n\n"

                yield f"data: {json.dumps({'done': True, 'model': target_model, 'intent': intent})}\n\n"
                return  # Success

            except Exception as exc:
                err_msg = str(exc)
                logger.warning(f"Gemini stream model={target_model} error: {err_msg}")
                last_error = exc
                if "NOT_FOUND" in err_msg or "404" in err_msg:
                    logger.info(f"Model '{target_model}' not available for streaming, trying next candidate...")
                    continue
                # Non-404 error: surface it immediately
                yield f"data: {json.dumps({'error': format_gemini_error(exc)})}\n\n"
                return

        # All candidates exhausted
        friendly_err = format_gemini_error(last_error) if last_error else \
            "No available Gemini model could process your request. Please check your API key."
        yield f"data: {json.dumps({'error': friendly_err})}\n\n"
