"""Songbook (setlist) endpoints."""

from flask import Blueprint, g, jsonify, request

from domain.songs.models import Song, Songbook
from infrastructure.authentication.decorators import token_required
from infrastructure.persistence.base import db

songbooks = Blueprint("songbooks", __name__, url_prefix="/api/v1")


@songbooks.route("/songbooks", methods=["GET"])
@token_required
def list_songbooks():
    user_songbooks = Songbook.query.filter_by(user_id=g.current_user.id).all()
    return jsonify(
        {
            "songbooks": [
                {"id": sb.id, "name": sb.name, "song_count": len(sb.songs)}
                for sb in user_songbooks
            ]
        }
    )


@songbooks.route("/songbooks", methods=["POST"])
@token_required
def create_songbook():
    data = request.get_json()
    name = data.get("name")
    if not name:
        return jsonify({"error": "'name' is required"}), 400

    sb = Songbook(name=name, user_id=g.current_user.id)
    db.session.add(sb)
    db.session.commit()
    return jsonify({"message": "Created", "songbook_id": sb.id}), 201


@songbooks.route("/songbooks/<int:sb_id>", methods=["GET", "PUT", "DELETE"])
@token_required
def songbook_detail(sb_id):
    sb = Songbook.query.filter_by(id=sb_id, user_id=g.current_user.id).first()
    if not sb:
        return jsonify({"message": "Not found"}), 404

    if request.method == "GET":
        return jsonify(
            {
                "id": sb.id,
                "name": sb.name,
                "songs": [
                    {
                        "id": s.id,
                        "title": s.title,
                        "key": s.key,
                    }
                    for s in sb.songs
                ],
            }
        )
    elif request.method == "PUT":
        data = request.get_json()
        sb.name = data.get("name", sb.name)
        db.session.commit()
        return jsonify({"message": "Updated"})
    elif request.method == "DELETE":
        db.session.delete(sb)
        db.session.commit()
        return jsonify({"message": "Deleted"})


@songbooks.route("/songbooks/<int:sb_id>/songs", methods=["POST"])
@token_required
def add_song_to_songbook(sb_id):
    sb = Songbook.query.filter_by(id=sb_id, user_id=g.current_user.id).first()
    if not sb:
        return jsonify({"message": "Songbook not found"}), 404

    data = request.get_json()
    song_id = data.get("song_id")
    song = Song.query.filter_by(id=song_id, user_id=g.current_user.id).first()
    if not song:
        return jsonify({"message": "Song not found"}), 404

    if song not in sb.songs:
        sb.songs.append(song)
        db.session.commit()

    return jsonify({"message": "Added to songbook"})


@songbooks.route("/songbooks/<int:sb_id>/songs/<int:song_id>", methods=["DELETE"])
@token_required
def remove_song_from_songbook(sb_id, song_id):
    sb = Songbook.query.filter_by(id=sb_id, user_id=g.current_user.id).first()
    if not sb:
        return jsonify({"message": "Songbook not found"}), 404

    song = Song.query.filter_by(id=song_id, user_id=g.current_user.id).first()
    if song and song in sb.songs:
        sb.songs.remove(song)
        db.session.commit()

    return jsonify({"message": "Removed from songbook"})
