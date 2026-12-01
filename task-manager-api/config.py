import os


DATABASE_URI = os.environ.get("DATABASE_URI", "sqlite:///tasks.db")
APP_ENV = os.environ.get("APP_ENV", "development").lower()
SECRET_KEY = os.environ.get("APP_SECRET_KEY")
if APP_ENV == "production" and not SECRET_KEY:
    raise RuntimeError("APP_SECRET_KEY deve ser configurada em produção")
SECRET_KEY = SECRET_KEY or os.urandom(32).hex()
DEBUG = os.environ.get("FLASK_DEBUG", "0") == "1"
CORS_ORIGINS = [origin.strip() for origin in os.environ.get("CORS_ORIGINS", "").split(",") if origin.strip()]
