from flask import current_app, g, jsonify, request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from database import db
from models.user import User


def require_authentication():
    scheme, _, token = request.headers.get('Authorization', '').partition(' ')
    if scheme.lower() != 'bearer' or not token:
        return jsonify({'error': 'Autenticação necessária'}), 401

    serializer = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
    try:
        payload = serializer.loads(token, max_age=3600)
    except SignatureExpired:
        return jsonify({'error': 'Token expirado'}), 401
    except BadSignature:
        return jsonify({'error': 'Token inválido'}), 401

    user = db.session.get(User, payload.get('user_id'))
    if not user or not user.active:
        return jsonify({'error': 'Credenciais inválidas'}), 401
    g.current_user = user
    return None


def is_privileged(user=None):
    user = user or getattr(g, 'current_user', None)
    return bool(user and user.role in {'admin', 'manager'})


def is_admin(user=None):
    user = user or getattr(g, 'current_user', None)
    return bool(user and user.role == 'admin')
