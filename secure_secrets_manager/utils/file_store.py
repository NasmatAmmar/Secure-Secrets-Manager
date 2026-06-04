import os
import stat
from pathlib import Path


FILE_MODE = 0o600


def write_secret_file(base_dir: str, user_id: int, secret_id: int, encrypted_bytes: bytes) -> str:
    user_dir = Path(base_dir) / f"user_{user_id}"
    user_dir.mkdir(parents=True, exist_ok=True)

    file_path = user_dir / f"secret_{secret_id}.bin"

    with open(file_path, "wb") as target:
        target.write(encrypted_bytes)

    os.chmod(file_path, FILE_MODE)
    return str(file_path)


def read_secret_file(file_path: str) -> bytes:
    with open(file_path, "rb") as source:
        return source.read()


def remove_secret_file(file_path: str) -> None:
    if os.path.exists(file_path):
        os.remove(file_path)


def is_file_owner_only(file_path: str) -> bool:
    mode = stat.S_IMODE(os.stat(file_path).st_mode)
    return mode == FILE_MODE
