from dependency_injector.wiring import Provide, inject
from flask import Blueprint, jsonify, request, g

from auth.decorators import token_required
from containers import Container
from domain_models import Fingering, Song, db
from services import (
    ChordService,
    FrettingService,
    TabFormatter,
    VoiceLeadingService,
    KeyService,
    TheoryService,
    VoicingNamer,
)
from implementations.fingering_calculator import FingeringCalculator
from implementations.voicing_ref import VoicingRef

api = Blueprint("api", __name__, url_prefix="/api/v1")


# ── Chord lookup ──────────────────────────────────────────────

@api.route("/chords/<string:chord_name>")
@inject
def get_chord(
    chord_name: str,
    chord_service: ChordService = Provide[Container.chord_service],
    fretting_service: FrettingService = Provide[Container.fretting_service],
    tab_formatter: TabFormatter = Provide[Container.tab_formatter],
    theory_service: TheoryService = Provide[Container.theory_service],
    fingering_calculator: FingeringCalculator = Provide[Container.fingering_calculator],  # type: ignore[arg-type]
    voicing_namer: VoicingNamer = Provide[Container.voicing_namer],  # type: ignore[arg-type]
):
    try:
        theory = theory_service.get_chord_spelling(chord_name)
        notes = chord_service.get_notes(chord_name)
        fingerings = fretting_service.find_fingerings(notes)

        voicings = []
        for i, f in enumerate(fingerings):
            frets_list = list(f.frets)
            fingers_list = fingering_calculator.calculate(frets_list)
            if not fingering_calculator.is_valid(frets_list, fingers_list):
                continue  # skip physically impossible voicings
            voicings.append({
                "id": -(i + 1),
                "name": voicing_namer.name(frets_list, fingers_list),
                "frets": frets_list,
                "fingers": fingers_list,
                "formatted_tab": tab_formatter.format(f),
            })

        return jsonify({
            "chord": chord_name,
            "root": theory["root"],
            "quality": theory["quality"],
            "notes": theory["notes"],
            "spelling": theory["spelling"],
            "formula": theory["formula"],
            "voicings": voicings,
            "count": len(voicings),
        })
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ── Key & diatonic ─────────────────────────────────────────────

@api.route("/keys/<string:key_name>")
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


# ── Theory ─────────────────────────────────────────────────────

@api.route("/theory/<string:chord_name>")
@inject
def get_theory(
    chord_name: str,
    theory_service: TheoryService = Provide[Container.theory_service],
):
    try:
        return jsonify(theory_service.get_chord_spelling(chord_name))
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@api.route("/chord-qualities")
@inject
def get_qualities(
    theory_service: TheoryService = Provide[Container.theory_service],
):
    return jsonify({"qualities": theory_service.get_available_qualities()})


# ── Voice leading ──────────────────────────────────────────────

@api.route("/voice-leading", methods=["POST"])
@inject
def voice_leading(
    voice_leading_service: VoiceLeadingService = Provide[Container.voice_leading_service],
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


# ── Songs CRUD ─────────────────────────────────────────────────

@api.route("/songs", methods=["POST"])
@token_required
def create_song():
    data = request.get_json()
    song = Song(
        title=data.get("title"),
        key=data.get("key"),
        user_id=g.current_user.id,
        initial_voicing_id=data.get("initial_voicing_id"),
        progression=data.get("progression", []),
    )
    db.session.add(song)
    db.session.commit()
    return jsonify({"message": "Song created!", "song_id": song.id}), 201


@api.route("/songs", methods=["GET"])
@token_required
def list_songs():
    songs = Song.query.filter_by(user_id=g.current_user.id).all()
    return jsonify({
        "songs": [{"id": s.id, "title": s.title, "key": s.key} for s in songs]
    })


@api.route("/songs/<int:song_id>", methods=["GET", "PUT", "DELETE"])
@token_required
def song_detail(song_id):
    song = Song.query.filter_by(id=song_id, user_id=g.current_user.id).first()
    if not song:
        return jsonify({"message": "Not found"}), 404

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
        return jsonify({"message": "Updated", "song_id": song.id})
    elif request.method == "DELETE":
        db.session.delete(song)
        db.session.commit()
        return jsonify({"message": "Deleted"})
