"""CLI command to seed the chord-voicings database.

Iterates over all 12 chromatic roots and 8 chord qualities, resolves
each chord to its constituent notes, and persists every playable
fingering found by the fretting service.

Usage:
    flask seed-db
"""

import click
from flask.cli import with_appcontext
from flask import current_app

from domain_models import db, ChordVoicing, User, Song
from auth.services import hash_password


@click.command("seed-db")
@with_appcontext
def seed_db_command() -> None:
    """Seed (or re-seed) the database with all playable chord voicings."""
    from containers import Container

    # Grab the already-configured container from the Flask app
    container: Container = current_app.container  # type: ignore[attr-defined]
    seeder = container.voicing_seeder()

    # ── Clear existing data (idempotent) ──────────────────────
    db.session.query(Song).delete()
    db.session.query(User).delete()
    db.session.query(ChordVoicing).delete()
    db.session.flush()

    # ── Create default user ───────────────────────────────────
    import os

    default_user = os.environ.get("DEFAULT_USER")
    default_pass = os.environ.get("DEFAULT_PASS")
    if default_user and default_pass:
        db.session.add(User(
            username=default_user,
            password_hash=hash_password(default_pass),
        ))
        click.echo(f"Created default user: {default_user}")

    # ── Seed voicings ─────────────────────────────────────────
    click.echo(
        f"Generating voicings for {seeder.chord_count} "
        f"(root, quality) combinations …"
    )

    count = 0
    for voicing in seeder.generate_all():
        db.session.add(voicing)
        count += 1

        # Commit in batches to avoid holding too many objects
        if count % 500 == 0:
            db.session.flush()
            click.echo(f"  {count} voicings generated …")

    db.session.commit()
    click.echo(
        f"Seeded {count} voicings across {seeder.chord_count} chord types."
    )


def init_app(app):
    """Register the seed-db command with the Flask CLI."""
    app.cli.add_command(seed_db_command)
