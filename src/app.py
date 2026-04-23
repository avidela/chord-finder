from flask import Flask

from api.routes import api_blueprint
from containers import Container


def create_app() -> Flask:
    """
    Application factory for creating the Flask app.
    """
    # 1. Initialize the container
    container = Container()

    # 2. Provide configuration
    container.config.from_dict({"playability": {"max_fret_span": 4}})

    # 3. Wire the container to the modules that need injection
    # We need to wire the container to the `api.routes` module
    container.wire(modules=["api.routes"])

    # 4. Create the Flask app
    app = Flask(__name__)

    # 5. Register the API blueprint
    app.register_blueprint(api_blueprint)

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
