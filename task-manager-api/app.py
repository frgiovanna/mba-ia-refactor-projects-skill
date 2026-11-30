from flask import Flask, jsonify
from flask_cors import CORS
from database import db
from routes.task_routes import task_bp
from routes.user_routes import user_bp
from routes.report_routes import report_bp
import os
import secrets
from datetime import datetime
from config.settings import Settings
from middlewares.error_handler import register_error_handlers

def create_app(config_override=None):
    app = Flask(__name__)
    app.config.from_object(Settings)
    app.config['SECRET_KEY'] = app.config.get('SECRET_KEY') or secrets.token_urlsafe(48)
    if config_override:
        app.config.update(config_override)
    CORS(app)
    db.init_app(app)
    app.register_blueprint(task_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(report_bp)
    register_error_handlers(app)

    @app.get('/health')
    def health():
        return {'status': 'ok', 'timestamp': datetime.now().isoformat()}

    @app.get('/')
    def index():
        return {'message': 'Task Manager API', 'version': '1.0'}

    with app.app_context():
        db.create_all()
    return app


app = create_app()

if __name__ == '__main__':
    app.run(debug=app.config['DEBUG'], host=app.config['HOST'], port=app.config['PORT'])
