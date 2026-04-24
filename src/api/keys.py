"""Key and diatonic chord endpoints."""

from dependency_injector.wiring import Provide, inject
from flask import Blueprint, jsonify

from domain.interfaces import KeyService
from infrastructure.dependency.container import Container

keys = Blueprint("keys", __name__, url_prefix="/api/v1")


@keys.route("/keys/<string:key_name>")
@inject
def get_key(
    key_name: str,
    key_service: KeyService = Provide[Container.key_service],
):
    try:
        data = key_service.get_diatonic_chords(key_name.upper())
        data["common_progressions"] = key_service.get_common_progressions()
        return jsonify(data)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
