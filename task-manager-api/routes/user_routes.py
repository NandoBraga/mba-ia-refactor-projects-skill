from flask import Blueprint, current_app, g, jsonify, request

from services.user_service import UserService
from utils.auth import is_admin, is_privileged, require_authentication

user_bp = Blueprint('users', __name__)
user_service = UserService()


@user_bp.before_request
def authenticate_user_routes():
    if request.method == 'OPTIONS' or request.endpoint == 'users.login':
        return None
    if request.endpoint == 'users.create_user' and request.method == 'POST':
        return None
    return require_authentication()


def _respond(operation, *args, status=200):
    return jsonify(operation(*args)), status


@user_bp.route('/users', methods=['GET'])
def get_users():
    if not is_privileged():
        return jsonify({'error': 'Acesso negado'}), 403
    return _respond(user_service.list_users)


@user_bp.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    if not is_privileged() and g.current_user.id != user_id:
        return jsonify({'error': 'Acesso negado'}), 403
    return _respond(user_service.get_user, user_id)


@user_bp.route('/users', methods=['POST'])
def create_user():
    data = request.get_json()
    if isinstance(data, dict):
        data = {**data, 'role': 'user'}
    return _respond(user_service.create_user, data, status=201)


@user_bp.route('/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    data = request.get_json()
    if not is_privileged() and g.current_user.id != user_id:
        return jsonify({'error': 'Acesso negado'}), 403
    if not is_admin() and isinstance(data, dict) and {'role', 'active'} & data.keys():
        return jsonify({'error': 'Acesso negado'}), 403
    return _respond(
        user_service.update_user,
        user_id,
        data,
    )


@user_bp.route('/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    if not is_admin():
        return jsonify({'error': 'Acesso negado'}), 403
    return _respond(user_service.delete_user, user_id)


@user_bp.route('/users/<int:user_id>/tasks', methods=['GET'])
def get_user_tasks(user_id):
    if not is_privileged() and g.current_user.id != user_id:
        return jsonify({'error': 'Acesso negado'}), 403
    return _respond(user_service.list_user_tasks, user_id)


@user_bp.route('/login', methods=['POST'])
def login():
    return _respond(
        user_service.login,
        request.get_json(),
        current_app.config['SECRET_KEY'],
    )
