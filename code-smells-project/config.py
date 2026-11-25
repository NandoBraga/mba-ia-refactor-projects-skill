import os


SECRET_KEY = os.environ.get("APP_SECRET_KEY")
DEBUG = os.environ.get("FLASK_DEBUG", "0") == "1"
DATABASE_PATH = os.environ.get("DATABASE_PATH", "loja.db")
ADMIN_API_KEY = os.environ.get("ADMIN_API_KEY", "")
CORS_ORIGINS = [
    origin.strip()
    for origin in os.environ.get("CORS_ORIGINS", "http://localhost:3000").split(",")
    if origin.strip()
]
