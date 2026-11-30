from flask import Blueprint, request, jsonify, current_app
from controllers.task_controller import TaskController

task_bp = Blueprint('tasks', __name__)


def respond(result):
    body, status = result
    return jsonify(body), status


@task_bp.route('/tasks', methods=['GET'])
def get_tasks():
    try:
        return jsonify(TaskController.list_tasks()), 200
    except Exception:
        current_app.logger.exception('Failed to list tasks')
        return jsonify({'error': 'Erro interno'}), 500


@task_bp.route('/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    try:
        return respond(TaskController.get_task(task_id))
    except Exception:
        current_app.logger.exception('Failed to retrieve task')
        return jsonify({'error': 'Erro interno'}), 500


@task_bp.route('/tasks', methods=['POST'])
def create_task():
    try:
        return respond(TaskController.create_task(request.get_json(silent=True)))
    except Exception:
        current_app.logger.exception('Failed to create task')
        return jsonify({'error': 'Erro ao criar task'}), 500


@task_bp.route('/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    try:
        return respond(TaskController.update_task(task_id, request.get_json(silent=True)))
    except Exception:
        current_app.logger.exception('Failed to update task')
        return jsonify({'error': 'Erro ao atualizar'}), 500


@task_bp.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    try:
        return respond(TaskController.delete_task(task_id))
    except Exception:
        current_app.logger.exception('Failed to delete task')
        return jsonify({'error': 'Erro ao deletar'}), 500


@task_bp.route('/tasks/search', methods=['GET'])
def search_tasks():
    try:
        return respond(TaskController.search_tasks(request.args))
    except Exception:
        current_app.logger.exception('Failed to search tasks')
        return jsonify({'error': 'Erro interno'}), 500


@task_bp.route('/tasks/stats', methods=['GET'])
def task_stats():
    try:
        return jsonify(TaskController.task_stats()), 200
    except Exception:
        current_app.logger.exception('Failed to calculate task statistics')
        return jsonify({'error': 'Erro interno'}), 500
