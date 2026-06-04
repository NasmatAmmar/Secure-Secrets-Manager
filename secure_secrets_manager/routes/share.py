import hashlib
import secrets
from datetime import datetime, timedelta

from flask import Blueprint, current_app
from flask_jwt_extended import get_jwt_identity, jwt_required

from secure_secrets_manager.extensions import db
from secure_secrets_manager.models.audit_log import AuditLog
from secure_secrets_manager.models.secret import Secret
from secure_secrets_manager.models.share_token import ShareToken
from secure_secrets_manager.utils.encryption import decrypt_secret, derive_user_key
from secure_secrets_manager.utils.file_store import read_secret_file


share_bp = Blueprint("share", __name__)


def _hash_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def _audit(user_id: int | None, action: str, detail: str = "", secret_id: int | None = None) -> None:
    db.session.add(AuditLog(user_id=user_id, secret_id=secret_id, action=action, detail=detail))


@share_bp.post("/secrets/<int:secret_id>/share")
@jwt_required()
def create_share(secret_id: int):
    user_id = int(get_jwt_identity())
    secret = Secret.query.filter_by(id=secret_id, user_id=user_id).first()
    if secret is None:
        return {"error": "Secret not found"}, 404

    token = secrets.token_urlsafe(32)
    expiry_minutes = current_app.config["SHARE_TOKEN_TTL_MINUTES"]

    share_token = ShareToken(
        token_hash=_hash_token(token),
        secret_id=secret.id,
        expires_at=datetime.utcnow() + timedelta(minutes=expiry_minutes),
    )

    db.session.add(share_token)
    _audit(user_id, "secret_shared", secret_id=secret.id, detail=f"ttl_minutes={expiry_minutes}")
    db.session.commit()

    return {
        "token": token,
        "expires_at": share_token.expires_at.isoformat(),
        "url": f"/share/{token}",
    }, 201


@share_bp.get("/share/<string:token>")
def consume_share(token: str):
    token_hash = _hash_token(token)
    share_token = ShareToken.query.filter_by(token_hash=token_hash).first()
    if share_token is None:
        return {"error": "Invalid share token"}, 404

    if share_token.is_used:
        return {"error": "Share token already used"}, 410

    if share_token.expires_at < datetime.utcnow():
        return {"error": "Share token expired"}, 410

    secret = share_token.secret
    user_key = derive_user_key(current_app.config["ENCRYPTION_MASTER_KEY"], secret.user_id)
    encrypted = read_secret_file(secret.file_path)
    plain_value = decrypt_secret(encrypted, user_key)

    share_token.used_at = datetime.utcnow()
    _audit(None, "shared_secret_consumed", secret_id=secret.id)
    db.session.commit()

    return {
        "id": secret.id,
        "name": secret.name,
        "description": secret.description,
        "tags": secret.tags,
        "value": plain_value,
    }, 200
