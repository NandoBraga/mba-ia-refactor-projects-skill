# code-smells-project

API de E-commerce em Python/Flask usada como entrada do desafio `refactor-arch`.

O entry point `app.py` configura a aplicação; `routes.py` registra os endpoints e aplica autorização; `controllers.py` traduz HTTP; `services/` implementa casos de uso; `models.py` concentra persistência; `database.py` gerencia conexões SQLite por requisição. Configure segredos e origens conforme `.env.example`. Cadastre `INITIAL_ADMIN_PASSWORD` antes do primeiro boot para criar o admin; em produção, configure `APP_ENV=production` e `APP_SECRET_KEY`. Login retorna token Bearer; rotas administrativas exigem usuário admin. O endpoint `POST /admin/reset-db` mantém o header `X-Admin-Key` igual a `ADMIN_API_KEY`.

## Como rodar

```bash
pip install -r requirements.txt
python app.py
```

A aplicação sobe em `http://localhost:5000`. O banco SQLite (`loja.db`) é criado automaticamente no primeiro boot, já com produtos e usuários de exemplo.
