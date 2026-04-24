"""Authentication endpoints."""

from flask import Blueprint, jsonify, request

from domain.songs.models import User
from infrastructure.authentication import jwt_service
from infrastructure.persistence.base import db

auth = Blueprint("auth", __name__, url_prefix="/auth")


@auth.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"message": "Username and password are required."}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({"message": "Username already exists."}), 409

    new_user = User(
        username=username, password_hash=jwt_service.hash_password(password)
    )
    db.session.add(new_user)
    db.session.commit()
    return jsonify({"message": "User created successfully."}), 201


@auth.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"message": "Username and password are required."}), 400

    user = User.query.filter_by(username=username).first()
    if not user or not jwt_service.check_password(user.password_hash, password):
        return jsonify({"message": "Invalid credentials."}), 401

    token = jwt_service.encode_jwt(user.id)
    return jsonify({"token": token})
