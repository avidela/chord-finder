"""JWT token encoding/decoding."""

import datetime
import os

import jwt
from werkzeug.security import check_password_hash, generate_password_hash

SECRET_KEY = os.environ.get("SECRET_KEY", "a-very-secret-key-for-dev")


def hash_password(password: str) -> str:
    return generate_password_hash(password, method="pbkdf2:sha256")


def check_password(hashed_password: str, password: str) -> bool:
    return check_password_hash(hashed_password, password)


def encode_jwt(user_id: int) -> str:
    try:
        payload = {
            "exp": datetime.datetime.now(datetime.UTC) + datetime.timedelta(days=1),
            "iat": datetime.datetime.now(datetime.UTC),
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
