"""Universal entrypoint for Gemini AI Chatbot application."""
import sys
from app import create_app
from app.config import Config
from app.utils.logger import logger

app = create_app()

if __name__ == "__main__":
    host = Config.HOST
    port = Config.PORT
    debug = Config.DEBUG

    logger.info(f"Launching Gemini AI Chatbot on http://{host}:{port}")
    logger.info(f"Model configured: {Config.resolve_model_name()}")
    app.run(host=host, port=port, debug=debug)
