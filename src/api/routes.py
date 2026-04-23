from dependency_injector.wiring import Provide, inject
from flask import Blueprint, jsonify

from containers import Container
from services import ChordService, FrettingService, TabFormatter

# Create a Blueprint for the API
api_blueprint = Blueprint("api", __name__, url_prefix="/api/v1")


@api_blueprint.route("/chords/<string:chord_name>")
@inject
def get_chord_fingerings(
    chord_name: str,
    chord_service: ChordService = Provide[Container.chord_service],
    fretting_service: FrettingService = Provide[Container.fretting_service],
    tab_formatter: TabFormatter = Provide[Container.tab_formatter],
):
    """
    API endpoint that finds and returns chord fingerings.
    Services are injected by the dependency-injector container.
    """
    try:
        notes = chord_service.get_notes(chord_name)
        fingerings = fretting_service.find_fingerings(notes)

        if not fingerings:
            return (
                jsonify({"error": "No playable fingerings found for this chord."}),
                404,
            )

        formatted_tabs = [tab_formatter.format(f) for f in fingerings]

        return jsonify(
            {
                "chord": chord_name,
                "fingerings": formatted_tabs,
                "count": len(formatted_tabs),
            }
        )

    except ValueError as e:
        return jsonify({"error": str(e)}), 400  # Bad request for an invalid chord
    except Exception as e:
        # Log the exception here in a real app
        return jsonify({"error": f"An unexpected server error occurred: {e}"}), 500
