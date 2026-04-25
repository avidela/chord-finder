"""JWT token encoding/decoding and password validation."""

import os
from datetime import datetime, timedelta, timezone

import jwt
from werkzeug.security import check_password_hash, generate_password_hash
from zxcvbn import zxcvbn

MIN_PASSWORD_LENGTH = 8
SECRET_KEY = os.environ.get("SECRET_KEY", "a-very-secret-key-for-dev")

# zxcvbn scores: 0=terrible, 1=weak, 2=ok, 3=good, 4=great
_MIN_ZXCVBN_SCORE = 2  # at least "ok"


def validate_password(password: str) -> str | None:
    """Return an error message if the password is too weak, or None if it's OK."""
    if len(password) < MIN_PASSWORD_LENGTH:
        return f"Password must be at least {MIN_PASSWORD_LENGTH} characters."

    result = zxcvbn(password)
    if result["score"] < _MIN_ZXCVBN_SCORE:
        feedback = result.get("feedback", {})
        suggestion = feedback.get("suggestions", [])
        warning = feedback.get("warning", "")
        parts = [warning] if warning else []
        parts.extend(suggestion[:1])
        msg = parts[0] if parts else "That password is too weak."
        return msg

    return None


def hash_password(password: str) -> str:
    return generate_password_hash(password, method="pbkdf2:sha256")


def check_password(hashed_password: str, password: str) -> bool:
    return check_password_hash(hashed_password, password)


def encode_jwt(user_id: int) -> str:
    try:
        payload = {
            "exp": datetime.now(timezone.utc) + timedelta(days=1),
            "iat": datetime.now(timezone.utc),
            "sub": str(user_id),
        }
        return jwt.encode(payload, SECRET_KEY, algorithm="HS256")
    except Exception as e:
        return str(e)


def decode_jwt(token: str) -> str:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return payload["sub"]
    except jwt.ExpiredSignatureError:
        raise PermissionError("Signature expired. Please log in again.") from None
    except jwt.InvalidTokenError:
        raise PermissionError("Invalid token. Please log in again.") from None
