import logging
import os

from flask import Flask

from config import DevelopmentConfig
from secure_secrets_manager.extensions import db, jwt, limiter, migrate
from secure_secrets_manager.routes.auth import auth_bp
from secure_secrets_manager.routes.secrets import secrets_bp
from secure_secrets_manager.routes.share import share_bp


def create_app(config_object=DevelopmentConfig):
    app = Flask(__name__)
    app.config.from_object(config_object)

    os.makedirs(app.config["SECRET_STORAGE_PATH"], exist_ok=True)
    os.makedirs(os.path.join(app.root_path, "instance"), exist_ok=True)

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    limiter.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(secrets_bp)
    app.register_blueprint(share_bp)

    configure_logging(app)

    # Ensure local development has a usable schema without requiring manual migration first.
    with app.app_context():
        db.create_all()

    @app.get("/health")
    def health_check():
        return {"status": "ok"}, 200

    @app.get("/")
    def index():
        return {
            "service": "secure-secrets-manager",
            "status": "running",
            "docs": {
                "health": "/health",
                "register": "POST /register",
                "login": "POST /login",
                "create_secret": "POST /secrets",
                "list_secrets": "GET /secrets",
                "get_secret": "GET /secrets/<id>",
                "update_secret": "PUT /secrets/<id>",
                "delete_secret": "DELETE /secrets/<id>",
                "share_secret": "POST /secrets/<id>/share",
                "consume_share": "GET /share/<token>",
            },
        }, 200

    @app.get("/favicon.ico")
    def favicon():
        return "", 204

    return app


def configure_logging(app: Flask) -> None:
    app.logger.setLevel(logging.INFO)
    if not app.logger.handlers:
        stream_handler = logging.StreamHandler()
        stream_handler.setLevel(logging.INFO)
        app.logger.addHandler(stream_handler)
