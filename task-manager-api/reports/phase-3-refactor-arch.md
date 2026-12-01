# Refactor Arch — Fase 3 — task-manager-api (reexecução)

## Reexecução 01/12/2026

### Reexecução após protocolo reforçado

- Fase 2 percorreu rotas de tarefas, usuários e relatórios até os serviços/modelos e reavaliou autenticação, tipos, seed e coleções sem limite.
- `UserService` agora rejeita tipos inválidos em nome, papel, ativo e credenciais; seed exige senha administrativa de pelo menos 12 caracteres e usa `flush()` nos estágios intermediários, com um commit final.
- `compileall` passou para app, seed, modelos, rotas e serviços. Smoke check em SQLite temporário confirmou rejeição de `active` não booleano e senha de login não textual.
- Seed executado em SQLite em memória: 3 usuários, 4 categorias e 10 tarefas; nova execução foi recusada sem apagar dados.
- Permanecem fallback MD5 legado, política mínima de senha de quatro caracteres e coleções/relatórios sem limite; alteração de política e paginação foram registradas como decisões de compatibilidade pendentes.
- Auditoria local atual: 1 HIGH e 2 MEDIUM em aberto.

### Fase 1 — Análise

- Stack detectada: Python/Flask, com SQLite por padrão; 23 arquivos Python/configuração foram inventariados fora de ambientes virtuais e caches.
- O projeto já possui `models/`, `routes/`, `services/` e `utils/`; as rotas delegam casos de uso a serviços e `app.py` centraliza a composição e os erros.
- A `.venv` confirma Python 3.13.17, Flask 3.0.0, Flask-SQLAlchemy 3.1.1, Flask-CORS 4.0.0 e SQLAlchemy 2.1.9 via `pip show`.
- Não foram encontrados testes automatizados.

### Fase 2 — Auditoria

- Reexecução encontrou 9 findings: 2 HIGH, 4 MEDIUM e 3 LOW. Detalhes e referências estão em [`../../reports/audit-project-3.md`](../../reports/audit-project-3.md).
- `Query.get()` e `datetime.utcnow()` não aparecem no código atual; as ocorrências anteriores foram migradas.

### Fase 3 — Refatoração e validação

- `TaskService.search` agora trata filtros `priority` e `user_id` inválidos com `ServiceError` (HTTP 400).
- `config.py` exige `APP_SECRET_KEY` quando `APP_ENV=production`; no modo local continua usando uma chave efêmera.
- `seed.py` exige `SEED_ADMIN_PASSWORD`, gera senhas imprevisíveis para os usuários de exemplo e recusa executar em banco que já contenha dados, sem apagar registros.
- `/health` retorna timestamp UTC explícito; removidos imports sem uso de `app.py` e `models/task.py`; `Task.validate_priority` retorna diretamente a comparação.
- README do projeto atualizado com as variáveis necessárias para seed e produção.
- `compileall` passou para `app.py`, `config.py`, models, routes, services, utils e `seed.py`.
- Test client usou `DATABASE_URI=sqlite://` (banco em memória): seed inicial e recusa de seed repetido passaram; raiz, health, autenticação, CRUD de tarefas/usuários/categorias, busca válida/inválida e relatórios responderam com os status esperados. Nenhum banco local foi usado.
- `git diff --check` passou.

### Findings que permanecem

- O fallback MD5 permanece para autenticar e migrar contas legadas sem bloquear usuários; planejar remoção após prazo de migração.
- O comprimento mínimo de senha continua em quatro caracteres para preservar o comportamento atual; requer decisão de política e compatibilidade.
- Listagens não têm paginação e `utils/helpers.py` não possui consumidores; essas melhorias não foram incluídas nesta alteração focada.
- A instalação não possui suíte de testes automatizados; a validação foi feita com compileall e test client.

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
