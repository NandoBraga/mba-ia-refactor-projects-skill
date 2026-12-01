# Relatório de Auditoria Arquitetural — task-manager-api

Reexecução da Fase 2 em 2026-12-01. O relatório consolidado e completo está em [`../../reports/audit-project-3.md`](../../reports/audit-project-3.md).

## Reauditoria reforçada — 01/12/2026 (estado atual)

Escopo relido: rotas, serviços, modelos, autenticação, configuração, seed e dependências. Stack conforme venv: Python 3.13.17, Flask 3.0.0, Flask-SQLAlchemy 3.1.1, Flask-CORS 4.0.0 e SQLAlchemy 2.1.9. Sem suíte automatizada identificada.

| Severidade | Quantidade |
|---|---:|
| CRITICAL | 0 |
| HIGH | 1 |
| MEDIUM | 4 |
| LOW | 0 |
| **Total aberto** | **5** |

### [HIGH] Autenticação preserva fallback de hash MD5 sem salt
- Local: `models/user.py:31-37`.
- Evidência: hashes sem prefixo moderno são comparados a MD5 legado e só migram após login bem-sucedido.
- Impacto: contas inativas mantêm hashes rapidamente quebráveis se o banco for exposto.
- Recomendação: definir migração/reset e prazo de remoção sem bloquear usuários válidos sem comunicação. (`P3-001`, aberto)

### [MEDIUM] Política de senha aceita quatro caracteres
- Local: `services/user_service.py:56-57,92-93`.
- Evidência: cadastro e atualização aceitam esse comprimento mínimo.
- Impacto: baixa resistência à adivinhação; elevar limite pode afetar clientes existentes.
- Recomendação: planejar política mais forte, rate limiting e migração compatível. (`P3-002`, aberto)

### [MEDIUM] Listagens e relatórios materializam coleções sem limite
- Local: `services/task_service.py:29-34,147-174`; `services/user_service.py:17-37,123-146`; `services/report_service.py:12-16,88-92`.
- Evidência: `.all()` carrega coleções completas e parte das estatísticas é calculada em Python.
- Impacto: memória, latência e payload crescem com o banco.
- Recomendação: paginação compatível e agregações no banco. (`P3-003`, aberto)

### [MEDIUM] Campos de usuário não têm validação de tipo uniforme
- Local: `services/user_service.py:40-63,73-100,148-158`.
- Evidência: `name`, `active`, `role` e credenciais não são todos validados antes de atribuir/verificar; payloads JSON incompatíveis podem gerar 500.
- Impacto: falha interna ou estado inesperado para entrada inválida.
- Recomendação: validar formato/tipo no serviço e mapear a 400/422. (`P3-004`, aberto)

### [MEDIUM] Seed pode deixar dados parciais após falha
- Local: `seed.py:41,67,96`; guarda em `seed.py:16-18`.
- Evidência: usuários, categorias e tarefas recebem commits em etapas; se houver falha intermediária, próxima execução aborta por banco não vazio.
- Impacto: seed incompleto sem retomada segura.
- Recomendação: transação única ou fluxo seguro de retomada em desenvolvimento. (`P3-005`, aberto)

## Atualização após Fase 3 — estado final

`P3-004` foi corrigido com validação de tipo para nome, papel, ativo e credenciais no serviço; `P3-005` foi corrigido removendo commits intermediários do seed, mantendo um commit final. A senha administrativa do seed agora exige 12 caracteres; seed em banco vazio e recusa de reexecução passaram em SQLite em memória.

| Severidade | Abertos após correções |
|---|---:|
| CRITICAL | 0 |
| HIGH | 1 |
| MEDIUM | 2 |
| LOW | 0 |
| **Total** | **3** |

Permanecem `P3-001`, `P3-002` e `P3-003`. A tabela anterior representa o estado antes desta execução da Fase 3. Os achados históricos abaixo são snapshots pré-refatoração.

## Resumo

| Severidade | Quantidade |
|---|---:|
| CRITICAL | 0 |
| HIGH | 2 |
| MEDIUM | 4 |
| LOW | 3 |
| **Total** | **9** |

O escopo identificou 23 arquivos Python/configuração. A auditoria atual cobre fallback MD5 de contas legadas; seed destrutivo com conta privilegiada previsível; política de senha fraca; conversão de filtros que pode gerar HTTP 500; chave de token instável sem configuração externa; coleções sem paginação; timestamp local ingênuo; helpers sem consumidores; e ramificação booleana redundante.

## Findings da Fase 2

### [HIGH] Compatibilidade de autenticação ainda aceita hashes MD5 legados
- Local: `models/user.py:31-37`.
- Evidência: hashes sem prefixos `scrypt:` ou `pbkdf2:` são comparados com MD5; a migração só ocorre após login válido.
- Impacto: contas inativas podem manter hashes rápidos e sem salt, vulneráveis a quebra offline se o banco for exposto.
- Recomendação: estabelecer prazo de migração/reset e remover o fallback quando todas as contas legadas forem migradas.

### [HIGH] Script de seed pode apagar dados e cria conta administrativa com credencial previsível
- Local: `seed.py:9-21`.
- Evidência: o script apaga tarefas, usuários e categorias existentes e recria uma conta admin com senha literal.
- Impacto: execução repetida destrói dados; credencial de demonstração conhecida pode conceder acesso administrativo.
- Recomendação: recusar seed em banco não vazio e exigir segredo externo para a conta privilegiada.

### [MEDIUM] Política de senha aceita apenas quatro caracteres
- Local: `services/user_service.py:56-57,92-93`.
- Evidência: criação e atualização aceitam senha de quatro caracteres; não foi localizada limitação de tentativas no login.
- Impacto: aumenta exposição à adivinhação de senha.
- Recomendação: adotar política mais forte e proteção contra tentativas repetidas, considerando contas existentes.

### [MEDIUM] Parâmetros numéricos inválidos da busca viram erro interno
- Local: `services/task_service.py:155-158`; resposta genérica em `app.py:33-38`.
- Evidência: `priority` e `user_id` são convertidos com `int()` sem tratar `ValueError`.
- Impacto: query string inválida resulta em HTTP 500 em vez de 400.
- Recomendação: validar os parâmetros e responder com erro de serviço 400.

### [MEDIUM] Chave de sessão muda entre processos quando não configurada
- Local: `config.py:5`; `utils/auth.py:13-15`.
- Evidência: sem `APP_SECRET_KEY`, cada processo gera uma chave aleatória independente.
- Impacto: tokens deixam de validar após reinício ou em workers diferentes.
- Recomendação: exigir chave estável por ambiente em produção.

### [MEDIUM] Listagens e resumo carregam coleções sem limite
- Local: `services/task_service.py:29-34`; `services/report_service.py:12-16`.
- Evidência: listagem e resumo materializam todas as tarefas/usuários.
- Impacto: latência e consumo de memória crescem com os dados armazenados.
- Recomendação: adicionar paginação e agregações SQL sem alterar o contrato público.

### [LOW] Timestamp do health check usa hora local sem fuso
- Local: `app.py:40-42`.
- Evidência: `datetime.datetime.now()` produz timestamp local ingênuo.
- Impacto: consumidores não conseguem interpretar o fuso com segurança.
- Recomendação: retornar UTC em ISO 8601.

### [LOW] Módulo de helpers legado sem consumidores
- Local: `utils/helpers.py:1-117`.
- Evidência: busca no projeto não encontrou imports ou chamadas às funções; há validações e constantes também presentes nos serviços.
- Impacto: código morto e regras duplicadas confundem a implementação vigente.
- Recomendação: remover se não houver API externa dependente ou migrar apenas funções necessárias.

### [LOW] Validação de prioridade contém ramificação booleana redundante
- Local: `models/task.py:47-50`.
- Evidência: `if`/`else` retornam diretamente o resultado da comparação dos limites.
- Impacto: linhas e caminho de execução extras sem mudar o resultado.
- Recomendação: retornar diretamente a comparação.

Não foram encontradas chamadas atuais a `Query.get()` ou `datetime.utcnow()`. Python 3.13.17, Flask 3.0.0, Flask-SQLAlchemy 3.1.1, Flask-CORS 4.0.0 e SQLAlchemy 2.1.9 foram confirmados na `.venv`; `compileall` e os smoke checks passaram.

A solicitação do usuário autoriza explicitamente a reexecução da Fase 3. Resultados e alterações serão registrados em [`phase-3-refactor-arch.md`](phase-3-refactor-arch.md).
