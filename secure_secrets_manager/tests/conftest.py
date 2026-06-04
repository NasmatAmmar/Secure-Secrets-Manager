from pathlib import Path

import pytest

from config import Config
from secure_secrets_manager import create_app
from secure_secrets_manager.extensions import db


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    JWT_SECRET_KEY = "test-jwt-secret-which-is-long-enough-32"
    ENCRYPTION_MASTER_KEY = "test-master-key"


@pytest.fixture()
def app(tmp_path: Path):
    class ConfigWithPath(TestConfig):
        SECRET_STORAGE_PATH = str(tmp_path / "secrets")

    flask_app = create_app(ConfigWithPath)

    with flask_app.app_context():
        db.create_all()

    yield flask_app

    with flask_app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


def _register(client, email="alice@example.com", password="Passw0rd!"):
    return client.post("/register", json={"email": email, "password": password})


def _login(client, email="alice@example.com", password="Passw0rd!"):
    return client.post("/login", json={"email": email, "password": password})


@pytest.fixture()
def auth_header(client):
    _register(client)
    login_response = _login(client)
    token = login_response.get_json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
