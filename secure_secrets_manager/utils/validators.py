import re


EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_registration_payload(payload: dict) -> tuple[bool, str]:
    email = (payload.get("email") or "").strip().lower()
    password = payload.get("password") or ""

    if not email or not EMAIL_REGEX.match(email):
        return False, "Invalid email"
    if len(password) < 8:
        return False, "Password must be at least 8 characters"
    return True, ""


def validate_secret_payload(payload: dict) -> tuple[bool, str]:
    name = (payload.get("name") or "").strip()
    value = payload.get("value")

    if not name:
        return False, "Secret name is required"
    if not isinstance(value, str) or not value.strip():
        return False, "Secret value must be a non-empty string"

    return True, ""
