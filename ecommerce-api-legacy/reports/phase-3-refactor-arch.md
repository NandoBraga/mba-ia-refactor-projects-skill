# Fase 3 — Refatoração e validação

## Reexecução com protocolo reforçado — 01/12/2026

- Fases 1 e 2 foram refeitas percorrendo routes → controllers → services → repository e reavaliando autorização, validação, transações, volume de dados, logs e APIs/dependências deprecated.
- Fase 2 atual: 1 HIGH, 1 MEDIUM e 2 LOW; detalhes/IDs atuais estão em `audit-ecommerce-api-legacy.md` e `../../reports/audit-project-2.md`.
- Runtime integrado validou sintaxe em 12 arquivos, carregou Express 4.22.1/sqlite3 5.1.7, iniciou a aplicação e passou smoke checks de checkout aprovado/recusado, ausência de usuário em recusa, autorização administrativa e exclusão inexistente (404).
- Findings residuais: pagamento é simulado, relatório não limita matrículas, lockfile mantém dependências deprecated e logs não têm contexto correlacionável suficiente.

Execução refeita em 2026-12-01, após as fases 1 e 2 neste projeto.

## Base das fases anteriores

- Fase 1 inspecionou 12 arquivos JavaScript e os manifests `package.json` e `package-lock.json`; identificou Express 4.22.1, sqlite3 5.1.7, SQLite e as camadas existentes de rotas, controllers, serviços e repositório.
- Fase 2 registrou 10 achados: 1 HIGH, 6 MEDIUM e 3 LOW. O detalhamento está em `reports/audit-ecommerce-api-legacy.md` e `../reports/audit-project-2.md`.

## Alterações realizadas

- Seed inicial não usa mais senha fixa: banco vazio exige `INITIAL_USER_PASSWORD` de pelo menos 12 caracteres.
- Hash e verificação de senha agora usam `crypto.scrypt` assíncrono e comparação em tempo constante.
- Checkout valida tipos/campos e tamanho mínimo da senha; pagamento recusado não cria usuário; usuário, matrícula, pagamento e log são gravados em uma transação SQLite.
- Repositório implementa transações serializadas e a exclusão de usuário usa essa abstração.
- Relatório financeiro agrupa matrículas uma única vez por curso, evitando o filtro repetido sobre todos os alunos.
- Exclusão de usuário inexistente agora responde 404.
- Chave administrativa usa `crypto.timingSafeEqual` com validação de comprimentos.
- Middleware central registra metadados básicos do erro sem devolver detalhes internos ao cliente.
- README e `api.http` documentam configuração e senhas de exemplo compatíveis com a política.

## Validação e limitações

- `node`/`npm` não estão disponíveis no PATH, mas o runtime Node integrado foi usado para validar sintaxe em 12 arquivos JavaScript, carregar Express 4.22.1 e sqlite3 5.1.7, iniciar a aplicação e exercitar endpoints.
- Smoke checks passaram: checkout aprovado grava dados; checkout recusado não cria usuário; senha curta retorna 400; relatório exige chave e responde 200 autenticado; exclusão de usuário inexistente retorna 404.
- O projeto não contém suíte automatizada identificada na fase 1; os checks foram executados diretamente no runtime integrado com banco SQLite em memória.
- O caminho de pagamento continua sendo um simulador baseado no prefixo do cartão; integração real não foi criada por não haver gateway/credenciais especificados. Não usar para pagamentos reais.
- O achado sobre dependência transitiva deprecated no lockfile não foi alterado: atualizar a cadeia de dependências exigiria verificar compatibilidade com o runtime/instalação que não está disponível.
- O uso de `:memory:` permanece o padrão; dados não persistem entre reinicializações.
