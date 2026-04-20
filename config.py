import os
from dotenv import load_dotenv

load_dotenv()


def _get_env_bool(name, default=False):
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


class Config:
    DEBUG = _get_env_bool("FLASK_DEBUG", False)

    SECRET_KEY = os.getenv("SECRET_KEY")
    if not SECRET_KEY:
        if DEBUG:
            SECRET_KEY = "dev-secret-key-change-me"
        else:
            raise RuntimeError(
                "SECRET_KEY não configurada. Defina a variável de ambiente SECRET_KEY antes de iniciar a aplicação."
            )

    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL") or "sqlite:///controlcash.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SESSION_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"