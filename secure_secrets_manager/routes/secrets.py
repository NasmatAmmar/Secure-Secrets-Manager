from flask import Blueprint, current_app, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from secure_secrets_manager.extensions import db
from secure_secrets_manager.models.audit_log import AuditLog
from secure_secrets_manager.models.secret import Secret
from secure_secrets_manager.utils.encryption import (
    decrypt_secret,
    derive_user_key,
    encrypt_secret,
    secret_hash,
)
from secure_secrets_manager.utils.file_store import (
    read_secret_file,
    remove_secret_file,
    write_secret_file,
)
from secure_secrets_manager.utils.validators import validate_secret_payload


secrets_bp = Blueprint("secrets", __name__)


def _current_user_id() -> int:
    return int(get_jwt_identity())


def _audit(user_id: int | None, action: str, detail: str = "", secret_id: int | None = None) -> None:
    db.session.add(AuditLog(user_id=user_id, secret_id=secret_id, action=action, detail=detail))


@secrets_bp.post("/secrets")
@jwt_required()
def create_secret():
    payload = request.get_json(silent=True) or {}
    is_valid, error = validate_secret_payload(payload)
    if not is_valid:
        return {"error": error}, 400

    user_id = _current_user_id()
    plain_value = payload["value"]

    secret = Secret(
        user_id=user_id,
        name=payload["name"].strip(),
        description=(payload.get("description") or "").strip() or None,
        tags=(payload.get("tags") or "").strip() or None,
        file_path="pending",
        content_hash=secret_hash(plain_value),
    )

    db.session.add(secret)
    db.session.flush()

    user_key = derive_user_key(current_app.config["ENCRYPTION_MASTER_KEY"], user_id)
    encrypted = encrypt_secret(plain_value, user_key)
    file_path = write_secret_file(
        current_app.config["SECRET_STORAGE_PATH"], user_id=user_id, secret_id=secret.id, encrypted_bytes=encrypted
    )

    secret.file_path = file_path

    _audit(user_id, "secret_created", secret_id=secret.id)
    db.session.commit()

    return {"id": secret.id, "name": secret.name, "message": "Secret stored"}, 201


@secrets_bp.get("/secrets")
@jwt_required()
def list_secrets():
    user_id = _current_user_id()
    records = Secret.query.filter_by(user_id=user_id).order_by(Secret.created_at.desc()).all()

    response = [
        {
            "id": item.id,
            "name": item.name,
            "description": item.description,
            "tags": item.tags,
            "created_at": item.created_at.isoformat(),
            "updated_at": item.updated_at.isoformat(),
        }
        for item in records
    ]

    _audit(user_id, "secret_listed", detail=f"count={len(response)}")
    db.session.commit()

    return {"items": response}, 200


@secrets_bp.get("/secrets/<int:secret_id>")
@jwt_required()
def get_secret(secret_id: int):
    user_id = _current_user_id()
    secret = Secret.query.filter_by(id=secret_id, user_id=user_id).first()
    if secret is None:
        return {"error": "Secret not found"}, 404

    encrypted = read_secret_file(secret.file_path)
    user_key = derive_user_key(current_app.config["ENCRYPTION_MASTER_KEY"], user_id)
    plain_value = decrypt_secret(encrypted, user_key)

    _audit(user_id, "secret_retrieved", secret_id=secret.id)
    db.session.commit()

    return {
        "id": secret.id,
        "name": secret.name,
        "description": secret.description,
        "tags": secret.tags,
        "value": plain_value,
    }, 200


@secrets_bp.put("/secrets/<int:secret_id>")
@jwt_required()
def update_secret(secret_id: int):
    user_id = _current_user_id()
    secret = Secret.query.filter_by(id=secret_id, user_id=user_id).first()
    if secret is None:
        return {"error": "Secret not found"}, 404

    payload = request.get_json(silent=True) or {}
    name = payload.get("name")
    description = payload.get("description")
    tags = payload.get("tags")

    if name is not None:
        name = name.strip()
        if not name:
            return {"error": "Name cannot be empty"}, 400
        secret.name = name

    if description is not None:
        secret.description = description.strip() or None

    if tags is not None:
        secret.tags = tags.strip() or None

    _audit(user_id, "secret_updated", secret_id=secret.id)
    db.session.commit()

    return {"message": "Secret metadata updated"}, 200


@secrets_bp.delete("/secrets/<int:secret_id>")
@jwt_required()
def delete_secret(secret_id: int):
    user_id = _current_user_id()
    secret = Secret.query.filter_by(id=secret_id, user_id=user_id).first()
    if secret is None:
        return {"error": "Secret not found"}, 404

    remove_secret_file(secret.file_path)
    db.session.delete(secret)

    _audit(user_id, "secret_deleted", secret_id=secret_id)
    db.session.commit()

    return {"message": "Secret deleted"}, 200
