# Relatório de Auditoria Arquitetural — Projeto 3

- Projeto: `task-manager-api`
- Data: 2026-12-01
- Stack instalada: Python 3.13.17, Flask 3.0.0, Flask-SQLAlchemy 3.1.1, Flask-CORS 4.0.0 e SQLAlchemy 2.1.9 (confirmados na `.venv`).
- Escopo: 23 arquivos Python/configuração inventariados; aplicação, modelos, rotas, serviços, utilitários, seed e dependências inspecionados. Não foram encontrados testes automatizados.
- Domínio: gerenciamento de tarefas, usuários, categorias e relatórios.
- Banco: SQLite por padrão (`config.py:4`).
- Arquitetura: Flask com `models/`, `routes/`, `services/`, `utils/` e `config.py`; rotas delegam operações a serviços; `app.py` compõe a aplicação e centraliza erros.
- Limitação: o comando `python` não está no PATH deste terminal; a validação foi feita diretamente pelo executável da `.venv`.

## Reauditoria reforçada — estado atual, 01/12/2026

Protocolo percorreu rotas de tarefas/usuários/relatórios até serviços e modelos, além de configuração, seed e autenticação.

| Severidade | Abertos |
|---|---:|
| CRITICAL | 0 |
| HIGH | 1 |
| MEDIUM | 2 |
| LOW | 0 |
| **Total** | **3** |

Após a Fase 3, `P3-004` (tipos de usuário) e `P3-005` (commits parciais do seed) foram corrigidos. Estado final: 0 CRITICAL, 1 HIGH, 2 MEDIUM, 0 LOW (3); permanecem `P3-001`–`P3-003`. Detalhes em [`task-manager-api/reports/audit-task-manager-api.md`](../task-manager-api/reports/audit-task-manager-api.md).

## Resumo

| Severidade | Quantidade |
|---|---:|
| CRITICAL | 0 |
| HIGH | 2 |
| MEDIUM | 4 |
| LOW | 3 |
| **Total** | **9** |

## Findings

### [HIGH] Compatibilidade de autenticação ainda aceita hashes MD5 legados
- Local: `task-manager-api/models/user.py:31-37`.
- Evidência: hashes sem prefixos `scrypt:` ou `pbkdf2:` são comparados com MD5; a migração para o hash moderno só ocorre após login bem-sucedido.
- Impacto: contas inativas por longo período mantêm hashes rápidos e sem salt, vulneráveis a quebra offline se o banco for exposto.
- Recomendação: definir prazo de migração e fluxo de reset para contas restantes; remover o fallback quando a migração for concluída.

### [HIGH] Script de seed pode apagar dados e cria conta administrativa com credencial previsível
- Local: `task-manager-api/seed.py:9-21`.
- Evidência: `seed_data()` remove tarefas, usuários e categorias existentes e recria uma conta `admin` com senha literal no código.
- Impacto: executar o seed em banco já utilizado destrói dados; credenciais de demonstração conhecidas podem conceder acesso administrativo se o banco for exposto.
- Recomendação: impedir seed em banco não vazio e exigir segredo externo forte para a conta privilegiada; restringir dados de demonstração ao ambiente local.

### [MEDIUM] Política de senha aceita apenas quatro caracteres
- Local: `task-manager-api/services/user_service.py:56-57,92-93`.
- Evidência: criação e atualização aceitam senha com comprimento mínimo de quatro caracteres.
- Impacto: credenciais de baixa entropia são mais suscetíveis a adivinhação; não foi encontrada limitação de tentativas de login no fluxo inspecionado.
- Recomendação: adotar política de senha mais forte e proteção contra tentativas repetidas, considerando compatibilidade com contas existentes.

### [MEDIUM] Parâmetros numéricos inválidos da busca viram erro interno
- Local: `task-manager-api/services/task_service.py:155-158`; resposta genérica em `task-manager-api/app.py:33-38`.
- Evidência: `priority` e `user_id` são convertidos com `int()` sem tratar `ValueError`.
- Impacto: query strings malformadas produzem HTTP 500 em vez de erro de validação 400.
- Recomendação: validar e converter os parâmetros no serviço e lançar `ServiceError` com status 400 quando forem inválidos.

### [MEDIUM] Chave de sessão muda entre processos quando não configurada
- Local: `task-manager-api/config.py:5`; validação temporal do token em `task-manager-api/utils/auth.py:13-15`.
- Evidência: sem `APP_SECRET_KEY`, cada processo gera sua própria chave aleatória na inicialização.
- Impacto: tokens podem falhar após reinício e em deployments com múltiplos workers, pois foram assinados por outra chave.
- Recomendação: exigir `APP_SECRET_KEY` em produção e manter geração efêmera apenas no ambiente local.

### [MEDIUM] Listagens e resumo carregam coleções sem limite
- Local: `task-manager-api/services/task_service.py:29-34`; `task-manager-api/services/report_service.py:12-16`.
- Evidência: a listagem carrega todas as tarefas e o resumo carrega todas as tarefas e usuários em memória.
- Impacto: tempo de resposta e consumo de memória crescem com o banco; as respostas podem se tornar excessivamente grandes.
- Recomendação: paginar endpoints de coleção e calcular agregados do resumo no banco, preservando o contrato documentado.

### [LOW] Timestamp do health check usa hora local sem fuso
- Local: `task-manager-api/app.py:40-42`.
- Evidência: `datetime.datetime.now()` retorna data/hora local ingênua.
- Impacto: consumidores não conseguem determinar o fuso do timestamp com segurança.
- Recomendação: retornar timestamp UTC explícito em formato ISO 8601.

### [LOW] Módulo de helpers legado não possui consumidores no projeto
- Local: `task-manager-api/utils/helpers.py:1-117`.
- Evidência: busca no código não encontrou imports nem chamadas das funções desse módulo; há validações e constantes que também aparecem nos serviços.
- Impacto: mantém código não exercitado e regras duplicadas, dificultando identificar qual implementação é vigente.
- Recomendação: remover o módulo se não fizer parte de uma API externa ou migrar e reutilizar apenas as funções necessárias.

### [LOW] Validação de prioridade usa ramificação booleana desnecessária
- Local: `task-manager-api/models/task.py:47-50`.
- Evidência: o método retorna `True` ou `False` a partir da mesma comparação de limites.
- Impacto: adiciona ramificação sem alterar o resultado.
- Recomendação: retornar diretamente `MIN_PRIORITY <= p <= MAX_PRIORITY`.

## APIs deprecated e pontos não confirmados

- Não foram encontradas chamadas a `Query.get()` ou `datetime.utcnow()` no código atual; as ocorrências da auditoria anterior já foram migradas.
- Python 3.13.17 e as versões dos pacotes listadas no cabeçalho foram confirmados com `pip show`. Não há chamadas atuais às APIs que haviam sido marcadas deprecated na auditoria anterior.

## Confirmação para refatorar

A solicitação do usuário pediu explicitamente a reexecução das Fases 1, 2 e 3. As referências acima registram o estado observado na auditoria, antes das correções da Fase 3; ver `task-manager-api/reports/phase-3-refactor-arch.md` para resultados e status atual.
