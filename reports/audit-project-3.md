# Relatório de Auditoria Arquitetural — Projeto 3

- Projeto: `task-manager-api`
- Data: baseline 2026-10-28; reexecução 2026-11-24
- Stack: Python; Flask 3.0.0; Flask-SQLAlchemy 3.1.1; Flask-CORS 4.0.0 (`requirements.txt`)
- Escopo: 13 arquivos de aplicação/configuração inspecionados (`app.py`, `database.py`, `seed.py`, três models, três route modules, serviço de notificações, helpers e requirements)
- Domínio: API Task Manager com usuários, tarefas, categorias e relatórios
- Arquitetura atual: separação parcial por `models/`, `routes/`, `services/` e `utils/`; a lógica de tarefas foi extraída para `TaskService`, mas relatórios e usuários ainda concentram consultas e regras em rotas.
- Banco: SQLite (`sqlite:///tasks.db` em `app.py:11`)
- Execução: `python app.py`; Flask inicia em `0.0.0.0:5000` com debug ligado.

## Resumo

| Severidade | Quantidade |
|---|---:|
| CRITICAL | 1 |
| HIGH | 4 |
| MEDIUM | 3 |
| LOW | 2 |
| **Total** | **10** |

## Findings

### [CRITICAL] Hash MD5 inadequado para senhas e campo secreto serializado
- Local: `models/user.py:16-32`
- Evidência: `to_dict()` inclui `password`; `set_password` e `check_password` usam MD5 direto, sem salt nem função de derivação para senha.
- Impacto: APIs que usam `to_dict()` podem revelar os hashes, que são rápidos de quebrar; senhas ficam expostas em respostas e em dumps.
- Recomendação: remover `password` de qualquer representação pública, migrar para hash moderno específico para senhas (com salt/fator de custo) e invalidar/atualizar credenciais existentes.

### [HIGH] Segredo de aplicação hardcoded e servidor de desenvolvimento exposto
- Local: `app.py:11-15`, `30-34`
- Evidência: `SECRET_KEY` é literal; CORS é ativado sem opções restritivas; execução usa `debug=True` e `host='0.0.0.0'`.
- Impacto: chave pode ser compartilhada no repositório; debug em interface exposta pode divulgar detalhes internos. CORS sem política explícita amplia origens permitidas conforme defaults da extensão.
- Recomendação: carregar chave secreta de configuração segura, restringir CORS às origens necessárias e executar com debug desligado em ambiente exposto.

### [HIGH] Token de autenticação é literal previsível e não representa sessão segura
- Local: `routes/user_routes.py:185-211`
- Evidência: login retorna `fake-jwt-token-` concatenado ao ID; não há assinatura, expiração nem validação associada a esse token no código inspecionado.
- Impacto: clientes podem tratar identificador previsível como credencial, sem garantia criptográfica de integridade ou prazo.
- Recomendação: usar mecanismo de sessão/token mantido por biblioteca compatível, assinado com segredo seguro, com expiração e validação em rotas protegidas; não denominar token simulado como JWT.

### [HIGH] Corrigido — Rotas concentravam regras de domínio e acesso a dados
- Local corrigido: `routes/task_routes.py`; caso de uso extraído em `services/task_service.py`
- Evidência anterior: handlers faziam validação detalhada, consultas/commits ORM, cálculo de estatísticas e montagem de respostas diretamente.
- Evidência atual: o blueprint só lê parâmetros/payload, delega ao `TaskService` e traduz retornos/erros HTTP; não contém `db.session`, consultas `Task.query`, criação de entidades ou serialização de tarefas.
- Impacto resolvido: criação, consulta, atualização, busca e estatísticas ficam testáveis fora do contexto Flask e a validação/serialização está centralizada.
- Validação: compilação passou; `GET /health`, `GET /tasks`, `POST /tasks`, `GET /tasks/<id>`, `PUT /tasks/<id>`, `GET /tasks/search`, `GET /tasks/stats` e `DELETE /tasks/<id>` retornaram sucesso em banco temporário.
- Atualização: a extração também foi aplicada às rotas de usuários e relatórios, com `UserService` e `ReportService`.

### [HIGH] Endpoints não validavam token nem limitavam acesso aos próprios dados
- Local: `app.py:21-23`; `routes/task_routes.py:67`, `routes/user_routes.py:29,94,136,155`, `routes/report_routes.py:105` (baseline, commit `6d1ce62`)
- Evidência: endpoints aceitavam requisições sem validar token, e operações de tarefas/relatórios não impunham escopo por usuário.
- Impacto: acesso anônimo ou entre usuários podia expor e alterar dados.
- Recomendação: validar token assinado com expiração, aplicar autorização por papel e escopo de propriedade; implementado com `utils/auth.py` e guards das rotas.

### [MEDIUM] Padrões N+1 em listagens e relatórios
- Local: `routes/task_routes.py:14-57`; `routes/report_routes.py:53-68`, `157-165`; `routes/user_routes.py:10-25`
- Evidência: a listagem de tarefas consulta usuários/categorias por tarefa; relatórios consultam tarefas por usuário e contagem por categoria em loops; listagem de usuários acessa tarefas de cada usuário.
- Impacto: número de consultas cresce com os registros retornados.
- Recomendação: usar eager loading, agregações e consultas agrupadas com joins; paginar listagens extensas.

### [MEDIUM] Uso da API legada `Query.get()`
- Local: `routes/task_routes.py:42,51,67,117,122,158,188,195,227`; `routes/user_routes.py:29,94,136,155`; `routes/report_routes.py:105,192,213` (baseline, commit `6d1ce62`)
- Evidência: chamadas `Task.query.get`, `User.query.get` e `Category.query.get` buscavam registros por chave primária.
- Impacto: uso de API ORM legada; SQLAlchemy classifica `Query.get()` como legacy/deprecated.
- Recomendação: migrar para `db.session.get(Model, id)`. Os serviços atuais usam essa alternativa, conforme a [documentação de migração SQLAlchemy](https://docs.sqlalchemy.org/en/20/orm/queryguide/query.html#sqlalchemy.orm.Query.get).

### [MEDIUM] Uso de `datetime.utcnow()` deprecated
- Local: `models/task.py:15-16,52`; `models/user.py:14`; `models/category.py:11`; `routes/task_routes.py:31,72,215,285`; `routes/user_routes.py:172`; `routes/report_routes.py:35,42,45,71,133`; `seed.py:66-74`; `utils/helpers.py:38` (baseline)
- Evidência: geração de timestamps usava `datetime.utcnow()`, deprecated desde Python 3.12 ([documentação oficial Python 3.13](https://docs.python.org/3.13/library/datetime.html#datetime.datetime.utcnow)).
- Impacto: uso de API obsoleta e timestamps ingênuos podem ser interpretados como horário local.
- Recomendação: gerar UTC explícito e manter compatibilidade com as colunas SQLite existentes. Corrigido com `utils/dates.py::utc_now_naive`, que usa `datetime.now(timezone.utc)` e converte ao formato ingênuo UTC esperado pelo schema atual.

### [LOW] Retornos booleanos tinham ramificação redundante
- Local: `models/task.py::validate_status`; `models/user.py::is_admin` (baseline)
- Evidência: ambos usavam `if/else` para retornar diretamente o resultado de uma expressão booleana.
- Impacto: acrescenta linhas e caminhos sem alterar o comportamento.
- Recomendação: retornar a expressão diretamente; simplificado.

### [LOW] Limites de prioridade eram números mágicos duplicados
- Local: `models/task.py:12,46`; `routes/task_routes.py:104,113,182` (baseline, commit `6d1ce62`)
- Evidência: limites 1 e 5 e default 3 eram literais na validação.
- Impacto: alterações podiam deixar validações do model e do serviço divergentes.
- Recomendação: nomear e compartilhar constantes; corrigido com `MIN_PRIORITY`, `MAX_PRIORITY` e `DEFAULT_PRIORITY`.

## APIs deprecated

`Query.get()` foi identificada no baseline e migrada para `db.session.get(Model, id)`. O runtime da reexecução resolveu SQLAlchemy 2.1.9.

## Fase 3 — Reexecutada

- Playbook reforçado com padrão Flask: rota fina → `service/caso de uso`.
- Criado `services/task_service.py` para validação, persistência, busca, estatísticas e serialização de tarefas.
- `routes/task_routes.py` foi reduzido a leitura HTTP e tradução de respostas/erros.
- Compilação passou para `routes/task_routes.py` e `services/task_service.py`.
- Validados em banco temporário: `GET /health`, `GET /tasks`, `POST /tasks`, `GET /tasks/<id>`, `PUT /tasks/<id>`, `GET /tasks/search`, `GET /tasks/stats` e `DELETE /tasks/<id>`.
- Em 24/11/2026, Python 3.13.17 e dependências instalados; `compileall` passou. Smoke checks: health 200, tasks sem token 401, signup 201 (papel forçado a `user`), login 200, tasks autenticado 200 e resumo administrativo para usuário comum 403.
- `Task.validate_priority` e `TaskService` agora usam constantes `MIN_PRIORITY`, `MAX_PRIORITY` e `DEFAULT_PRIORITY` para as faixas antes literais.
- `datetime.utcnow()` foi substituído por helper UTC compatível com os campos SQLite.
- Todos os endpoints registrados foram exercitados com banco temporário; os status e fluxos estão documentados no relatório da Fase 3 do projeto.
