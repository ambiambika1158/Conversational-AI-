"""Primary application runner for Gemini AI Chatbot."""
from app import create_app
from app.config import Config
from app.utils.logger import logger

app = create_app()

if __name__ == "__main__":
    host = Config.HOST
    port = Config.PORT
    debug = Config.DEBUG

    logger.info(f"Starting Gemini AI Chatbot on http://{host}:{port} (debug={debug})")
    logger.info(f"Active default model: {Config.resolve_model_name()}")
    app.run(host=host, port=port, debug=debug)
