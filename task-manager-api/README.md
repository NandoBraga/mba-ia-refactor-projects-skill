# task-manager-api

API de Task Manager em Python/Flask usada como entrada do desafio `refactor-arch`. Diferente dos outros projetos, este já possui alguma separação de camadas (`models/`, `routes/`, `services/`, `utils/`), mas ainda contém problemas arquiteturais e de qualidade.

As rotas ficam na camada HTTP e delegam regras e persistência aos serviços `TaskService`, `ReportService` e `UserService`, em `services/`.

## Como rodar

```bash
pip install -r requirements.txt
export APP_SECRET_KEY="<segredo-forte>"
export SEED_ADMIN_PASSWORD="<senha-forte>"
python seed.py
python app.py
```

No PowerShell, configure as variáveis com `$env:APP_SECRET_KEY` e `$env:SEED_ADMIN_PASSWORD`. O `seed.py` exige a senha administrativa externa e recusa executar se o banco já contiver dados. Em produção, defina `APP_ENV=production` e forneça uma `APP_SECRET_KEY` estável.

A aplicação sobe em `http://localhost:5000`. O `seed.py` popula o banco SQLite (`tasks.db`) com usuários, categorias e tasks de exemplo — **rode-o antes do primeiro boot**, caso contrário os endpoints vão retornar listas vazias.
