import jwt
import os
import datetime
from werkzeug.security import generate_password_hash, check_password_hash

# It's important to use a strong, secret key from environment variables in production
SECRET_KEY = os.environ.get("SECRET_KEY", "a-very-secret-key-for-dev")

def hash_password(password: str) -> str:
    """Hashes a password for storing."""
    return generate_password_hash(password, method="pbkdf2:sha256")

def check_password(hashed_password: str, password: str) -> bool:
    """Checks a password against a stored hash."""
    return check_password_hash(hashed_password, password)

def encode_jwt(user_id: int) -> str:
    """Encodes a JWT for a given user ID."""
    try:
        payload = {
            "exp": datetime.datetime.now(datetime.UTC) + datetime.timedelta(days=1),
            "iat": datetime.datetime.now(datetime.UTC),
            "sub": str(user_id)
        }
        return jwt.encode(
            payload,
            SECRET_KEY,
            algorithm="HS256"
        )
    except Exception as e:
        return str(e)

def decode_jwt(token: str):
    """Decodes a JWT."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return payload["sub"]
    except jwt.ExpiredSignatureError:
        raise PermissionError("Signature expired. Please log in again.")
    except jwt.InvalidTokenError:
        raise PermissionError("Invalid token. Please log in again.")

