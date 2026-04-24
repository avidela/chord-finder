"""@token_required decorator for protecting API endpoints."""

from functools import wraps

from flask import g, jsonify, request

from domain.songs.models import User
from infrastructure.authentication import jwt_service


def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if "Authorization" in request.headers:
            token = request.headers["Authorization"].split(" ")[1]

        if not token:
            return jsonify({"message": "Token is missing!"}), 401

        try:
            user_id = jwt_service.decode_jwt(token)
            current_user = User.query.get(user_id)
            if not current_user:
                return jsonify({"message": "User not found!"}), 401
            g.current_user = current_user
        except PermissionError as e:
            return jsonify({"message": str(e)}), 401
        except Exception as e:
            return jsonify({"message": f"An error occurred: {str(e)}"}), 500

        return f(*args, **kwargs)

    return decorated
