# Auditoria arquitetural — task-manager-api (reexecução)

> Este documento preserva o recorte da auditoria anterior, com quatro findings. A auditoria consolidada e atualizada, com os 10 achados do baseline, está em [`../../reports/audit-project-3.md`](../../reports/audit-project-3.md); use-a como referência para os totais e estado atual.

## Resumo consolidado da auditoria atual

| Severidade | Quantidade |
|---|---:|
| CRITICAL | 1 |
| HIGH | 4 |
| MEDIUM | 3 |
| LOW | 2 |
| **Total** | **10** |

O relatório consolidado contém os findings ordenados, seus arquivos/linhas de baseline, recomendações e status de correção. Entre eles estão o segundo LOW por limites de prioridade mágicos e a migração de `datetime.utcnow()` para `utils/dates.py`.

- **Data:** 2026-11-24
- **Stack:** Python; Flask 3.0.0, Flask-SQLAlchemy 3.1.1 e Flask-CORS 4.0.0, conforme `requirements.txt`.
- **Domínio:** gerenciamento de tarefas, usuários, categorias e relatórios.
- **Arquitetura na auditoria:** camadas parciais de routes/services/models; tarefas já delegadas a `TaskService`, enquanto usuários, relatórios e categorias ainda concentravam consultas e regras nos blueprints.
- **Escopo:** aplicação, configuração, models, rotas e serviços relevantes; runtime e testes não disponíveis para execução neste ambiente.

## Resumo da Fase 2

| Severidade | Quantidade |
|---|---:|
| CRITICAL | 1 |
| HIGH | 1 |
| MEDIUM | 2 |
| LOW | 0 |
| **Total** | **4** |

## Findings

### [CRITICAL] Rotas protegidas não validam o token emitido no login

- **Local:** registro dos blueprints em `app.py:21-23`; emissão do token em `routes/user_routes.py:211`; ausência de validação nos blueprints de tarefas, usuários e relatórios.
- **Evidência:** o login emite token assinado, mas os blueprints não têm hook/middleware que valide o bearer token antes de executar operações.
- **Impacto:** operações de leitura e alteração seguem acessíveis sem autenticação, incluindo dados de usuários e relatórios.
- **Recomendação:** validar token e identidade nas rotas privadas e aplicar autorização por recurso/role.

### [HIGH] Regras, consultas e serialização de usuários e relatórios estavam nas rotas

- **Local:** `routes/report_routes.py:12-101, 103-155, 157-223`; `routes/user_routes.py:11-211`.
- **Evidência:** os handlers consultavam o ORM, calculavam estatísticas/atrasos, validavam usuários e montavam payloads.
- **Impacto:** lógica de domínio acoplada ao transporte HTTP, difícil de testar e reutilizar em isolamento.
- **Recomendação:** delegar esses casos de uso a serviços, mantendo as rotas como fronteira HTTP.
- **Estado nesta reexecução:** tratado na Fase 3; ver `phase-3-refactor-arch.md`.

### [MEDIUM] Consultas N+1 em relatórios e listagem de usuários

- **Local:** `routes/report_routes.py:53-68, 157-165`; `routes/user_routes.py:11-25`.
- **Evidência:** a produtividade consultava tarefas por usuário, a listagem de categorias contava tarefas por categoria, e a lista de usuários acessava a relação de tarefas individualmente.
- **Impacto:** o número de consultas crescia com usuários/categorias retornados.
- **Recomendação:** agrupar tarefas em memória/SQL, usar agregação por categoria e eager loading para usuários.
- **Estado nesta reexecução:** tratado na Fase 3 com agrupamento de tarefas, contagem agrupada e `selectinload`.

### [MEDIUM] Hash MD5 permanece como fallback de autenticação legada

- **Local:** `models/user.py:34`.
- **Evidência:** contas legadas ainda podem ser verificadas com MD5 antes de serem regravadas com hash moderno após login bem-sucedido.
- **Impacto:** contas que ainda não autenticaram mantêm hashes rápidos de quebrar caso o banco seja exposto.
- **Recomendação:** planejar migração/expiração de contas legadas sem enfraquecer o fluxo de autenticação.

## APIs deprecated e pontos não confirmados (estado desta auditoria anterior)

Na execução anterior, `datetime.utcnow()` não foi confirmado devido à falta de runtime. Na reexecução atual com Python 3.13.17 foi confirmado como deprecated e migrado para `utils/dates.py::utc_now_naive`; veja o relatório consolidado.

## Confirmação e escopo da Fase 3

A nota acima registra o escopo original. Depois dela, a autenticação e os guards de autorização também foram implementados; o fallback MD5 permanece para migração gradual de contas legadas.
