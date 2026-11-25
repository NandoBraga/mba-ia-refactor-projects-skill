# Refactor Arch — Fase 3 — task-manager-api (reexecução)

## Atualização 24/11/2026

- `TaskService`, `UserService` e `ReportService` concentram operações de domínio e acesso aos dados; rotas de usuários e relatórios não executam consultas ORM nem cálculos de atraso.
- Token assinado com validade temporal é exigido nas rotas protegidas; signup não pode atribuir papel privilegiado e o acesso às tarefas é limitado por usuário/papel.
- Handlers centrais em `app.py` mapeiam erros de serviço e exceções inesperadas.
- O fallback MD5 permanece para migração gradual de senhas existentes; login regrava hash moderno após autenticação bem-sucedida.
- Validação desta reexecução foi estática. Python e daemon Docker indisponíveis; boot e endpoints não foram reexecutados.

## Alterações

- Criado `services/service_error.py` para compartilhar erros de caso de uso entre serviços e rotas.
- Criado `ReportService` para resumo geral, relatório por usuário, listagem/contagem de categorias e CRUD de categorias. Cálculos e acesso ao ORM saíram de `routes/report_routes.py`.
- Criado `UserService` para listagem, leitura, criação, atualização e exclusão de usuários, tarefas por usuário e login. Validação, consultas, persistência, cálculos de atraso e serialização saíram de `routes/user_routes.py`.
- A listagem de usuários usa `selectinload`; contagens de tarefas por categoria são agrupadas, e produtividade por usuário reutiliza a lista de tarefas carregada.
- `TaskService` e suas rotas agora usam o erro de serviço comum.
- Mantidos os endpoints e os formatos das respostas; rotas fazem a tradução de `ServiceError` para JSON/status HTTP.

## Validação

- Busca estática confirmou ausência de `Task.query`, `User.query`, `Category.query`, `db.session` e cálculos de data nas rotas de usuários e relatórios.
- `git diff --check` e revisão do diff foram executados.
- Python não está disponível no `PATH`, Docker não está conectado a um daemon e não há suite de testes no projeto. Não foi possível compilar os módulos, iniciar a aplicação ou chamar os endpoints nesta reexecução.

## Findings restantes

- As rotas ainda não validam o token emitido no login.
- O fallback de autenticação MD5 para usuários legados permanece.
- `datetime.utcnow()` continua presente; a compatibilidade/depreciação não foi confirmada sem o runtime Python.
