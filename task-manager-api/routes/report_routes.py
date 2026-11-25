from flask import Blueprint, g, jsonify, request

from services.report_service import ReportService
from utils.auth import is_privileged, require_authentication

report_bp = Blueprint('reports', __name__)
report_service = ReportService()


@report_bp.before_request
def authenticate_report_routes():
    if request.method == 'OPTIONS':
        return None
    return require_authentication()


def _respond(operation, *args, status=200):
    return jsonify(operation(*args)), status


@report_bp.route('/reports/summary', methods=['GET'])
def summary_report():
    if not is_privileged():
        return jsonify({'error': 'Acesso negado'}), 403
    return _respond(report_service.summary)


@report_bp.route('/reports/user/<int:user_id>', methods=['GET'])
def user_report(user_id):
    if not is_privileged() and g.current_user.id != user_id:
        return jsonify({'error': 'Acesso negado'}), 403
    return _respond(report_service.user_report, user_id)


@report_bp.route('/categories', methods=['GET'])
def get_categories():
    return _respond(report_service.list_categories)


@report_bp.route('/categories', methods=['POST'])
def create_category():
    if not is_privileged():
        return jsonify({'error': 'Acesso negado'}), 403
    return _respond(
        report_service.create_category,
        request.get_json(),
        status=201,
    )


@report_bp.route('/categories/<int:cat_id>', methods=['PUT'])
def update_category(cat_id):
    if not is_privileged():
        return jsonify({'error': 'Acesso negado'}), 403
    return _respond(
        report_service.update_category,
        cat_id,
        request.get_json(),
    )


@report_bp.route('/categories/<int:cat_id>', methods=['DELETE'])
def delete_category(cat_id):
    if not is_privileged():
        return jsonify({'error': 'Acesso negado'}), 403
    return _respond(report_service.delete_category, cat_id)
