# Auditoria arquitetural — ecommerce-api-legacy

Reexecução da Fase 2 em 2026-12-01. Relatório detalhado local; consolidado em [audit-project-2.md](../../reports/audit-project-2.md).

## Reauditoria reforçada — 01/12/2026 (estado atual)

Escopo relido: rotas, controllers, serviços, repositório SQLite, configuração, middleware, manifests e lockfile. Express 4.22.1 e sqlite3 5.1.7 estão confirmados nos pacotes/lockfile; versão Node não identificada pelo PATH. Runtime Node integrado permitiu smoke checks. Não há suíte automatizada identificada.

| Severidade | Quantidade |
|---|---:|
| CRITICAL | 0 |
| HIGH | 1 |
| MEDIUM | 1 |
| LOW | 2 |
| **Total aberto** | **4** |

### [HIGH] Checkout aprova pagamento pelo prefixo do cartão
- Local: `src/services/checkoutService.js:19-20`.
- Evidência: `String(card).startsWith('4')` define `PAID` sem chamada a gateway; a chave configurada não participa da decisão.
- Impacto: entrada do cliente gera matrícula/pagamento aprovados sem autorização financeira real.
- Recomendação: integrar gateway e verificar confirmação assinada; manter simulador isolado sem uso de produção até existir integração autorizada. (`P2-001`, aberto)

### [MEDIUM] Relatório materializa todas as matrículas sem limite
- Local: `src/services/reportService.js:5-12`.
- Evidência: consultas carregam todos os cursos e todas as matrículas/alunos para montar a resposta.
- Impacto: memória e payload crescem conforme o banco.
- Recomendação: planejar paginação/versionamento ou carregar detalhes sob demanda, mantendo autorização administrativa. (`P2-002`, aberto)

### [LOW] Lockfile conserva dependências transitivas deprecated
- Local: `package-lock.json:33-38,164,767,831,1078,1482,1573,1722,2117`.
- Evidência: avisos de depreciação registrados no lockfile, incluindo pacotes de build não importados diretamente pela aplicação.
- Impacto: cadeia de instalação mantém componentes sem suporte indicado.
- Recomendação: atualizar dependências pai e validar compatibilidade em mudança separada; não trocar pacote transitivo isoladamente. (`P2-003`, aberto)

### [LOW] Contexto de log é insuficiente para diagnóstico
- Local: `src/middleware/errorHandler.js:1-3`.
- Evidência: logger registra nome/código, sem stack/contexto correlacionável; resposta ao cliente é genérica.
- Impacto: diagnóstico de falhas inesperadas fica limitado. (`P2-004`, aberto)

## Atualização após Fase 3 — estado final

Esta execução voltou a validar os 12 arquivos JavaScript e checkout, relatório e exclusão com SQLite em memória. Findings abertos permanecem: gateway real e paginação/dependências dependem de integração ou compatibilidade não especificadas.

| Severidade | Abertos após correções |
|---|---:|
| CRITICAL | 0 |
| HIGH | 1 |
| MEDIUM | 1 |
| LOW | 2 |
| **Total** | **4** |

Permanecem `P2-001` a `P2-004`. Os achados históricos abaixo são snapshots pré-refatoração.

## Resumo

| Severidade | Quantidade |
|---|---:|
| CRITICAL | 0 |
| HIGH | 1 |
| MEDIUM | 6 |
| LOW | 3 |
| **Total** | **10** |

Stack resolvida: Express 4.22.1, sqlite3 5.1.7. Runtime Node não está no PATH. 12 arquivos JavaScript e 2 manifests de código/configuração inspecionados; não há testes automatizados.

## Findings

### [HIGH] Checkout simulado registra pagamento aprovado apenas pelo prefixo do cartão
- Local: `src/services/checkoutService.js:23-29`.
- Evidência: primeiro caractere decide o status pago, sem chamada a gateway.
- Impacto: entrada arbitrária pode gerar matrícula e pagamento marcados como pagos.
- Recomendação: gateway real ou manter explícito como simulador sem autorização de produção.

### [MEDIUM] Seed contém senha fixa para usuário de demonstração
- Local: `src/repositories/database.js:38-43`.
- Evidência: credencial literal é aplicada ao usuário inicial e depois hasheada.
- Impacto: login conhecido em banco recém-criado.
- Recomendação: segredo externo ou senha aleatória.

### [MEDIUM] Checkout não impõe política de senha
- Local: `src/services/checkoutService.js:6-8`.
- Evidência: apenas valor truthy é exigido.
- Impacto: senha curta/tipo inválido é aceita ou falha na derivação.
- Recomendação: validar string e comprimento.

### [MEDIUM] scrypt síncrono bloqueia o event loop
- Local: `src/repositories/database.js:48-60`; uso em `database.js:40` e `services/checkoutService.js:19`.
- Evidência: `crypto.scryptSync()` em hashing e verificação.
- Impacto: reduz concorrência do servidor.
- Recomendação: API assíncrona `crypto.scrypt()`.

### [MEDIUM] Checkout não é atômico
- Local: `src/services/checkoutService.js:14-28`.
- Evidência: usuário é criado antes da recusa e matrícula/pagamento/log não compartilham transação.
- Impacto: registros órfãos ou inconsistentes.
- Recomendação: verificar resultado primeiro e transacionar os writes.

### [MEDIUM] Relatório repete filtro em memória por curso
- Local: `src/services/reportService.js:10-16`.
- Evidência: `students.filter()` percorre toda a coleção para cada curso.
- Impacto: custo cresce com cursos × matrículas.
- Recomendação: agrupar uma vez por curso.

### [MEDIUM] Exclusão inexistente confirma sucesso
- Local: `src/services/userService.js:11-13`; `src/controllers/userController.js:4-5`.
- Evidência: `changes` é ignorado.
- Impacto: resposta de sucesso falsa.
- Recomendação: 404 se nenhum registro for removido.

### [LOW] Chave administrativa comparada sem timing-safe
- Local: `src/routes/index.js:12-21`.
- Evidência: uso de `!==`.
- Impacto: potencial canal temporal de baixa severidade.
- Recomendação: `crypto.timingSafeEqual()`.

### [LOW] Erros não são registrados
- Local: `src/middleware/errorHandler.js:1-3`; `src/app.js:10-17`.
- Evidência: `req.log` é opcional e nenhum logger é configurado.
- Impacto: falhas 500 ficam sem observabilidade.
- Recomendação: configurar logger seguro.

### [LOW] Dependência transitiva marcada deprecated
- Local: `package-lock.json:33-38`.
- Evidência: `@npmcli/move-file@1.1.2` é opcional/transitiva e traz aviso de depreciação; indica `@npmcli/fs`.
- Impacto: pacote de build legado, sem import direto na aplicação.
- Recomendação: atualizar cadeia pai quando compatível.

## Pontos não confirmados

Runtime Node não identificado nesta sessão; boot e smoke checks serão executados na Fase 3 se um executável estiver disponível.
