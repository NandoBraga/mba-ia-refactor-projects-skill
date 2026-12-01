# Relatório de Auditoria Arquitetural — Projeto 1

- Projeto: `code-smells-project`
- Data: 2026-12-01
- Stack confirmada: Python 3.13.17, Flask 3.1.1, Flask-CORS 5.0.1 e SQLite 3.50.4 na `.venv`.
- Escopo: 8 arquivos Python/configuração (`app.py`, `config.py`, `controllers.py`, `database.py`, `models.py`, `routes.py`, `requirements.txt`, `.env.example`); README e arquivos da skill consultados. Nenhum teste automatizado foi encontrado.
- Domínio: API de e-commerce com produtos, usuários, pedidos, estoque e relatório de vendas.
- Banco: SQLite em `DATABASE_PATH`; `loja.db` existe e foi preservado.
- Arquitetura: `app.py` configura Flask; `routes.py` registra rotas; `controllers.py` trata HTTP e validações; `models.py` concentra SQL, persistência e partes do fluxo de pedidos; conexão única em `database.py`.
- Execução documentada: `python app.py`, porta 5000. Versões instaladas e runtime SQLite não confirmados nesta fase.

## Reauditoria reforçada — estado atual, 01/12/2026

Inventário atual: 10 arquivos Python e 2 de configuração, mais a documentação/skill consultadas. O protocolo revisou handlers até serviços/persistência; `/admin/reset-db` delega a `models.reset_database()`.

| Severidade | Abertos |
|---|---:|
| CRITICAL | 0 |
| HIGH | 0 |
| MEDIUM | 3 |
| LOW | 2 |
| **Total** | **5** |

Após a Fase 3, `P1-001` teve o SQL extraído (resta apenas o risco LOW das contagens) e `P1-005` teve o fluxo movido para serviços (resta apenas simulação LOW). Estado final: 0 CRITICAL, 0 HIGH, 3 MEDIUM, 2 LOW (5). `P1-002`–`P1-004` permanecem. Detalhes em [`code-smells-project/reports/audit-code-smells-project.md`](../code-smells-project/reports/audit-code-smells-project.md).

## Resumo

| Severidade | Quantidade |
|---|---:|
| CRITICAL | 1 |
| HIGH | 3 |
| MEDIUM | 7 |
| LOW | 1 |
| **Total** | **12** |

## Findings — snapshot anterior à Fase 3

### [CRITICAL] Quantidade inválida no checkout pode aumentar estoque e gerar total negativo
- Local: `code-smells-project/controllers.py:163-180`; `code-smells-project/models.py:87-113`.
- Evidência: o controller verifica apenas se a lista de itens não está vazia; o modelo compara estoque com a quantidade sem exigir inteiro positivo e subtrai a quantidade do estoque.
- Impacto: quantidades negativas podem produzir pedido com valor negativo e aumentar o estoque.
- Recomendação: validar estrutura, IDs inteiros e quantidades estritamente positivas antes de consultar ou alterar dados.

### [HIGH] Rotas expõem dados pessoais e operações de pedidos sem autenticação
- Local: `code-smells-project/routes.py:11-26`.
- Evidência: listagem de usuários, consulta de usuário, listagem/consulta de pedidos, atualização de status e relatório são registrados sem autenticação; apenas `/admin/reset-db` verifica chave.
- Impacto: clientes podem consultar dados de usuários, pedidos e faturamento e alterar status de pedidos.
- Recomendação: emitir token no login; restringir consultas ao dono do recurso ou admin e operações administrativas ao papel admin.

### [HIGH] Banco novo recebe credenciais privilegiadas previsíveis no código
- Local: `code-smells-project/database.py:57-59,76-84`.
- Evidência: ao inicializar banco vazio, o seed cria usuário admin e contas de demonstração com senhas literais, ainda que armazenadas com hash.
- Impacto: quem conhece o repositório pode tentar credenciais conhecidas em uma instância recém-inicializada.
- Recomendação: exigir senha inicial administrativa por ambiente e gerar segredos aleatórios para contas de demonstração.

### [HIGH] Lógica de domínio e persistência não estão isoladas por caso de uso
- Local: `code-smells-project/controllers.py:19-52,55-83,96-113,127-190,202-216`; `code-smells-project/models.py:1-188`.
- Evidência: controllers aplicam validações de produto/usuário/pedido e efeitos de notificação; `models.py` mistura SQL e operações de quatro domínios, incluindo o fluxo de checkout.
- Impacto: regras não podem ser testadas isoladamente e mudanças de transporte e persistência ficam acopladas.
- Recomendação: extrair casos de uso coesos para serviços e deixar controllers traduzirem HTTP; organizar persistência por domínio.

### [MEDIUM] Carregamento de pedidos executa consulta de itens por pedido
- Local: `code-smells-project/models.py:117-132`.
- Evidência: `_pedidos` consulta itens dentro do loop de pedidos; o JOIN atual inclui produtos, mas não elimina a consulta repetida por pedido.
- Impacto: uma listagem com N pedidos executa N+1 consultas.
- Recomendação: buscar pedidos e itens em uma consulta com JOIN e agrupar linhas por pedido.

### [MEDIUM] Conexão SQLite global é compartilhada entre requisições concorrentes
- Local: `code-smells-project/database.py:5-12`.
- Evidência: `db_connection` global é reutilizada e aberta com `check_same_thread=False`; não há serialização de transações por requisição.
- Impacto: operações concorrentes podem intercalar transações e causar falhas ou inconsistência.
- Recomendação: usar conexão por contexto de requisição e fechá-la no teardown da aplicação.

### [MEDIUM] Cadastro permite e-mails duplicados
- Local: `code-smells-project/database.py:28-35`; `code-smells-project/models.py:73-80`.
- Evidência: a coluna `usuarios.email` não tem restrição UNIQUE e `criar_usuario` não verifica duplicidade.
- Impacto: login por e-mail pode selecionar conta ambígua e duplicar identidade.
- Recomendação: rejeitar e-mails existentes e adicionar restrição/migração UNIQUE com tratamento de conflito.

### [MEDIUM] Cadastro aceita senhas sem comprimento mínimo
- Local: `code-smells-project/controllers.py:127-140`.
- Evidência: o controller verifica apenas se a senha não está vazia antes de criar a conta.
- Impacto: credenciais de comprimento arbitrariamente curto facilitam adivinhação.
- Recomendação: exigir uma política mínima coerente e validar no caso de uso de cadastro.

### [MEDIUM] JSON ausente ou malformado pode resultar em HTTP 500
- Local: `code-smells-project/controllers.py:145-151,202-207`; handler genérico em `code-smells-project/app.py:12-21`.
- Evidência: login e atualização de status chamam `.get()` sem confirmar que o JSON é objeto.
- Impacto: entrada inválida é tratada como falha interna.
- Recomendação: validar objeto JSON na fronteira e responder HTTP 400.

### [MEDIUM] Tipos inválidos de preço, estoque e nome podem causar erro interno
- Local: `code-smells-project/controllers.py:31-44,71-80`.
- Evidência: o código compara preço/estoque e mede nome sem validar os tipos recebidos.
- Impacto: payloads com strings, listas ou booleanos podem produzir HTTP 500 em vez de erro de validação.
- Recomendação: validar tipos, finitude de preço e limites antes das comparações.

### [MEDIUM] Atualização de status responde sucesso para pedido inexistente
- Local: `code-smells-project/controllers.py:202-216`; `code-smells-project/models.py:163-167`.
- Evidência: `atualizar_status_pedido` ignora o número de linhas afetadas e o controller sempre retorna 200.
- Impacto: cliente recebe confirmação falsa para operação não aplicada.
- Recomendação: retornar resultado explícito da persistência e responder 404 quando nenhum pedido existir.

### [MEDIUM] Consultas de listagem não têm paginação
- Local: `code-smells-project/models.py:14-15,57-58,139-140`.
- Evidência: produtos, usuários e pedidos são materializados integralmente com `fetchall()`.
- Impacto: memória, latência e tamanho de resposta crescem junto com as tabelas.
- Recomendação: adicionar paginação compatível com a API ou limites configuráveis.

### [LOW] Health check informa ambiente de produção em qualquer configuração
- Local: `code-smells-project/controllers.py:223-245`.
- Evidência: o payload inclui `ambiente: producao` literal e contagens internas do banco.
- Impacto: o indicador é impreciso e revela metadados operacionais desnecessários.
- Recomendação: remover o campo fixo e manter health público mínimo, sem contagens.

## APIs deprecated e pontos não confirmados

Não foram encontradas chamadas explícitas a APIs deprecated no código inspecionado; versões de Python, Flask, Flask-CORS e SQLite foram confirmadas no ambiente virtual.

## Fase 3

A solicitação do usuário autorizou a reexecução da Fase 3. Este relatório registra o snapshot pré-refatoração; resultados e findings restantes estão em `code-smells-project/reports/phase-3-refactor-arch.md`.
