# Auditoria arquitetural — code-smells-project

Reexecução da Fase 2 em 2026-12-01. Este é o relatório detalhado local; o consolidado está em [audit-project-1.md](../../reports/audit-project-1.md).

## Reauditoria reforçada — 01/12/2026 (estado atual)

Escopo relido: 10 arquivos Python e 2 arquivos de configuração, além de rotas, controllers, serviços, modelos, banco, autenticação, README, skill e relatórios. Stack confirmada no venv: Python 3.13.17, Flask 3.1.1, Flask-CORS 5.0.1 e SQLite 3.50.4. A revisão confirmou que `/admin/reset-db` agora delega para `models.reset_database()`; esse achado está corrigido.

| Severidade | Quantidade |
|---|---:|
| CRITICAL | 0 |
| HIGH | 0 |
| MEDIUM | 4 |
| LOW | 1 |
| **Total aberto** | **5** |

### [MEDIUM] Health controller consulta o banco e expõe contagens internas
- Local: `controllers.py:247-255`.
- Evidência: handler executa quatro consultas SQL; resposta pública inclui contagens de usuários, pedidos e produtos.
- Impacto: controller acoplado à persistência e metadados internos acessíveis sem autenticação.
- Recomendação: extrair consulta para camada de aplicação/modelo e avaliar payload mínimo, documentando eventual mudança de contrato. (`P1-001`, aberto)

### [MEDIUM] Validação de domínio de produto permanece nos controllers
- Local: `controllers.py:22-99`.
- Evidência: handlers decidem categorias válidas, limites de nome, preço e estoque e repetem verificações; atualização não aplica todos os limites da criação.
- Impacto: regras divergentes e difíceis de testar sem contexto HTTP.
- Recomendação: mover invariantes para serviço de produto e deixar no controller tradução HTTP. (`P1-002`, aberto)

### [MEDIUM] E-mail duplicado não é impedido por restrição no banco
- Local: `database.py:29-35`; `models.py:96-100`; `controllers.py:153-159`.
- Evidência: coluna sem `UNIQUE`; checagem precede o INSERT em operação separada.
- Impacto: cadastros concorrentes podem criar e-mails duplicados.
- Recomendação: planejar migração compatível para restrição única e tratar conflito; schema não alterado nesta rodada. (`P1-003`, aberto)

### [MEDIUM] Listagens materializam tabelas inteiras
- Local: `models.py:14-15,70-71,134-168,197-215`.
- Evidência: produtos, usuários, pedidos e busca usam `fetchall()` sem limite.
- Impacto: memória, latência e tamanho da resposta crescem com o banco.
- Recomendação: planejar paginação compatível ou versionar a API. (`P1-004`, aberto)

### [LOW] Regras de fluxo e notificações demonstrativas ficam no controller
- Local: `controllers.py:182-196,223-240`.
- Evidência: handlers validam itens/estados e imprimem notificações após gravação; não chamam provedores de notificação.
- Impacto: regras e efeitos acoplados ao transporte; prints sugerem integração inexistente. (`P1-005`, aberto)

## Atualização após Fase 3 — estado final

`P1-001` teve a consulta SQL extraída para `models.get_health_status`; permanece somente a exposição de contagens agregadas, reclassificada como LOW. `P1-005` teve transição e notificações demonstrativas movidas para serviços; permanece LOW porque os avisos são simulações.

| Severidade | Abertos após correções |
|---|---:|
| CRITICAL | 0 |
| HIGH | 0 |
| MEDIUM | 3 |
| LOW | 2 |
| **Total** | **5** |

`P1-002`, `P1-003` e `P1-004` permanecem abertos. A tabela anterior representa o estado antes desta execução da Fase 3. Os achados históricos abaixo são snapshots pré-refatoração.

## Resumo

| Severidade | Quantidade |
|---|---:|
| CRITICAL | 1 |
| HIGH | 3 |
| MEDIUM | 7 |
| LOW | 1 |
| **Total** | **12** |

Stack confirmada: Python 3.13.17, Flask 3.1.1, Flask-CORS 5.0.1 e SQLite 3.50.4. Foram inventariados 8 arquivos Python/configuração. O banco local existente foi preservado. Nenhum teste automatizado foi localizado.

## Findings

### [CRITICAL] Quantidade inválida no checkout pode aumentar estoque e gerar total negativo
- Local: `controllers.py:163-180`; `models.py:87-113`.
- Evidência: o fluxo não exige quantidade inteira positiva antes do cálculo e da baixa de estoque.
- Impacto: valores negativos podem resultar em total negativo e aumento do estoque.
- Recomendação: validar item, ID e quantidade antes de qualquer consulta/escrita.

### [HIGH] Rotas expõem dados pessoais e operações de pedidos sem autenticação
- Local: `routes.py:11-26`.
- Evidência: rotas de usuários, pedidos e faturamento não têm autenticação; somente reset verifica chave.
- Impacto: exposição de dados e alteração indevida de status.
- Recomendação: autenticação por token, autorização por dono/admin e proteção dos fluxos administrativos.

### [HIGH] Seed inclui credenciais privilegiadas previsíveis
- Local: `database.py:57-59,76-84`.
- Evidência: inicialização de banco vazio cria admin e usuários com senhas literais.
- Impacto: credenciais conhecidas podem ser usadas em instância recém-criada.
- Recomendação: senha inicial de admin por ambiente e segredos aleatórios para contas demo.

### [HIGH] Controllers e módulo de modelos concentram responsabilidades
- Local: `controllers.py:19-52,55-83,96-113,127-190,202-216`; `models.py:1-188`.
- Evidência: validações de domínio e efeitos colaterais ficam nos controllers; SQL e fluxos de quatro domínios ficam no mesmo módulo.
- Impacto: acoplamento e dificuldade de testes isolados.
- Recomendação: extrair casos de uso para serviços e separar persistência por domínio.

### [MEDIUM] Consulta repetida de itens por pedido
- Local: `models.py:117-132`.
- Evidência: `_pedidos` consulta os itens dentro do loop de pedidos.
- Impacto: padrão N+1.
- Recomendação: JOIN único e agrupamento.

### [MEDIUM] Conexão SQLite global compartilhada
- Local: `database.py:5-12`.
- Evidência: conexão global com `check_same_thread=False`, sem isolamento por requisição.
- Impacto: interleaving de transações concorrentes.
- Recomendação: conexão por contexto e fechamento no teardown.

### [MEDIUM] Cadastro não impede e-mails duplicados
- Local: `database.py:28-35`; `models.py:73-80`.
- Evidência: sem UNIQUE e sem consulta de duplicidade.
- Impacto: identidade ambígua no login.
- Recomendação: validar duplicidade e tratar constraint UNIQUE.

### [MEDIUM] Cadastro aceita senha sem comprimento mínimo
- Local: `controllers.py:127-140`.
- Evidência: a criação verifica somente se a senha não está vazia.
- Impacto: senhas arbitrariamente curtas facilitam adivinhação.
- Recomendação: definir e validar política mínima no caso de uso de cadastro.

### [MEDIUM] JSON ausente ou malformado pode gerar HTTP 500
- Local: `controllers.py:145-151,202-207`; handler em `app.py:12-21`.
- Evidência: chamadas a `.get()` sem validar objeto.
- Impacto: erro de entrada vira erro interno.
- Recomendação: validar corpo e responder 400.

### [MEDIUM] Tipos de entrada não são verificados antes de comparações
- Local: `controllers.py:31-44,71-80`.
- Evidência: nome, preço e estoque são usados sem validar tipos.
- Impacto: tipos incompatíveis podem gerar 500.
- Recomendação: validar tipos e faixa na fronteira.

### [MEDIUM] Status de pedido inexistente retorna sucesso
- Local: `controllers.py:202-216`; `models.py:163-167`.
- Evidência: resultado de UPDATE ignorado.
- Impacto: resposta 200 sem alteração.
- Recomendação: responder 404 se nenhuma linha foi afetada.

### [MEDIUM] Listagens sem paginação
- Local: `models.py:14-15,57-58,139-140`.
- Evidência: chamadas integrais de `fetchall()`.
- Impacto: crescimento de memória e payload.
- Recomendação: paginação compatível com a API.

### [LOW] Health expõe metadados e fixa ambiente como produção
- Local: `controllers.py:223-245`.
- Evidência: campo de ambiente literal e contagens internas.
- Impacto: informação imprecisa e desnecessária.
- Recomendação: health público mínimo.

## APIs deprecated

Nenhuma ocorrência foi confirmada no código atual. Runtime Python e SQLite embutido pendentes de confirmação.
