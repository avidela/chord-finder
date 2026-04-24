import os
from flask import Flask
from flask_cors import CORS
from flask_migrate import Migrate

from api.routes import api as api_blueprint
from auth.routes import auth_blueprint
from containers import Container
from domain_models import db
from scripts import seed_db


def create_app() -> Flask:
    """
    Application factory for creating the Flask app.
    """
    # 1. Initialize the container
    container = Container()

    # 2. Provide configuration
    container.config.from_dict({"playability": {"max_fret_span": 4}})

    # 3. Wire the container to the modules that need injection
    container.wire(modules=["api.routes"])

    # 4. Create and configure the Flask app
    app = Flask(__name__)
    CORS(app)

    # 5. Store container on the app so CLI commands can access it
    app.container = container

    # Configure database
    db_user = os.environ.get("POSTGRES_USER", "user")
    db_password = os.environ.get("POSTGRES_PASSWORD", "password")
    db_host = os.environ.get("POSTGRES_HOST", "localhost")
    db_name = os.environ.get("POSTGRES_DB", "chord_finder")
    app.config["SQLALCHEMY_DATABASE_URI"] = f"postgresql://{db_user}:{db_password}@{db_host}/{db_name}"

    # Initialize extensions
    db.init_app(app)
    Migrate(app, db)

    # Register CLI commands
    seed_db.init_app(app)

    # 6. Register blueprints
    app.register_blueprint(api_blueprint)
    app.register_blueprint(auth_blueprint)

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
