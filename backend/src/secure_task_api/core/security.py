import hashlib
import secrets
from datetime import UTC, datetime, timedelta

from pwdlib import PasswordHash

_password_hash = PasswordHash.recommended()
SESSION_TTL = timedelta(hours=12)


def hash_password(password: str) -> str:
    return _password_hash.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return _password_hash.verify(password, password_hash)


def new_session_token() -> str:
    return secrets.token_urlsafe(32)


def hash_session_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def session_expiry() -> datetime:
    return datetime.now(UTC) + SESSION_TTL
