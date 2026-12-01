# ecommerce-api-legacy

LMS API (com fluxo de checkout) em Node.js/Express usada como entrada do desafio `refactor-arch`.

## Como rodar

```bash
npm install
```

No PowerShell, configure `ADMIN_API_KEY` e `INITIAL_USER_PASSWORD` antes de iniciar:

```powershell
$env:ADMIN_API_KEY = 'configure-uma-chave-aleatoria-segura'
$env:INITIAL_USER_PASSWORD = 'configure-uma-senha-com-12-caracteres-ou-mais'
npm start
```

A aplicação sobe em `http://localhost:3000`. O banco SQLite é em memória e já carrega seeds automaticamente no boot.

Exemplos de requisições estão em `api.http`.

O seed exige `INITIAL_USER_PASSWORD` com pelo menos 12 caracteres somente ao criar usuários em um banco vazio. O checkout atual simula a aprovação pelo prefixo do cartão; não deve ser usado para processar pagamentos reais.
