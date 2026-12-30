
import os
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

# Load private environment variables
load_dotenv(BASE_DIR / ".env")


class Config:
    # Application security
    SECRET_KEY = os.getenv("SECRET_KEY")

    if not SECRET_KEY or len(SECRET_KEY) < 64:
        raise RuntimeError(
            "A valid SECRET_KEY must be configured in the .env file."
        )

      # Database
    MASTER_ADMIN_SETUP_KEY = os.getenv(
        "MASTER_ADMIN_SETUP_KEY"
    )

    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "sqlite:///kinora_dev.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # Session security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = (
        os.getenv("COOKIE_SECURE", "false").lower() == "true"
    )
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=30)

    # CSRF protection
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = 3600

    # Upload limits
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024

    # Email settings
    MAIL_SERVER = os.getenv("MAIL_SERVER", "smtp.gmail.com")
    MAIL_PORT = int(os.getenv("MAIL_PORT", "587"))
    MAIL_USE_TLS = os.getenv("MAIL_USE_TLS", "true").lower() == "true"
    MAIL_USERNAME = os.getenv("MAIL_USERNAME")
    MAIL_PASSWORD = os.getenv("MAIL_PASSWORD")
    MAIL_DEFAULT_SENDER = MAIL_USERNAME
