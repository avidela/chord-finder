import os

from flask import Flask
from flask_cors import CORS
from flask_migrate import Migrate

from api.auth import auth as auth_blueprint
from api.chords import chords as chords_blueprint
from api.keys import keys as keys_blueprint
from api.songbooks import songbooks as songbooks_blueprint
from api.songs import songs as songs_blueprint
from api.voice_leading import voice_leading as voice_leading_blueprint
from cli.seed_db import seed_db_command
from infrastructure.dependency.container import Container
from infrastructure.persistence.base import db


def create_app() -> Flask:
    container = Container()
    container.config.from_dict({"playability": {"max_fret_span": 4}})
    container.wire(modules=["api.chords", "api.keys", "api.voice_leading"])

    app = Flask(__name__)
    CORS(app)
    app.container = container

    db_user = os.environ.get("POSTGRES_USER", "user")
    db_password = os.environ.get("POSTGRES_PASSWORD", "password")
    db_host = os.environ.get("POSTGRES_HOST", "localhost")
    db_name = os.environ.get("POSTGRES_DB", "chord_finder")
    app.config["SQLALCHEMY_DATABASE_URI"] = (
        f"postgresql://{db_user}:{db_password}@{db_host}/{db_name}"
    )

    db.init_app(app)
    Migrate(app, db)

    app.cli.add_command(seed_db_command)

    app.register_blueprint(chords_blueprint)
    app.register_blueprint(keys_blueprint)
    app.register_blueprint(voice_leading_blueprint)
    app.register_blueprint(songs_blueprint)
    app.register_blueprint(songbooks_blueprint)
    app.register_blueprint(auth_blueprint)

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
