from dependency_injector.wiring import Provide, inject
from flask import Blueprint, jsonify, request, g

from auth.decorators import token_required
from containers import Container
from domain_models import Fingering, Song, db
from services import ChordService, FrettingService, TabFormatter, VoiceLeadingService

# Create a Blueprint for the API
api_blueprint = Blueprint("api", __name__, url_prefix="/api/v1")


@api_blueprint.route("/songs", methods=["POST"])
@token_required
def create_song():
    """Creates a new song for the logged-in user."""
    data = request.get_json()
    current_user = g.current_user

    new_song = Song(
        title=data.get("title"),
        key=data.get("key"),
        user_id=current_user.id,
        initial_voicing_id=data.get("initial_voicing_id"),
        progression=data.get("progression", []),
    )
    db.session.add(new_song)
    db.session.commit()

    return jsonify({"message": "Song created!", "song_id": new_song.id}), 201


@api_blueprint.route("/songs", methods=["GET"])
@token_required
def get_songs():
    """Gets all songs for the logged-in user."""
    current_user = g.current_user
    songs = Song.query.filter_by(user_id=current_user.id).all()
    
    output = []
    for song in songs:
        song_data = {
            "id": song.id,
            "title": song.title,
            "key": song.key,
        }
        output.append(song_data)
        
    return jsonify({"songs": output})


@api_blueprint.route("/songs/<int:song_id>", methods=["GET", "PUT", "DELETE"])
@token_required
def song_detail(song_id):
    current_user = g.current_user
    song = Song.query.filter_by(id=song_id, user_id=current_user.id).first()

    if not song:
        return jsonify({"message": "Song not found or unauthorized"}), 404

    if request.method == "GET":
        return jsonify({
            "id": song.id,
            "title": song.title,
            "key": song.key,
            "initial_voicing_id": song.initial_voicing_id,
            "progression": song.progression,
        })

    elif request.method == "PUT":
        data = request.get_json()
        song.title = data.get("title", song.title)
        song.key = data.get("key", song.key)
        song.initial_voicing_id = data.get("initial_voicing_id", song.initial_voicing_id)
        song.progression = data.get("progression", song.progression)
        db.session.commit()
        return jsonify({"message": "Song updated!", "song_id": song.id})

    elif request.method == "DELETE":
        db.session.delete(song)
        db.session.commit()
        return jsonify({"message": "Song deleted!"})


@api_blueprint.route("/voice-leading", methods=["POST"])
@inject
def get_voice_led_progression(
    voice_leading_service: VoiceLeadingService = Provide[Container.voice_leading_service],
    tab_formatter: TabFormatter = Provide[Container.tab_formatter],
):
    """
    API endpoint to get a voice-led progression for a given list of chord names.
    """
    data = request.get_json()
    chord_names = data.get("chord_names")
    initial_voicing_id = data.get("initial_voicing_id")

    if not isinstance(chord_names, list) or not chord_names:
        return jsonify({"error": "A list of 'chord_names' is required."}), 400

    try:
        progression = voice_leading_service.find_voice_led_progression(chord_names, initial_voicing_id)
        
        # Format voicings into tabs for the frontend
        for item in progression:
            # We convert the list of frets back to a Fingering object to use the formatter
            fingering_obj = Fingering(frets=tuple(item["voicing_frets"]))
            item["formatted_tab"] = tab_formatter.format(fingering_obj)

        return jsonify({"progression": progression})
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"An unexpected error occurred: {str(e)}"}), 500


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
