# code-smells-project

API de E-commerce em Python/Flask usada como entrada do desafio `refactor-arch`.

O entry point `app.py` configura a aplicação; `routes.py` registra os endpoints; `controllers.py` traduz HTTP e delega operações; `models.py` concentra operações de persistência; `database.py` gerencia SQLite. Configure segredos e origens conforme `.env.example`. O endpoint `POST /admin/reset-db` exige o header `X-Admin-Key` igual a `ADMIN_API_KEY`.

## Como rodar

```bash
pip install -r requirements.txt
python app.py
```

A aplicação sobe em `http://localhost:5000`. O banco SQLite (`loja.db`) é criado automaticamente no primeiro boot, já com produtos e usuários de exemplo.
