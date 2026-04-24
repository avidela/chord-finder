"""Voice leading endpoint."""

from dependency_injector.wiring import Provide, inject
from flask import Blueprint, jsonify, request

from domain.fretboard.models import Fingering
from domain.interfaces import TabFormatter, VoiceLeadingService
from infrastructure.dependency.container import Container

voice_leading = Blueprint("voice_leading", __name__, url_prefix="/api/v1")


@voice_leading.route("/voice-leading", methods=["POST"])
@inject
def voice_lead(
    voice_leading_service: VoiceLeadingService = Provide[
        Container.voice_leading_service
    ],
    tab_formatter: TabFormatter = Provide[Container.tab_formatter],
):
    data = request.get_json()
    chord_names = data.get("chord_names")
    initial_id = data.get("initial_voicing_id")

    if not isinstance(chord_names, list) or not chord_names:
        return jsonify({"error": "'chord_names' list required."}), 400

    try:
        progression = voice_leading_service.find_voice_led_progression(
            chord_names, initial_id
        )
        for item in progression:
            f = Fingering(frets=tuple(item["voicing_frets"]))
            item["formatted_tab"] = tab_formatter.format(f)
        return jsonify({"progression": progression})
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500
