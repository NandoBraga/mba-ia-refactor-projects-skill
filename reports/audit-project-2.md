# Relatório de Auditoria Arquitetural — Projeto 2

- Projeto: `ecommerce-api-legacy`
- Data: 2026-12-01
- Stack e dependências resolvidas: Node.js runtime não identificado neste terminal; Express 4.22.1 e sqlite3 5.1.7 em `package-lock.json` e `node_modules`.
- Escopo: 12 arquivos JavaScript e 2 manifests de código/configuração; também consultei `api.http`, README e skill. `node_modules` foi excluído do inventário. Não foi encontrada suíte de testes.
- Domínio: LMS com usuários, cursos, matrículas, pagamentos e checkout.
- Banco: SQLite; padrão em memória (`src/config/index.js:5`), alterável por `DB_PATH`.
- Arquitetura: composition root em `src/app.js`; routes/controllers/services/repository, config e middleware separados. O banco fornece operações Promise; services implementam checkout, relatório e exclusão.
- Limitação: `node` e `npm` não estão acessíveis pelo PATH desta sessão; versões resolvidas foram lidas do lockfile e dos pacotes instalados. A validação de execução depende de localizar o runtime.

## Reauditoria reforçada — estado atual, 01/12/2026

Protocolo percorreu routes → controllers → services → repository. Checkout ainda é simulador, e agora o risco aparece explicitamente como residual.

| Severidade | Abertos |
|---|---:|
| CRITICAL | 0 |
| HIGH | 1 |
| MEDIUM | 1 |
| LOW | 2 |
| **Total** | **4** |

Findings atuais detalhados em [`ecommerce-api-legacy/reports/audit-ecommerce-api-legacy.md`](../ecommerce-api-legacy/reports/audit-ecommerce-api-legacy.md): `P2-001` aprovação por prefixo do cartão; `P2-002` relatório sem limite; `P2-003` dependências transitivas deprecated; `P2-004` contexto insuficiente nos logs. Findings anteriores corrigidos não entram na contagem.

## Resumo

| Severidade | Quantidade |
|---|---:|
| CRITICAL | 0 |
| HIGH | 1 |
| MEDIUM | 6 |
| LOW | 3 |
| **Total** | **10** |

## Findings — snapshot anterior à Fase 3

### [HIGH] Checkout aprova cartão por prefixo sem validar pagamento em gateway
- Local: `ecommerce-api-legacy/src/services/checkoutService.js:23-29`.
- Evidência: o estado pago é escolhido somente com `String(card).startsWith('4')`; em seguida são persistidos matrícula e pagamento como aprovados. `PAYMENT_GATEWAY_KEY` não é usado nesse fluxo.
- Impacto: qualquer entrada com esse prefixo é registrada como pagamento efetivado, sem autorização financeira.
- Recomendação: integrar um gateway real e persistir pagamento apenas após confirmação assinada do provedor. Enquanto for um simulador, não tratar seu resultado como autorização de produção.

### [MEDIUM] Seed cria usuário com senha conhecida no código
- Local: `ecommerce-api-legacy/src/repositories/database.js:38-43`.
- Evidência: inicialização de banco vazio cria um usuário de exemplo com senha literal, armazenada depois com scrypt.
- Impacto: quem conhece a fonte pode autenticar como a conta de seed em instâncias recém-inicializadas.
- Recomendação: exigir segredo de seed pelo ambiente ou gerar senha criptograficamente aleatória; não reutilizar credencial fixa.

### [MEDIUM] Checkout aceita senhas sem política mínima
- Local: `ecommerce-api-legacy/src/services/checkoutService.js:6-8`.
- Evidência: basta que `password` seja truthy; não há verificação de tipo ou comprimento mínimo antes de criar conta.
- Impacto: credenciais muito curtas ou de tipo inválido são aceitas e podem causar falhas durante hashing/autenticação.
- Recomendação: validar string e comprimento mínimo antes do uso.

### [MEDIUM] Hashing scrypt síncrono bloqueia o event loop
- Local: `ecommerce-api-legacy/src/repositories/database.js:48-60`; chamadas em `database.js:40` e `checkoutService.js:19`.
- Evidência: criação e verificação de senha usam `crypto.scryptSync()` em fluxos de requisição/inicialização.
- Impacto: trabalho de CPU bloqueia o loop de eventos enquanto as senhas são derivadas/verificadas, reduzindo concorrência.
- Recomendação: usar a API assíncrona `crypto.scrypt()` e comparar os buffers com `crypto.timingSafeEqual()`.

### [MEDIUM] Checkout pode persistir usuário/matrícula sem pagamento completo
- Local: `ecommerce-api-legacy/src/services/checkoutService.js:14-28`.
- Evidência: conta nova é inserida antes da decisão de pagamento; os inserts de matrícula, pagamento e audit log não estão numa transação.
- Impacto: pagamento recusado deixa usuário órfão; falha intermediária pode deixar matrícula sem pagamento.
- Recomendação: decidir pagamento antes de persistir a conta e envolver os writes de sucesso numa transação com rollback.

### [MEDIUM] Relatório filtra todos os estudantes novamente para cada curso
- Local: `ecommerce-api-legacy/src/services/reportService.js:10-16`.
- Evidência: todos os estudantes são carregados e `students.filter()` percorre a coleção para cada curso.
- Impacto: trabalho em memória cresce aproximadamente com o produto entre cursos e matrículas.
- Recomendação: agrupar os estudantes uma vez com `Map` por `course_id` ou agregá-los na consulta.

### [MEDIUM] Exclusão de usuário inexistente retorna confirmação de sucesso
- Local: `ecommerce-api-legacy/src/services/userService.js:11-13`; resposta em `src/controllers/userController.js:4-5`.
- Evidência: o resultado de `DELETE` é ignorado pelo controller, que sempre envia “Usuário deletado”.
- Impacto: resposta afirma que a exclusão ocorreu mesmo quando nenhuma linha foi alterada.
- Recomendação: verificar `changes` e responder 404 quando o usuário não existir.

### [LOW] Comparação de chave administrativa não é constante no tempo
- Local: `ecommerce-api-legacy/src/routes/index.js:12-21`.
- Evidência: as chaves são comparadas com `!==` em vez de comparação resistente a timing.
- Impacto: sob condições de observação repetida, comparações podem revelar informação parcial da chave.
- Recomendação: comparar buffers de mesmo tamanho com `crypto.timingSafeEqual()`.

### [LOW] Handler de erro não registra falhas na configuração atual
- Local: `ecommerce-api-legacy/src/middleware/errorHandler.js:1-3`; composição em `src/app.js:10-17`.
- Evidência: o middleware só chama `req.log?.error`, mas o app não configura logger nem atribui `req.log`.
- Impacto: a resposta 500 é segura, mas a falha fica sem registro operacional.
- Recomendação: configurar logger central estruturado, sem registrar dados sensíveis.

### [LOW] Lockfile mantém dependência transitiva marcada deprecated
- Local: `ecommerce-api-legacy/package-lock.json:33-38`.
- Evidência: `@npmcli/move-file@1.1.2` está marcada como deprecated e informa migração da funcionalidade para `@npmcli/fs`; é dependência transitiva opcional, não importada pela aplicação.
- Impacto: a cadeia de build conserva pacote sem suporte, embora o app não o use diretamente.
- Recomendação: revisar a dependência pai e atualizar a cadeia de build quando compatível; não substituir pacote transitivo manualmente.

## APIs deprecated e pontos não confirmados

- Não foram encontradas chamadas de API deprecated no código da aplicação.
- A dependência transitiva opcional `@npmcli/move-file@1.1.2` tem aviso de depreciação no lockfile; a alternativa indicada ali é `@npmcli/fs`.
- A versão do runtime Node não foi identificada nesta sessão; os testes e o boot ainda precisam ser executados com o runtime local.

## Fase 3

A solicitação do usuário autoriza a reexecução da Fase 3. Este relatório registra o snapshot anterior à refatoração; resultados e achados restantes estarão no relatório local da Fase 3.
