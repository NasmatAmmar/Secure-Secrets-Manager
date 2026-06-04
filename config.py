import os
from datetime import timedelta


BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "change-me-in-production")
    JWT_SECRET_KEY = os.getenv(
        "JWT_SECRET_KEY", "change-me-too-with-at-least-32-random-characters"
    )

    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{os.path.join(BASE_DIR, 'secure_secrets_manager', 'instance', 'app.db')}",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=8)
    SHARE_TOKEN_TTL_MINUTES = int(os.getenv("SHARE_TOKEN_TTL_MINUTES", "30"))
    RATELIMIT_STORAGE_URI = os.getenv("RATELIMIT_STORAGE_URI", "memory://")

    # Root folder for encrypted secret payload files.
    SECRET_STORAGE_PATH = os.getenv(
        "SECRET_STORAGE_PATH",
        os.path.join(BASE_DIR, "secure_secrets_manager", "secrets_data"),
    )

    # Master key material used for deriving per-user encryption keys.
    ENCRYPTION_MASTER_KEY = os.getenv(
        "ENCRYPTION_MASTER_KEY", "replace-with-strong-random-value"
    )


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False

