def notify_order_created(order_id, user_id):
    """Saída demonstrativa; não configura nem envia notificações reais."""
    print(f"SIMULAÇÃO EMAIL: Pedido {order_id} criado para usuario {user_id}")
    print("SIMULAÇÃO SMS: Seu pedido foi recebido!")
    print("SIMULAÇÃO PUSH: Novo pedido recebido pelo sistema")


def notify_order_status(order_id, status):
    """Saída demonstrativa para transições de pedido."""
    if status == "aprovado":
        print(f"SIMULAÇÃO NOTIFICAÇÃO: Pedido {order_id} foi aprovado! Preparar envio.")
    elif status == "cancelado":
        print(f"SIMULAÇÃO NOTIFICAÇÃO: Pedido {order_id} cancelado. Devolver estoque.")
