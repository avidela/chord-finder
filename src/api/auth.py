"""Authentication endpoints with password validation and rate limiting."""

import time
from collections import defaultdict

from flask import Blueprint, jsonify, request

from domain.songs.models import User
from infrastructure.authentication import jwt_service
from infrastructure.persistence.base import db

auth = Blueprint("auth", __name__, url_prefix="/auth")

# ── Simple in-memory rate limiter ─────────────────────────────

_attempts: dict[str, list[float]] = defaultdict(list)
_RATE_LIMIT_WINDOW = 60  # seconds
_RATE_LIMIT_MAX = 10  # max attempts per window per IP


def _is_rate_limited(ip: str) -> bool:
    now = time.time()
    window = _attempts[ip]
    # Prune old entries
    _attempts[ip] = [t for t in window if now - t < _RATE_LIMIT_WINDOW]
    return len(_attempts[ip]) >= _RATE_LIMIT_MAX


def _record_attempt(ip: str) -> None:
    _attempts[ip].append(time.time())


# ── Endpoints ─────────────────────────────────────────────────


@auth.route("/register", methods=["POST"])
def register():
    ip = request.remote_addr or "unknown"
    if _is_rate_limited(ip):
        return jsonify({"message": "Too many attempts. Try again later."}), 429

    data = request.get_json()
    username = data.get("username", "").strip()
    password = data.get("password", "")

    if not username or not password:
        _record_attempt(ip)
        return jsonify({"message": "Username and password are required."}), 400

    if User.query.filter_by(username=username).first():
        _record_attempt(ip)
        return jsonify({"message": "Username already exists."}), 409

    validation_error = jwt_service.validate_password(password)
    if validation_error:
        _record_attempt(ip)
        return jsonify({"message": validation_error}), 400

    new_user = User(
        username=username, password_hash=jwt_service.hash_password(password)
    )
    db.session.add(new_user)
    db.session.commit()
    return jsonify({"message": "User created successfully."}), 201


@auth.route("/login", methods=["POST"])
def login():
    ip = request.remote_addr or "unknown"
    if _is_rate_limited(ip):
        return jsonify({"message": "Too many attempts. Try again later."}), 429

    data = request.get_json()
    username = data.get("username", "").strip()
    password = data.get("password", "")

    if not username or not password:
        _record_attempt(ip)
        return jsonify({"message": "Username and password are required."}), 400

    user = User.query.filter_by(username=username).first()
    if not user or not jwt_service.check_password(user.password_hash, password):
        _record_attempt(ip)
        return jsonify({"message": "Invalid credentials."}), 401

    token = jwt_service.encode_jwt(user.id)
    return jsonify({"token": token})
