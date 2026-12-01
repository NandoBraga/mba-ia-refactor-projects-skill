# Fase 3 — Refatoração e validação

## Reexecução 01/12/2026

### Reexecução após protocolo reforçado

- Fase 2 revisou novamente todos os handlers e caminhos; `/admin/reset-db` continua delegado para `models.reset_database()`.
- A consulta do health foi extraída para `models.get_health_status`; estados de pedido e notificações demonstrativas foram movidos para `order_service` e `notification_service`.
- `compileall` passou para app/controllers/models/routes/services; smoke checks passaram para `/health`, reset não autorizado/autorizado, status inválido e ausência do registro temporário após reset.
- Resíduos da nova auditoria: validações de produto ainda concentradas no controller; e-mail sem restrição `UNIQUE` (schema não alterado); listagens sem paginação; health público divulga contagens; notificações são apenas mensagens simuladas.
- Relatório local atualizado: 3 findings MEDIUM e 2 LOW em aberto, sem CRITICAL/HIGH.

- Stack validada no venv: Python 3.13.17, Flask 3.1.1, Flask-CORS 5.0.1 e SQLite 3.50.4.
- Criado `security.py` com token Bearer assinado e prazo de uma hora; `routes.py` exige autenticação, papel admin ou propriedade conforme a operação. `/login` retorna o token.
- `INITIAL_ADMIN_PASSWORD` passou a vir do ambiente; senhas de usuários demo são aleatórias. Em produção, `APP_SECRET_KEY` é obrigatória.
- Banco abre conexão por contexto Flask e fecha no teardown; `check_same_thread=False` e a conexão global foram removidos.
- Criado `services/order_service.py` para validar usuário, itens, IDs, quantidades positivas e estoque antes da persistência.
- Consultas de itens de pedidos usam JOIN único; e-mail duplicado retorna 409; cadastro exige senha com 12 caracteres; JSON/tipos inválidos retornam 400; pedido inexistente retorna 404.
- Health informa `APP_ENV` em vez de afirmar sempre produção. Payload e rotas foram verificados.
- `compileall` passou. Test client com arquivo SQLite temporário exercitou todos os endpoints, autenticação/autorização, checkout inválido/válido, status 401/403/404, cadastro duplicado, e reset com chave. `loja.db` não foi usado nem modificado.
- `git diff --check` passou.

### Findings remanescentes

- `models.py` ainda reúne persistência de vários domínios; a Fase 3 extraiu o caso de uso de pedidos, sem separar todos os módulos/repositórios.
- Listagens continuam sem paginação.
- O banco `loja.db` preexistente não foi alterado; se contiver as contas do seed antigo, suas senhas precisam ser rotacionadas.
- Não há suíte de testes automatizados; a validação desta reexecução foi feita com compileall e Flask test client.

- Configuração externalizada e rotas separadas da inicialização Flask.
- Endpoint de reset exige `X-Admin-Key`; busca de preços valida entrada e faixa.
- Limites de desconto nomeados em `SALES_DISCOUNT_TIERS`.
- SQL parametrizado e hashes de senha estão descritos no relatório de auditoria.
- Controllers não capturam exceções genéricas nem devolvem detalhes internos; erros inesperados chegam ao handler central em `app.py`.
- Python 3.13.17 e dependências instalados em `.venv`. Compilação passou; smoke checks com banco temporário: `/health` 200, `GET /produtos` 200 e busca com `preco_min` inválido 400.
- Todos os endpoints registrados foram exercitados em banco temporário; os status estão registrados no smoke check de 24/11/2026.
