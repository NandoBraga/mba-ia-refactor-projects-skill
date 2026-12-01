from flask import Flask, jsonify
from flask_cors import CORS
from werkzeug.exceptions import HTTPException
from database import close_db, get_db
from config import CORS_ORIGINS, DEBUG, SECRET_KEY
from routes import register_routes

app = Flask(__name__)
if SECRET_KEY:
    app.config["SECRET_KEY"] = SECRET_KEY
app.config["DEBUG"] = DEBUG
if CORS_ORIGINS:
    CORS(app, origins=CORS_ORIGINS)

register_routes(app)


@app.teardown_appcontext
def close_database_connection(_error):
    close_db()


@app.errorhandler(Exception)
def handle_unexpected_error(error):
    if isinstance(error, HTTPException):
        return error
    app.logger.exception("Unhandled application error")
    return jsonify({"erro": "Erro interno"}), 500

@app.route("/")
def index():
    return jsonify({
        "mensagem": "Bem-vindo à API da Loja",
        "versao": "1.0.0",
        "endpoints": {
            "produtos": "/produtos",
            "usuarios": "/usuarios",
            "pedidos": "/pedidos",
            "login": "/login",
            "relatorios": "/relatorios/vendas",
            "health": "/health"
        }
    })

if __name__ == "__main__":
    with app.app_context():
        get_db()
    print("=" * 50)
    print("SERVIDOR INICIADO")
    print("Rodando em http://localhost:5000")
    print("=" * 50)

    app.run(host="0.0.0.0", port=5000, debug=DEBUG)
