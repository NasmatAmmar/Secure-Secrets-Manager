from datetime import datetime

from secure_secrets_manager.extensions import db


class ShareToken(db.Model):
    __tablename__ = "share_tokens"

    id = db.Column(db.Integer, primary_key=True)
    token_hash = db.Column(db.String(128), unique=True, nullable=False, index=True)
    secret_id = db.Column(db.Integer, db.ForeignKey("secrets.id"), nullable=False, index=True)

    expires_at = db.Column(db.DateTime, nullable=False)
    used_at = db.Column(db.DateTime, nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    secret = db.relationship(
        "Secret",
        backref=db.backref("share_tokens", lazy=True, cascade="all, delete-orphan"),
    )

    @property
    def is_used(self) -> bool:
        return self.used_at is not None
