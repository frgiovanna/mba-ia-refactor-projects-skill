"""Composition root. Importable for WSGI and tests without starting server."""
from flask import Flask
from config.settings import Settings
from database import close_db, init_db
from middlewares.error_handler import register_error_handlers
from views import bp


def create_app(config_override=None):
    app = Flask(__name__)
    app.config.from_object(Settings)
    if config_override:
        app.config.update(config_override)
    app.register_blueprint(bp)
    app.teardown_appcontext(close_db)

    register_error_handlers(app)

    with app.app_context():
        init_db()
    return app


app = create_app()

if __name__ == "__main__":
    app.run(host=app.config["HOST"], port=app.config["PORT"], debug=app.config["DEBUG"])
