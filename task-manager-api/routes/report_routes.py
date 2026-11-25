from flask import Blueprint, jsonify, request

from services.report_service import ReportService
from services.service_error import ServiceError

report_bp = Blueprint('reports', __name__)
report_service = ReportService()


def _respond(operation, *args, status=200):
    try:
        return jsonify(operation(*args)), status
    except ServiceError as error:
        return jsonify({'error': str(error)}), error.status


@report_bp.route('/reports/summary', methods=['GET'])
def summary_report():
    return _respond(report_service.summary)


@report_bp.route('/reports/user/<int:user_id>', methods=['GET'])
def user_report(user_id):
    return _respond(report_service.user_report, user_id)


@report_bp.route('/categories', methods=['GET'])
def get_categories():
    return _respond(report_service.list_categories)


@report_bp.route('/categories', methods=['POST'])
def create_category():
    return _respond(
        report_service.create_category,
        request.get_json(),
        status=201,
    )


@report_bp.route('/categories/<int:cat_id>', methods=['PUT'])
def update_category(cat_id):
    return _respond(
        report_service.update_category,
        cat_id,
        request.get_json(),
    )


@report_bp.route('/categories/<int:cat_id>', methods=['DELETE'])
def delete_category(cat_id):
    return _respond(report_service.delete_category, cat_id)
