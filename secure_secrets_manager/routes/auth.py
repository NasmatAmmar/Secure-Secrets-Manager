from flask import Blueprint, request
from flask_limiter.util import get_remote_address

from secure_secrets_manager.extensions import db, limiter
from secure_secrets_manager.models.user import User
from secure_secrets_manager.utils.auth import generate_access_token
from secure_secrets_manager.utils.validators import validate_registration_payload


auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/register")
@limiter.limit("10 per minute", key_func=get_remote_address)
def register():
    payload = request.get_json(silent=True) or {}

    is_valid, error = validate_registration_payload(payload)
    if not is_valid:
        return {"error": error}, 400

    email = payload["email"].strip().lower()
    password = payload["password"]

    if User.query.filter_by(email=email).first() is not None:
        return {"error": "Email already registered"}, 409

    user = User(email=email)
    user.set_password(password)

    db.session.add(user)
    db.session.commit()

    return {"message": "User registered successfully"}, 201


@auth_bp.post("/login")
@limiter.limit("20 per minute", key_func=get_remote_address)
def login():
    payload = request.get_json(silent=True) or {}

    email = (payload.get("email") or "").strip().lower()
    password = payload.get("password") or ""

    user = User.query.filter_by(email=email).first()
    if user is None or not user.check_password(password):
        return {"error": "Invalid credentials"}, 401

    token = generate_access_token(user.id)
    return {"access_token": token}, 200
