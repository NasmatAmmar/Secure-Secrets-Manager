from datetime import datetime

from secure_secrets_manager.extensions import db


class AuditLog(db.Model):
    __tablename__ = "audit_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True, index=True)
    secret_id = db.Column(db.Integer, db.ForeignKey("secrets.id"), nullable=True, index=True)

    action = db.Column(db.String(120), nullable=False)
    detail = db.Column(db.String(512), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
