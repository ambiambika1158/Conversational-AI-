import os
from flask import Flask, jsonify
from flask_cors import CORS

from app.config import Config
from app.routes.api_routes import api_bp
from app.routes.web_routes import web_bp
from app.utils.logger import logger


def create_app(config_class=Config) -> Flask:
    """Application factory for the Gemini Chatbot Flask server."""
    app = Flask(
        __name__,
        static_folder=config_class.STATIC_DIR,
        static_url_path="/static",
    )

    # Enable CORS
    origins = config_class.get_cors_origins()
    CORS(app, origins=origins if origins != ["*"] else "*", supports_credentials=True)

    # Register Blueprints
    app.register_blueprint(api_bp)
    app.register_blueprint(web_bp)

    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"error": "Resource not found", "status_code": 404}), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({"error": "Method not allowed", "status_code": 405}), 405

    @app.errorhandler(500)
    def internal_server_error(error):
        logger.error(f"Internal server error: {error}")
        return jsonify({"error": "Internal Server Error", "status_code": 500}), 500

    logger.info("Gemini Chatbot Flask application successfully initialized")
    return app
