"""Voice leading endpoint."""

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
    """Score voicings and return the best index.

    Body:
        prev_frets: list of 6 frets for the previous chord
        anchor_frets: list of 6 frets for the block anchor
        options: list of { id, frets }
        character: "intimate" | "building" | "open" (optional)
        memory_voicing_id: int (optional)

    Returns: { best_index: int }
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body required"}), 400

    try:
        selector = VoicingSelector()
        best_id = selector.select_best(
            {"frets": data["prev_frets"], "id": -1},
            {"frets": data["anchor_frets"], "id": -2},
            [
                {"id": v.get("id", -i), "frets": v["frets"]}
                for i, v in enumerate(data["options"])
            ],
            character=data.get("character", "intimate"),
            memory_voicing_id=data.get("memory_voicing_id"),
        )
        # Find the index of the best voicing
        best_index = next(
            (i for i, v in enumerate(data["options"]) if v.get("id", -i) == best_id),
            0,
        )
        return jsonify({"best_index": best_index})
    except (KeyError, TypeError) as e:
        return jsonify({"error": str(e)}), 400
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500
