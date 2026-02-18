from __future__ import annotations

from flask import Flask
from flask_cors import CORS

from .config import get_config
from .routes.tasks import tasks_bp
from .routes.ai import ai_bp


def create_app() -> Flask:
    """Application factory for the FocusFlow AI backend."""
    app = Flask(__name__)
    cfg = get_config()

    # Basic config
    app.config["ENV"] = cfg.FLASK_ENV
    app.config["DEBUG"] = cfg.DEBUG

    # CORS – allow frontend origin
    CORS(app, resources={r"/api/*": {"origins": cfg.FRONTEND_ORIGIN}})

    # Register blueprints
    app.register_blueprint(tasks_bp, url_prefix="/api/tasks")
    app.register_blueprint(ai_bp, url_prefix="/api/ai")

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(host="0.0.0.0", port=8000)

