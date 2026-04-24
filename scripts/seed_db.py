import click
from flask.cli import with_appcontext
from domain_models import db, ChordVoicing, User, Song

# The data is copied directly from the index.html prototype
MOCK_DB = {
    "A": {
        "major": [
            { "id": 1, "name": "Open Position", "tab": ["x", 0, 2, 2, 2, 0], "fingers": ["x", 0, 1, 2, 3, 0] },
            { "id": 2, "name": "A-Shape Triad (Root on G)", "tab": ["x", "x", "x", 2, 2, 0], "fingers": ["x", "x", "x", 2, 3, 0] },
            { "id": 3, "name": "F-Shape Triad (Root on e)", "tab": ["x", "x", "x", 6, 5, 5], "fingers": ["x", "x", "x", 2, 1, 1] },
            { "id": 4, "name": "D-Shape Triad (Root on B)", "tab": ["x", "x", "x", 9, 10, 9], "fingers": ["x", "x", "x", 1, 2, 1] },
            { "id": 5, "name": "High A-Shape Triad", "tab": ["x", "x", "x", 14, 14, 12], "fingers": ["x", "x", "x", 3, 4, 1] }
        ],
        "minor": [
            { "id": 6, "name": "Open Position", "tab": ["x", 0, 2, 2, 1, 0], "fingers": ["x", 0, 2, 3, 1, 0] },
            { "id": 7, "name": "Am-Shape Triad (Root on G)", "tab": ["x", "x", "x", 2, 1, 0], "fingers": ["x", "x", "x", 2, 1, 0] },
            { "id": 8, "name": "Fm-Shape Triad (Root on e)", "tab": ["x", "x", "x", 5, 5, 5], "fingers": ["x", "x", "x", 1, 1, 1] },
            { "id": 9, "name": "Dm-Shape Triad (Root on B)", "tab": ["x", "x", "x", 9, 10, 8], "fingers": ["x", "x", "x", 2, 3, 1] },
            { "id": 10, "name": "High Am-Shape Triad", "tab": ["x", "x", "x", 14, 13, 12], "fingers": ["x", "x", "x", 3, 2, 1] }
        ],
        "7": [
            { "id": 15, "name": "Open Position", "tab": ["x", 0, 2, 0, 2, 0], "fingers": ["x", 0, 2, 0, 3, 0] },
            { "id": 16, "name": "E-Shape Barre (5th Fret)", "tab": [5, 7, 5, 6, 5, 5], "fingers": [1, 3, 1, 2, 1, 1] }
        ],
        "maj7": [
            { "id": 18, "name": "Open Position", "tab": ["x", 0, 2, 1, 2, 0], "fingers": ["x", 0, 2, 1, 3, 0] }
        ]
    },
    "C": {
        "major": [
            { "id": 11, "name": "Open Position", "tab": ["x", 3, 2, 0, 1, 0], "fingers": ["x", 3, 2, 0, 1, 0] },
            { "id": 12, "name": "A-Shape Triad (Root on G)", "tab": ["x", "x", "x", 5, 5, 3], "fingers": ["x", "x", "x", 3, 4, 1] },
            { "id": 13, "name": "F-Shape Triad (Root on e)", "tab": ["x", "x", "x", 9, 8, 8], "fingers": ["x", "x", "x", 2, 1, 1] },
            { "id": 14, "name": "D-Shape Triad (Root on B)", "tab": ["x", "x", "x", 12, 13, 12], "fingers": ["x", "x", "x", 1, 2, 1] },
            { "id": 15, "name": "E-Shape Barre (8th Fret)", "tab": [8, 10, 10, 9, 8, 8], "fingers": [1, 3, 4, 2, 1, 1] }
        ],
        "minor": [
            { "id": 16, "name": "Cm Barre (3rd Fret)", "tab": ["x", 3, 5, 5, 4, 3], "fingers": ["x", 1, 3, 4, 2, 1] },
            { "id": 17, "name": "Am-Shape Triad (Root on G)", "tab": ["x", "x", "x", 5, 4, 3], "fingers": ["x", "x", "x", 3, 2, 1] }
        ]
    },
    "D": {
        "major": [
            { "id": 21, "name": "Open Position", "tab": ["x", "x", 0, 2, 3, 2], "fingers": ["x", "x", 0, 1, 3, 2] },
            { "id": 22, "name": "A-Shape Triad (Root on G)", "tab": ["x", "x", "x", 7, 7, 5], "fingers": ["x", "x", "x", 3, 4, 1] },
            { "id": 23, "name": "F-Shape Triad (Root on e)", "tab": ["x", "x", "x", 11, 10, 10], "fingers": ["x", "x", "x", 2, 1, 1] },
            { "id": 25, "name": "A-Shape Barre (5th Fret)", "tab": ["x", 5, 7, 7, 7, 5], "fingers": ["x", 1, 2, 3, 4, 1] }
        ],
        "minor": [
            { "id": 26, "name": "Open Position", "tab": ["x", "x", 0, 2, 3, 1], "fingers": ["x", "x", 0, 2, 3, 1] },
            { "id": 27, "name": "Am-Shape Triad (Root on G)", "tab": ["x", "x", "x", 7, 6, 5], "fingers": ["x", "x", "x", 3, 2, 1] },
            { "id": 30, "name": "Am-Shape Barre (5th Fret)", "tab": ["x", 5, 7, 7, 6, 5], "fingers": ["x", 1, 3, 4, 2, 1] }
        ],
        "min7": [
            { "id": 90, "name": "Open Position", "tab": ["x", "x", 0, 2, 1, 1], "fingers": ["x", "x", 0, 2, 1, 1] },
            { "id": 91, "name": "Am7-Shape Barre (5th Fret)", "tab": ["x", 5, 7, 5, 6, 5], "fingers": ["x", 1, 3, 1, 2, 1] },
            { "id": 92, "name": "Em7-Shape Barre (10th)", "tab": [10, 12, 10, 10, 10, 10], "fingers": [1, 3, 1, 1, 1, 1] }
        ]
    },
    "E": {
        "major": [
            { "id": 31, "name": "Open Position", "tab": [0, 2, 2, 1, 0, 0], "fingers": [0, 2, 3, 1, 0, 0] },
            { "id": 32, "name": "D-Shape Triad (Root on B)", "tab": ["x", "x", "x", 4, 5, 4], "fingers": ["x", "x", "x", 1, 2, 1] },
            { "id": 33, "name": "A-Shape Triad (Root on G)", "tab": ["x", "x", "x", 9, 9, 7], "fingers": ["x", "x", "x", 3, 4, 1] }
        ],
        "minor": [
            { "id": 36, "name": "Open Position", "tab": [0, 2, 2, 0, 0, 0], "fingers": [0, 2, 3, 0, 0, 0] },
            { "id": 37, "name": "Dm-Shape Triad (Root on B)", "tab": ["x", "x", "x", 4, 5, 3], "fingers": ["x", "x", "x", 2, 3, 1] }
        ]
    },
    "F": {
        "major": [
            { "id": 41, "name": "F-Shape Triad (Root on e)", "tab": ["x", "x", "x", 2, 1, 1], "fingers": ["x", "x", "x", 2, 1, 1] },
            { "id": 42, "name": "D-Shape Triad (Root on B)", "tab": ["x", "x", "x", 5, 6, 5], "fingers": ["x", "x", "x", 1, 2, 1] },
            { "id": 43, "name": "A-Shape Triad (Root on G)", "tab": ["x", "x", "x", 10, 10, 8], "fingers": ["x", "x", "x", 3, 4, 1] },
            { "id": 45, "name": "E-Shape Barre (1st Fret)", "tab": [1, 3, 3, 2, 1, 1], "fingers": [1, 3, 4, 2, 1, 1] },
            { "id": 46, "name": "A-Shape Barre (8th Fret)", "tab": ["x", 8, 10, 10, 10, 8], "fingers": ["x", 1, 3, 4, 2, 1] }
        ],
        "minor": [
            { "id": 46, "name": "Fm-Shape Triad (Root on e)", "tab": ["x", "x", "x", 1, 1, 1], "fingers": ["x", "x", "x", 1, 1, 1] },
            { "id": 50, "name": "Em-Shape Barre (1st Fret)", "tab": [1, 3, 3, 1, 1, 1], "fingers": [1, 3, 4, 1, 1, 1] }
        ]
    },
    "G": {
        "major": [
            { "id": 51, "name": "Open Position", "tab": [3, 2, 0, 0, 0, 3], "fingers": [2, 1, 0, 0, 0, 3] },
            { "id": 52, "name": "F-Shape Triad (Root on e)", "tab": ["x", "x", "x", 4, 3, 3], "fingers": ["x", "x", "x", 2, 1, 1] },
            { "id": 53, "name": "D-Shape Triad (Root on B)", "tab": ["x", "x", "x", 7, 8, 7], "fingers": ["x", "x", "x", 1, 2, 1] },
            { "id": 54, "name": "A-Shape Triad (Root on G)", "tab": ["x", "x", "x", 12, 12, 10], "fingers": ["x", "x", "x", 3, 4, 1] },
            { "id": 55, "name": "E-Shape Barre (3rd Fret)", "tab": [3, 5, 5, 4, 3, 3], "fingers": [1, 3, 4, 2, 1, 1] }
        ],
        "minor": [
            { "id": 56, "name": "Fm-Shape Triad (Root on e)", "tab": ["x", "x", "x", 3, 3, 3], "fingers": ["x", "x", "x", 1, 1, 1] },
            { "id": 60, "name": "Em-Shape Barre (3rd Fret)", "tab": [3, 5, 5, 3, 3, 3], "fingers": [1, 3, 4, 1, 1, 1] }
        ]
    }
}


@click.command("seed-db")
@with_appcontext
def seed_db_command():
    """Seeds the database with initial chord voicing data."""
    # Make the seeder idempotent by clearing the table first
    db.session.query(Song).delete() # Delete songs first to avoid foreign key constraints
    db.session.query(User).delete()
    db.session.query(ChordVoicing).delete()

    # ── Default user (from env vars) ───────────────────
    import os
    from auth.services import hash_password
    default_user = os.environ.get("DEFAULT_USER")
    default_pass = os.environ.get("DEFAULT_PASS")
    if default_user and default_pass:
        db.session.add(User(username=default_user, password_hash=hash_password(default_pass)))
        click.echo(f"Created default user: {default_user}")
    
    click.echo("Seeding database...")

    for root, qualities in MOCK_DB.items():
        for quality, voicings in qualities.items():
            for voicing_data in voicings:
                new_voicing = ChordVoicing(
                    # id is now omitted to be auto-generated
                    root=root,
                    quality=quality,
                    name=voicing_data["name"],
                    frets=voicing_data["tab"],
                    fingers=voicing_data["fingers"]
                )
                db.session.add(new_voicing)
    
    db.session.commit()
    click.echo("Database seeded successfully!")

def init_app(app):
    """Registers the seed command with the Flask app."""
    app.cli.add_command(seed_db_command)

