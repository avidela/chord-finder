"""Song CRUD and public song endpoints."""

from flask import Blueprint, g, jsonify, request

from domain.songs.models import Song
from infrastructure.authentication.decorators import token_required
from infrastructure.persistence.base import db

songs = Blueprint("songs", __name__, url_prefix="/api/v1")


# ── Public (no auth) ─────────────────────────────────────────


@songs.route("/songs/public")
def list_public():
    public = Song.query.filter_by(is_public=True).order_by(Song.created_at.desc()).all()
    return jsonify(
        {
            "songs": [
                {
                    "id": s.id,
                    "title": s.title,
                    "key": s.key,
                    "created_at": s.created_at.isoformat() if s.created_at else None,
                }
                for s in public
            ]
        }
    )


@songs.route("/songs/public/<int:song_id>")
def get_public(song_id):
    song = Song.query.filter_by(id=song_id, is_public=True).first()
    if not song:
        return jsonify({"message": "Not found"}), 404

    author = song.user.username if song.user else "Unknown"
    return jsonify(
        {
            "id": song.id,
            "title": song.title,
            "key": song.key,
            "author": author,
            "created_at": song.created_at.isoformat() if song.created_at else None,
            "initial_voicing_id": song.initial_voicing_id,
            "progression": song.progression,
        }
    )


# ── Authenticated CRUD ────────────────────────────────────────


@songs.route("/songs", methods=["POST"])
@token_required
def create_song():
    data = request.get_json()
    song = Song(
        title=data.get("title"),
        key=data.get("key"),
        user_id=g.current_user.id,
        is_public=data.get("is_public", False),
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
        {
            "songs": [
                {"id": s.id, "title": s.title, "key": s.key, "is_public": s.is_public}
                for s in songs_list
            ]
        }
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
                "is_public": song.is_public,
                "initial_voicing_id": song.initial_voicing_id,
                "progression": song.progression,
            }
        )
    elif request.method == "PUT":
        data = request.get_json()
        song.title = data.get("title", song.title)
        song.key = data.get("key", song.key)
        if "is_public" in data:
            song.is_public = data["is_public"]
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


# ── Copy public song to own library ───────────────────────────


@songs.route("/songs/<int:song_id>/copy", methods=["POST"])
@token_required
def copy_song(song_id):
    original = Song.query.filter_by(id=song_id, is_public=True).first()
    if not original:
        return jsonify({"message": "Public song not found"}), 404

    copy = Song(
        title=original.title + " (copy)",
        key=original.key,
        user_id=g.current_user.id,
        is_public=False,
        initial_voicing_id=original.initial_voicing_id,
        progression=original.progression,
    )
    db.session.add(copy)
    db.session.commit()
    return jsonify({"message": "Copied!", "song_id": copy.id}), 201
