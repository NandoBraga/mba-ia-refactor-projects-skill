import hmac

from flask import jsonify, request

import controllers
import models
from config import ADMIN_API_KEY
from security import require_admin, require_auth, require_owner_or_admin


def register_routes(app):
    routes = (
        ("/produtos", "listar_produtos", controllers.listar_produtos, ["GET"], "public", None),
        ("/produtos/busca", "buscar_produtos", controllers.buscar_produtos, ["GET"], "public", None),
        ("/produtos/<int:id>", "buscar_produto", controllers.buscar_produto, ["GET"], "public", None),
        ("/produtos", "criar_produto", controllers.criar_produto, ["POST"], "admin", None),
        ("/produtos/<int:id>", "atualizar_produto", controllers.atualizar_produto, ["PUT"], "admin", None),
        ("/produtos/<int:id>", "deletar_produto", controllers.deletar_produto, ["DELETE"], "admin", None),
        ("/usuarios", "listar_usuarios", controllers.listar_usuarios, ["GET"], "admin", None),
        ("/usuarios/<int:id>", "buscar_usuario", controllers.buscar_usuario, ["GET"], "owner", "id"),
        ("/usuarios", "criar_usuario", controllers.criar_usuario, ["POST"], "public", None),
        ("/login", "login", controllers.login, ["POST"], "public", None),
        ("/pedidos", "criar_pedido", controllers.criar_pedido, ["POST"], "auth", None),
        ("/pedidos", "listar_todos_pedidos", controllers.listar_todos_pedidos, ["GET"], "admin", None),
        ("/pedidos/usuario/<int:usuario_id>", "listar_pedidos_usuario", controllers.listar_pedidos_usuario, ["GET"], "owner", "usuario_id"),
        ("/pedidos/<int:pedido_id>/status", "atualizar_status_pedido", controllers.atualizar_status_pedido, ["PUT"], "admin", None),
        ("/relatorios/vendas", "relatorio_vendas", controllers.relatorio_vendas, ["GET"], "admin", None),
        ("/health", "health_check", controllers.health_check, ["GET"], "public", None),
    )
    for rule, endpoint, view, methods, access, owner_argument in routes:
        if access == "admin":
            view = require_admin(view)
        elif access == "auth":
            view = require_auth(view)
        elif access == "owner":
            view = require_owner_or_admin(owner_argument)(view)
        app.add_url_rule(rule, endpoint, view, methods=methods)

    @app.post("/admin/reset-db")
    def reset_database():
        supplied_key = request.headers.get("X-Admin-Key", "")
        if not ADMIN_API_KEY or not hmac.compare_digest(supplied_key, ADMIN_API_KEY):
            return jsonify({"erro": "Não autorizado"}), 401
        models.reset_database()
        return jsonify({"mensagem": "Banco de dados resetado", "sucesso": True}), 200
