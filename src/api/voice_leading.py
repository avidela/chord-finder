"""Voice leading endpoints — thin routes, logic in domain layer."""

from dependency_injector.wiring import Provide, inject
from flask import Blueprint, jsonify, request

from domain.fretboard.models import Fingering
from domain.interfaces import TabFormatter, VoiceLeadingService
from domain.voicings.selector import VoicingSelector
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


@voice_leading.route("/voice-leading/pick", methods=["POST"])
def pick_voicing():
    """Pick best voicing — delegates to VoicingSelector."""
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body required"}), 400

    try:
        result = VoicingSelector().pick(
            root=data.get("root", ""),
            quality=data.get("quality", "major"),
            previous_chords=data.get("previous_chords", []),
            character=data.get("character"),
            filters=data.get("filters"),
        )
        if result.get("best_id") is None:
            return jsonify(result), 404
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@voice_leading.route("/voice-leading/recalc", methods=["POST"])
def recalc_voice_leading():
    """Recalculate voice leading — delegates to VoicingSelector."""
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body required"}), 400

    try:
        indices = VoicingSelector().recalc(
            chords=data.get("chords", []),
            from_idx=data.get("from_idx", 0),
        )
        return jsonify({"indices": indices})
    except Exception as e:
        return jsonify({"error": str(e)}), 500
