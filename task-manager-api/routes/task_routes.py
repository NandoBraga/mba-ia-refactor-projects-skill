from flask import Blueprint, g, request, jsonify

from services.task_service import TaskService
from utils.auth import require_authentication


task_bp = Blueprint('tasks', __name__)
task_service = TaskService()


@task_bp.before_request
def authenticate_task_routes():
    if request.method == 'OPTIONS':
        return None
    return require_authentication()


@task_bp.route('/tasks', methods=['GET'])
def get_tasks():
    return jsonify(task_service.list(g.current_user)), 200


@task_bp.route('/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    return jsonify(task_service.get(task_id, g.current_user)), 200


@task_bp.route('/tasks', methods=['POST'])
def create_task():
    return jsonify(task_service.create(request.get_json(silent=True), g.current_user)), 201


@task_bp.route('/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    return jsonify(task_service.update(task_id, request.get_json(silent=True), g.current_user)), 200


@task_bp.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    task_service.delete(task_id, g.current_user)
    return jsonify({'message': 'Task deletada com sucesso'}), 200


@task_bp.route('/tasks/search', methods=['GET'])
def search_tasks():
    return jsonify(task_service.search(
        request.args.get('q', ''),
        request.args.get('status', ''),
        request.args.get('priority', ''),
        request.args.get('user_id', ''),
        g.current_user,
    )), 200


@task_bp.route('/tasks/stats', methods=['GET'])
def task_stats():
    return jsonify(task_service.stats(g.current_user)), 200
