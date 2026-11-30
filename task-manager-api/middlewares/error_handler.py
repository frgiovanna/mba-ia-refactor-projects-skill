from flask import jsonify
from werkzeug.exceptions import HTTPException


def register_error_handlers(app):
    @app.errorhandler(Exception)
    def handle_error(error):
        if isinstance(error, HTTPException):
            return error
        app.logger.exception('Unhandled request error')
        return jsonify({'error': 'Erro interno'}), 500
