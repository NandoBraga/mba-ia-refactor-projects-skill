# Fase 3 — Refatoração e validação

- Configuração externalizada e rotas separadas da inicialização Flask.
- Endpoint de reset exige `X-Admin-Key`; busca de preços valida entrada e faixa.
- Limites de desconto nomeados em `SALES_DISCOUNT_TIERS`.
- SQL parametrizado e hashes de senha estão descritos no relatório de auditoria.
- Validação desta execução foi estática. Python não está disponível para boot e chamadas aos endpoints.
