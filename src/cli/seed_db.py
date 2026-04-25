"""CLI command to seed the chord-voicings database.

Usage:
    flask seed-db
"""

import os

import click
from flask import current_app
from flask.cli import with_appcontext

from domain.songs.models import Song, Songbook, User, songbook_songs
from domain.voicings.models import ChordVoicing
from infrastructure.authentication.jwt_service import hash_password
from infrastructure.persistence.base import db


@click.command("seed-db")
@with_appcontext
def seed_db_command() -> None:
    """Seed (or re-seed) the database with all playable chord voicings."""
    from infrastructure.dependency.container import Container

    container: Container = current_app.container
    seeder = container.voicing_seeder()

    db.session.query(songbook_songs).delete()
    db.session.query(Songbook).delete()
    db.session.query(Song).delete()
    db.session.query(User).delete()
    db.session.query(ChordVoicing).delete()
    db.session.flush()

    default_user = os.environ.get("DEFAULT_USER")
    default_pass = os.environ.get("DEFAULT_PASS")
    if default_user and default_pass:
        db.session.add(
            User(username=default_user, password_hash=hash_password(default_pass))
        )
        click.echo(f"Created default user: {default_user}")

    click.echo(
        f"Generating voicings for {seeder.chord_count} (root, quality) combinations …"
    )

    count = 0
    for voicing in seeder.generate_all():
        db.session.add(voicing)
        count += 1
        if count % 500 == 0:
            db.session.flush()
            click.echo(f"  {count} voicings generated …")

    db.session.commit()
    click.echo(f"Seeded {count} voicings across {seeder.chord_count} chord types.")
