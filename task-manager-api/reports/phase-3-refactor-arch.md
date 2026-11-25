# Refactor Arch — Fase 3 — task-manager-api (reexecução)

## Atualização 24/11/2026

- `TaskService`, `UserService` e `ReportService` concentram operações de domínio e acesso aos dados; rotas de usuários e relatórios não executam consultas ORM nem cálculos de atraso.
- Limites de prioridade compartilham `MIN_PRIORITY`, `MAX_PRIORITY` e `DEFAULT_PRIORITY`; timestamps UTC usam `utils/dates.py` em vez de `datetime.utcnow()`.
- Token assinado com validade temporal é exigido nas rotas protegidas; signup não pode atribuir papel privilegiado e o acesso às tarefas é limitado por usuário/papel.
- Handlers centrais em `app.py` mapeiam erros de serviço e exceções inesperadas.
- O fallback MD5 permanece para migração gradual de senhas existentes; login regrava hash moderno após autenticação bem-sucedida.
- Python 3.13.17 e dependências instalados em `.venv`; `compileall` passou.
- `compileall` e test client com SQLite temporário passaram para todos os endpoints registrados: tarefas (CRUD, busca, estatísticas), usuários (cadastro/login, leitura/atualização/exclusão e tarefas do usuário), relatórios e categorias (CRUD).
- Verificados também controles: tasks anônimo 401; signup sempre `user`; operações administrativas negadas a usuário comum (403) e permitidas após concessão de papel admin no banco temporário.

## Alterações

- Criado `services/service_error.py` para compartilhar erros de caso de uso entre serviços e rotas.
- Criado `ReportService` para resumo geral, relatório por usuário, listagem/contagem de categorias e CRUD de categorias. Cálculos e acesso ao ORM saíram de `routes/report_routes.py`.
- Criado `UserService` para listagem, leitura, criação, atualização e exclusão de usuários, tarefas por usuário e login. Validação, consultas, persistência, cálculos de atraso e serialização saíram de `routes/user_routes.py`.
- A listagem de usuários usa `selectinload`; contagens de tarefas por categoria são agrupadas, e produtividade por usuário reutiliza a lista de tarefas carregada.
- `TaskService` e suas rotas agora usam o erro de serviço comum.
- Mantidos os endpoints e os formatos das respostas; rotas fazem a tradução de `ServiceError` para JSON/status HTTP.

## Validação

- Busca estática confirmou ausência de `Task.query`, `User.query`, `Category.query`, `db.session` e cálculos de data nas rotas de usuários e relatórios.
- Python 3.13.17 e dependências instalados em `.venv`; `compileall` passou.
- Test client com banco SQLite temporário exercitou todas as rotas registradas, incluindo autenticação, autorização e CRUD.
- `git diff --check` e revisão do diff foram executados.

## Findings restantes

- O fallback de autenticação MD5 permanece apenas para validar contas legadas e regravar o hash moderno após login válido; contas que não autenticarem ainda exigem migração planejada.
