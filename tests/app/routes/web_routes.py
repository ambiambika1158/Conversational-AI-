import os
from flask import Blueprint, send_from_directory
from app.config import Config

web_bp = Blueprint("web", __name__)


@web_bp.route("/", methods=["GET"])
def index():
    """Serve the single-page application frontend."""
    return send_from_directory(Config.STATIC_DIR, "index.html")


@web_bp.route("/static/<path:filename>", methods=["GET"])
def serve_static(filename: str):
    """Serve static assets (CSS, JS, images, fonts)."""
    return send_from_directory(Config.STATIC_DIR, filename)
