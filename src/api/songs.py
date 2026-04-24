"""Song CRUD endpoints."""

from flask import Blueprint, g, jsonify, request

from domain.songs.models import Song
from infrastructure.authentication.decorators import token_required
from infrastructure.persistence.base import db

songs = Blueprint("songs", __name__, url_prefix="/api/v1")


@songs.route("/songs", methods=["POST"])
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


@songs.route("/songs", methods=["GET"])
@token_required
def list_songs():
    songs_list = Song.query.filter_by(user_id=g.current_user.id).all()
    return jsonify(
        {"songs": [{"id": s.id, "title": s.title, "key": s.key} for s in songs_list]}
    )


@songs.route("/songs/<int:song_id>", methods=["GET", "PUT", "DELETE"])
@token_required
def song_detail(song_id):
    song = Song.query.filter_by(id=song_id, user_id=g.current_user.id).first()
    if not song:
        return jsonify({"message": "Not found"}), 404

    if request.method == "GET":
        return jsonify(
            {
                "id": song.id,
                "title": song.title,
                "key": song.key,
                "initial_voicing_id": song.initial_voicing_id,
                "progression": song.progression,
            }
        )
    elif request.method == "PUT":
        data = request.get_json()
        song.title = data.get("title", song.title)
        song.key = data.get("key", song.key)
        song.initial_voicing_id = data.get(
            "initial_voicing_id", song.initial_voicing_id
        )
        song.progression = data.get("progression", song.progression)
        db.session.commit()
        return jsonify({"message": "Updated", "song_id": song.id})
    elif request.method == "DELETE":
        db.session.delete(song)
        db.session.commit()
        return jsonify({"message": "Deleted"})
