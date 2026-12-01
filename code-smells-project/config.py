import os
import secrets


APP_ENV = os.environ.get("APP_ENV", "development").lower()
SECRET_KEY = os.environ.get("APP_SECRET_KEY")
if APP_ENV == "production" and not SECRET_KEY:
    raise RuntimeError("APP_SECRET_KEY deve ser configurada em produ\u00e7\u00e3o")
SECRET_KEY = SECRET_KEY or secrets.token_hex(32)
INITIAL_ADMIN_PASSWORD = os.environ.get("INITIAL_ADMIN_PASSWORD")
DEBUG = os.environ.get("FLASK_DEBUG", "0") == "1"
DATABASE_PATH = os.environ.get("DATABASE_PATH", "loja.db")
ADMIN_API_KEY = os.environ.get("ADMIN_API_KEY", "")
CORS_ORIGINS = [
    origin.strip()
    for origin in os.environ.get("CORS_ORIGINS", "http://localhost:3000").split(",")
    if origin.strip()
]
