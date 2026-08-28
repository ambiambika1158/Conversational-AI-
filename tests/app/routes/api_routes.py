from flask import Blueprint, Response, jsonify, request
from pydantic import ValidationError

from app.config import AVAILABLE_MODELS, Config
from app.models.chat_models import ChatRequest
from app.services.gemini_service import GeminiService
from app.services.nlp_service import NLPService
from app.utils.error_handlers import APIError
from app.utils.logger import logger

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint providing system, key, and model status."""
    api_key = Config.get_api_key()
    configured = bool(api_key and api_key != "your_gemini_api_key_here")
    masked = None
    if configured and len(api_key) > 8:
        masked = f"{api_key[:6]}...{api_key[-4:]}"

    return jsonify({
        "status": "online",
        "api_key_configured": configured,
        "default_model": Config.resolve_model_name(),
        "masked_key": masked,
        "available_models": AVAILABLE_MODELS,
    }), 200


@api_bp.route("/models", methods=["GET"])
def list_models():
    """Return list of supported Gemini models."""
    return jsonify({
        "default_model": Config.resolve_model_name(),
        "models": AVAILABLE_MODELS,
    }), 200


@api_bp.route("/detect-intent", methods=["POST"])
def detect_intent_endpoint():
    """Probe endpoint to evaluate NLP intent on any text snippet."""
    data = request.get_json(silent=True) or {}
    text = data.get("text", "").strip()
    intent, confidence = NLPService.detect_intent(text)
    recommended_prompt = NLPService.build_system_prompt(
        "You are a helpful, smart, and friendly AI assistant.", intent
    )
    return jsonify({
        "intent": intent,
        "confidence": confidence,
        "recommended_system_prompt": recommended_prompt,
    }), 200


@api_bp.route("/chat", methods=["POST"])
def chat_endpoint():
    """Synchronous chat endpoint."""
    raw_data = request.get_json(silent=True)
    if raw_data is None:
        return jsonify({"error": "Invalid or missing JSON payload"}), 400

    try:
        req = ChatRequest(**raw_data)
    except ValidationError as err:
        return jsonify({"error": "Validation Error", "details": err.errors()}), 422

    api_key = Config.get_api_key(req.api_key)
    if not api_key:
        return jsonify({
            "error": "Gemini API key is missing. Set GEMINI_API_KEY in .env or pass 'api_key' in the request."
        }), 400

    try:
        result = GeminiService.generate_response(
            api_key=api_key,
            message=req.message,
            history=req.history,
            system_prompt=req.system_prompt,
            model_name=req.model,
            temperature=req.temperature,
            max_output_tokens=req.max_output_tokens or 4096,
        )
        return jsonify(result), 200
    except APIError as exc:
        return jsonify(exc.to_dict()), exc.status_code
    except Exception as exc:
        logger.exception("Unexpected error in /api/chat: %s", exc)
        return jsonify({"error": f"Internal Server Error: {str(exc)}"}), 500


@api_bp.route("/chat/stream", methods=["POST"])
def chat_stream_endpoint():
    """Server-Sent Events (SSE) streaming chat endpoint."""
    raw_data = request.get_json(silent=True)
    if raw_data is None:
        return jsonify({"error": "Invalid or missing JSON payload"}), 400

    try:
        req = ChatRequest(**raw_data)
    except ValidationError as err:
        return jsonify({"error": "Validation Error", "details": err.errors()}), 422

    api_key = Config.get_api_key(req.api_key)

    response_stream = GeminiService.generate_stream(
        api_key=api_key,
        message=req.message,
        history=req.history,
        system_prompt=req.system_prompt,
        model_name=req.model,
        temperature=req.temperature,
        max_output_tokens=req.max_output_tokens or 4096,
    )

    return Response(
        response_stream,
        mimetype="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
