import base64
import hashlib
import hmac
import json
import time
from functools import wraps

from flask import current_app, g, jsonify, request


TOKEN_TTL_SECONDS = 3600


def issue_token(user):
    payload = json.dumps(
        {"user_id": user["id"], "expires_at": int(time.time()) + TOKEN_TTL_SECONDS},
        separators=(",", ":"),
    ).encode("utf-8")
    encoded_payload = base64.urlsafe_b64encode(payload).decode("ascii").rstrip("=")
    signature = hmac.new(
        current_app.config["SECRET_KEY"].encode("utf-8"),
        encoded_payload.encode("ascii"),
        hashlib.sha256,
    ).hexdigest()
    return f"{encoded_payload}.{signature}"


def _authenticated_user():
    scheme, _, token = request.headers.get("Authorization", "").partition(" ")
    if scheme.lower() != "bearer" or not token or "." not in token:
        return None

    try:
        encoded_payload, supplied_signature = token.rsplit(".", 1)
        expected_signature = hmac.new(
            current_app.config["SECRET_KEY"].encode("utf-8"),
            encoded_payload.encode("ascii"),
            hashlib.sha256,
        ).hexdigest()
        if not hmac.compare_digest(supplied_signature, expected_signature):
            return None
        padding = "=" * (-len(encoded_payload) % 4)
        payload = json.loads(base64.urlsafe_b64decode(encoded_payload + padding))
        user_id = payload["user_id"]
        if type(user_id) is not int or payload["expires_at"] <= int(time.time()):
            return None
    except (ValueError, TypeError, KeyError, json.JSONDecodeError):
        return None

    import models

    user = models.get_usuario_por_id(user_id)
    if user:
        g.current_user = user
    return user


def require_auth(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not _authenticated_user():
            return jsonify({"erro": "Autenticação necessária"}), 401
        return view(*args, **kwargs)

    return wrapped


def require_admin(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        user = _authenticated_user()
        if not user:
            return jsonify({"erro": "Autenticação necessária"}), 401
        if user["tipo"] != "admin":
            return jsonify({"erro": "Acesso negado"}), 403
        return view(*args, **kwargs)

    return wrapped


def require_owner_or_admin(user_id_argument):
    def decorate(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            user = _authenticated_user()
            if not user:
                return jsonify({"erro": "Autenticação necessária"}), 401
            if user["tipo"] != "admin" and user["id"] != kwargs.get(user_id_argument):
                return jsonify({"erro": "Acesso negado"}), 403
            return view(*args, **kwargs)

        return wrapped

    return decorate
