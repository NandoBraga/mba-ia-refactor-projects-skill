from flask import g, request, jsonify
import math
import models
from security import issue_token
from services.order_service import create_order, update_order_status
from services.notification_service import notify_order_created, notify_order_status
from config import APP_ENV


def listar_produtos():
    produtos = models.get_todos_produtos()
    print("Listando " + str(len(produtos)) + " produtos")
    return jsonify({"dados": produtos, "sucesso": True}), 200

def buscar_produto(id):
    produto = models.get_produto_por_id(id)
    if produto:
        return jsonify({"dados": produto, "sucesso": True}), 200
    else:
        return jsonify({"erro": "Produto não encontrado", "sucesso": False}), 404

def criar_produto():
    dados = request.get_json(silent=True)

    if not isinstance(dados, dict) or not dados:
        return jsonify({"erro": "Dados inválidos"}), 400
    if "nome" not in dados:
        return jsonify({"erro": "Nome é obrigatório"}), 400
    if "preco" not in dados:
        return jsonify({"erro": "Preço é obrigatório"}), 400
    if "estoque" not in dados:
        return jsonify({"erro": "Estoque é obrigatório"}), 400

    nome = dados["nome"]
    descricao = dados.get("descricao", "")
    preco = dados["preco"]
    estoque = dados["estoque"]
    categoria = dados.get("categoria", "geral")

    if isinstance(preco, bool) or not isinstance(preco, (int, float)) or not math.isfinite(preco):
        return jsonify({"erro": "Preço inválido"}), 400
    if type(estoque) is not int:
        return jsonify({"erro": "Estoque inválido"}), 400
    if not isinstance(nome, str):
        return jsonify({"erro": "Nome inválido"}), 400
    if preco < 0:
        return jsonify({"erro": "Preço não pode ser negativo"}), 400
    if estoque < 0:
        return jsonify({"erro": "Estoque não pode ser negativo"}), 400
    if len(nome) < 2:
        return jsonify({"erro": "Nome muito curto"}), 400
    if len(nome) > 200:
        return jsonify({"erro": "Nome muito longo"}), 400

    categorias_validas = ["informatica", "moveis", "vestuario", "geral", "eletronicos", "livros"]
    if categoria not in categorias_validas:
        return jsonify({"erro": "Categoria inválida. Válidas: " + str(categorias_validas)}), 400

    id = models.criar_produto(nome, descricao, preco, estoque, categoria)
    print("Produto criado com ID: " + str(id))
    return jsonify({"dados": {"id": id}, "sucesso": True, "mensagem": "Produto criado"}), 201


def atualizar_produto(id):
    dados = request.get_json(silent=True)

    produto_existente = models.get_produto_por_id(id)
    if not produto_existente:
        return jsonify({"erro": "Produto não encontrado"}), 404

    if not isinstance(dados, dict) or not dados:
        return jsonify({"erro": "Dados inválidos"}), 400
    if "nome" not in dados:
        return jsonify({"erro": "Nome é obrigatório"}), 400
    if "preco" not in dados:
        return jsonify({"erro": "Preço é obrigatório"}), 400
    if "estoque" not in dados:
        return jsonify({"erro": "Estoque é obrigatório"}), 400

    nome = dados["nome"]
    descricao = dados.get("descricao", "")
    preco = dados["preco"]
    estoque = dados["estoque"]
    categoria = dados.get("categoria", "geral")

    if isinstance(preco, bool) or not isinstance(preco, (int, float)) or not math.isfinite(preco):
        return jsonify({"erro": "Preço inválido"}), 400
    if type(estoque) is not int:
        return jsonify({"erro": "Estoque inválido"}), 400
    if not isinstance(nome, str):
        return jsonify({"erro": "Nome inválido"}), 400
    if preco < 0:
        return jsonify({"erro": "Preço não pode ser negativo"}), 400
    if estoque < 0:
        return jsonify({"erro": "Estoque não pode ser negativo"}), 400

    models.atualizar_produto(id, nome, descricao, preco, estoque, categoria)
    return jsonify({"sucesso": True, "mensagem": "Produto atualizado"}), 200


def deletar_produto(id):

    produto = models.get_produto_por_id(id)
    if not produto:
        return jsonify({"erro": "Produto não encontrado"}), 404

    models.deletar_produto(id)
    print("Produto " + str(id) + " deletado")
    return jsonify({"sucesso": True, "mensagem": "Produto deletado"}), 200

def buscar_produtos():
    termo = request.args.get("q", "")
    categoria = request.args.get("categoria", None)
    preco_min = request.args.get("preco_min", None)
    preco_max = request.args.get("preco_max", None)

    try:
        preco_min = float(preco_min) if preco_min not in (None, "") else None
        preco_max = float(preco_max) if preco_max not in (None, "") else None
    except ValueError:
        return jsonify({"erro": "Faixa de preço inválida"}), 400
    if any(value is not None and not math.isfinite(value) for value in (preco_min, preco_max)):
        return jsonify({"erro": "Faixa de preço inválida"}), 400
    if preco_min is not None and preco_max is not None and preco_min > preco_max:
        return jsonify({"erro": "Preço mínimo maior que preço máximo"}), 400

    resultados = models.buscar_produtos(termo, categoria, preco_min, preco_max)
    return jsonify({"dados": resultados, "total": len(resultados), "sucesso": True}), 200

def listar_usuarios():
    usuarios = models.get_todos_usuarios()

    return jsonify({"dados": usuarios, "sucesso": True}), 200

def buscar_usuario(id):
    usuario = models.get_usuario_por_id(id)
    if usuario:
        return jsonify({"dados": usuario, "sucesso": True}), 200
    else:
        return jsonify({"erro": "Usuário não encontrado"}), 404

def criar_usuario():
    dados = request.get_json(silent=True)

    if not isinstance(dados, dict) or not dados:
        return jsonify({"erro": "Dados inválidos"}), 400

    nome = dados.get("nome", "")
    email = dados.get("email", "")
    senha = dados.get("senha", "")

    if not nome or not email or not senha:
        return jsonify({"erro": "Nome, email e senha são obrigatórios"}), 400

    if not isinstance(senha, str) or len(senha) < 12:
        return jsonify({"erro": "Senha deve ter pelo menos 12 caracteres"}), 400
    if models.email_existe(email):
        return jsonify({"erro": "Email já cadastrado"}), 409

    id = models.criar_usuario(nome, email, senha)
    return jsonify({"dados": {"id": id}, "sucesso": True}), 201


def login():
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return jsonify({"erro": "Dados inválidos"}), 400
    email = dados.get("email", "")
    senha = dados.get("senha", "")

    if not email or not senha:
        return jsonify({"erro": "Email e senha são obrigatórios"}), 400

    usuario = models.login_usuario(email, senha)
    if usuario:

        return jsonify({"dados": usuario, "sucesso": True, "mensagem": "Login OK", "token": issue_token(usuario)}), 200
    else:
        return jsonify({"erro": "Email ou senha inválidos", "sucesso": False}), 401


def criar_pedido():
    dados = request.get_json(silent=True)

    if not isinstance(dados, dict) or not dados:
        return jsonify({"erro": "Dados inválidos"}), 400

    usuario_id = g.current_user["id"]
    if g.current_user["tipo"] == "admin":
        usuario_id = dados.get("usuario_id", usuario_id)
    itens = dados.get("itens", [])

    resultado = create_order(usuario_id, itens)

    if "erro" in resultado:
        return jsonify({"erro": resultado["erro"], "sucesso": False}), 400

    notify_order_created(resultado["pedido_id"], usuario_id)

    return jsonify({
        "dados": resultado,
        "sucesso": True,
        "mensagem": "Pedido criado com sucesso"
    }), 201


def listar_pedidos_usuario(usuario_id):
    pedidos = models.get_pedidos_usuario(usuario_id)
    return jsonify({"dados": pedidos, "sucesso": True}), 200

def listar_todos_pedidos():

    pedidos = models.get_todos_pedidos()
    return jsonify({"dados": pedidos, "sucesso": True}), 200

def atualizar_status_pedido(pedido_id):
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return jsonify({"erro": "Dados inválidos"}), 400
    novo_status = dados.get("status", "")

    resultado = update_order_status(pedido_id, novo_status)
    if "erro" in resultado:
        status = 404 if resultado.get("not_found") else 400
        return jsonify({"erro": resultado["erro"]}), status

    notify_order_status(pedido_id, novo_status)

    return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200


def relatorio_vendas():
    relatorio = models.relatorio_vendas()
    return jsonify({"dados": relatorio, "sucesso": True}), 200

def health_check():
    health = models.get_health_status()
    return jsonify({
        "status": "ok",
        **health,
        "versao": "1.0.0",
        "ambiente": APP_ENV
    }), 200
