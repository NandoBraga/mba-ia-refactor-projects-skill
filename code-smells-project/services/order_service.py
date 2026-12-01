import models

VALID_ORDER_STATUSES = {"pendente", "aprovado", "enviado", "entregue", "cancelado"}


def create_order(user_id, items):
    if type(user_id) is not int or user_id <= 0:
        return {"erro": "Usuário inválido"}
    if not models.get_usuario_por_id(user_id):
        return {"erro": "Usuário não encontrado"}
    if not isinstance(items, list) or not items:
        return {"erro": "Pedido deve ter pelo menos 1 item"}

    total = 0
    prepared_items = []
    for item in items:
        if not isinstance(item, dict):
            return {"erro": "Item de pedido inválido"}
        product_id = item.get("produto_id")
        quantity = item.get("quantidade")
        if type(product_id) is not int or product_id <= 0:
            return {"erro": "Produto inválido"}
        if type(quantity) is not int or quantity <= 0:
            return {"erro": "Quantidade deve ser um inteiro positivo"}

        product = models.get_produto_pedido(product_id)
        if product is None:
            return {"erro": f"Produto {product_id} não encontrado"}
        if product["estoque"] < quantity:
            return {"erro": f"Estoque insuficiente para {product['nome']}"}

        total += product["preco"] * quantity
        prepared_items.append({
            "produto_id": product_id,
            "quantidade": quantity,
            "preco_unitario": product["preco"],
        })

    return models.persistir_pedido(user_id, prepared_items, total)


def update_order_status(order_id, status):
    if not isinstance(status, str) or status not in VALID_ORDER_STATUSES:
        return {"erro": "Status inválido"}
    if not models.atualizar_status_pedido(order_id, status):
        return {"erro": "Pedido não encontrado", "not_found": True}
    return {"sucesso": True}
