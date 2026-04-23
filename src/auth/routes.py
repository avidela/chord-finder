from flask import Blueprint, request, jsonify
from domain_models import db, User
from auth import services as auth_services

auth_blueprint = Blueprint("auth", __name__, url_prefix="/auth")

@auth_blueprint.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"message": "Username and password are required."}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({"message": "Username already exists."}), 409

    new_user = User(
        username=username,
        password_hash=auth_services.hash_password(password)
    )
    db.session.add(new_user)
    db.session.commit()

    return jsonify({"message": "User created successfully."}), 201


@auth_blueprint.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"message": "Username and password are required."}), 400

    user = User.query.filter_by(username=username).first()

    if not user or not auth_services.check_password(user.password_hash, password):
        return jsonify({"message": "Invalid credentials."}), 401
    
    token = auth_services.encode_jwt(user.id)

    return jsonify({"token": token})
