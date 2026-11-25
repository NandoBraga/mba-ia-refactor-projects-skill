# Fase 3 — Refatoração e validação

- Configuração externalizada e rotas separadas da inicialização Flask.
- Endpoint de reset exige `X-Admin-Key`; busca de preços valida entrada e faixa.
- Limites de desconto nomeados em `SALES_DISCOUNT_TIERS`.
- SQL parametrizado e hashes de senha estão descritos no relatório de auditoria.
- Controllers não capturam exceções genéricas nem devolvem detalhes internos; erros inesperados chegam ao handler central em `app.py`.
- Python 3.13.17 e dependências instalados em `.venv`. Compilação passou; smoke checks com banco temporário: `/health` 200, `GET /produtos` 200 e busca com `preco_min` inválido 400.
- Todos os endpoints registrados foram exercitados em banco temporário; os status estão registrados no smoke check de 24/11/2026.
