from flask import Blueprint, current_app, jsonify, request

from services.service_error import ServiceError
from services.user_service import UserService

user_bp = Blueprint('users', __name__)
user_service = UserService()


def _respond(operation, *args, status=200):
    try:
        return jsonify(operation(*args)), status
    except ServiceError as error:
        return jsonify({'error': str(error)}), error.status


@user_bp.route('/users', methods=['GET'])
def get_users():
    return _respond(user_service.list_users)


@user_bp.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    return _respond(user_service.get_user, user_id)


@user_bp.route('/users', methods=['POST'])
def create_user():
    return _respond(user_service.create_user, request.get_json(), status=201)


@user_bp.route('/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    return _respond(
        user_service.update_user,
        user_id,
        request.get_json(),
    )


@user_bp.route('/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    return _respond(user_service.delete_user, user_id)


@user_bp.route('/users/<int:user_id>/tasks', methods=['GET'])
def get_user_tasks(user_id):
    return _respond(user_service.list_user_tasks, user_id)


@user_bp.route('/login', methods=['POST'])
def login():
    return _respond(
        user_service.login,
        request.get_json(),
        current_app.config['SECRET_KEY'],
    )
