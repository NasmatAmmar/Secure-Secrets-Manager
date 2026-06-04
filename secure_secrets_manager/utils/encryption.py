import base64
import hashlib

from cryptography.fernet import Fernet


def derive_user_key(master_key: str, user_id: int) -> bytes:
    material = f"{master_key}:{user_id}".encode("utf-8")
    digest = hashlib.sha256(material).digest()
    return base64.urlsafe_b64encode(digest)


def encrypt_secret(plain_text: str, key: bytes) -> bytes:
    fernet = Fernet(key)
    return fernet.encrypt(plain_text.encode("utf-8"))


def decrypt_secret(cipher_text: bytes, key: bytes) -> str:
    fernet = Fernet(key)
    return fernet.decrypt(cipher_text).decode("utf-8")


def secret_hash(plain_text: str) -> str:
    return hashlib.sha256(plain_text.encode("utf-8")).hexdigest()
