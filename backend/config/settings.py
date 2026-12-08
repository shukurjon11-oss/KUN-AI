"""Kun AI — Django configuration.

Environment variables are loaded from backend/.env (see .env.example).
"""
import os
from datetime import timedelta
from pathlib import Path

import dj_database_url
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def env(name: str, default=None):
    value = os.getenv(name)
    return value if value not in (None, "") else default


def env_bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def env_list(name: str, default=""):
    raw = os.getenv(name, default) or ""
    return [item.strip() for item in raw.split(",") if item.strip()]


SECRET_KEY = env("DJANGO_SECRET_KEY", "dev-only-insecure-secret-key-change-me")
DEBUG = env_bool("DJANGO_DEBUG", True)
ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,testserver")

# ---------------------------------------------------------------------------
# Applications
# ---------------------------------------------------------------------------
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # third party
    "rest_framework",
    "corsheaders",
    "django_filters",
    # Kun AI
    "common",
    "accounts",
    "nutrition",
    "meals",
    "workouts",
    "hydration",
    "sleep",
    "reports",
    "subscriptions",
    "notifications",
    "ai_assistant",
    "telegram_bot",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ]
        },
    }
]

# ---------------------------------------------------------------------------
# Database — PostgreSQL through DATABASE_URL, SQLite fallback for local dev.
# Example: postgres://kunai:secret@localhost:5432/kunai
# ---------------------------------------------------------------------------
DATABASE_URL = env("DATABASE_URL")
if DATABASE_URL:
    DATABASES = {
        "default": dj_database_url.parse(
            DATABASE_URL, conn_max_age=600, conn_health_checks=True
        )
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

AUTH_USER_MODEL = "accounts.User"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "uz"
TIME_ZONE = "Asia/Tashkent"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Frontend (Vite) build — Docker image ichida bu papkaga ko‘chiriladi:
#   frontend/dist  →  backend/static/app
# WhiteNoise uni sayt ildizidan (/assets/*, /index.html) uzatadi.
FRONTEND_DIST = BASE_DIR / "static" / "app"
if FRONTEND_DIST.exists():
    WHITENOISE_ROOT = FRONTEND_DIST
    WHITENOISE_MAX_AGE = 60 * 60 * 24 * 30

FILE_UPLOAD_MAX_MEMORY_SIZE = 8 * 1024 * 1024
DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024

# ---------------------------------------------------------------------------
# DRF
# ---------------------------------------------------------------------------
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": ("rest_framework.permissions.IsAuthenticated",),
    "DEFAULT_FILTER_BACKENDS": ("django_filters.rest_framework.DjangoFilterBackend",),
    "DEFAULT_PAGINATION_CLASS": "common.pagination.StandardPagination",
    "PAGE_SIZE": 50,
    "EXCEPTION_HANDLER": "common.exceptions.api_exception_handler",
    "DEFAULT_THROTTLE_CLASSES": (
        "rest_framework.throttling.ScopedRateThrottle",
        "rest_framework.throttling.AnonRateThrottle",
    ),
    "DEFAULT_THROTTLE_RATES": {
        "anon": "60/min",
        "user": "600/hour",
        "auth": "30/min",
        "analyze": "20/hour",
        "chat": "20/min",
    },
    "DATETIME_FORMAT": "%Y-%m-%dT%H:%M:%S%z",
}

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(hours=12),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=30),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": False,
    "UPDATE_LAST_LOGIN": True,
    "SIGNING_KEY": SECRET_KEY,
}

# ---------------------------------------------------------------------------
# CORS (Vite dev server + Telegram Mini App)
# ---------------------------------------------------------------------------
CORS_ALLOWED_ORIGINS = env_list(
    "CORS_ALLOWED_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173",
)
CORS_ALLOW_CREDENTIALS = True
CSRF_TRUSTED_ORIGINS = env_list(
    "CSRF_TRUSTED_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173,http://localhost:8000",
)

# ---------------------------------------------------------------------------
# Railway — RAILWAY_PUBLIC_DOMAIN avtomatik beriladi, domenni qo‘lda yozish
# shart emas. HTTPS manzil CORS/CSRF ro‘yxatlariga qo‘shiladi.
# ---------------------------------------------------------------------------
PUBLIC_DOMAIN = env("RAILWAY_PUBLIC_DOMAIN")
if PUBLIC_DOMAIN:
    if PUBLIC_DOMAIN not in ALLOWED_HOSTS:
        ALLOWED_HOSTS.append(PUBLIC_DOMAIN)
    public_origin = f"https://{PUBLIC_DOMAIN}"
    if public_origin not in CSRF_TRUSTED_ORIGINS:
        CSRF_TRUSTED_ORIGINS.append(public_origin)
    if public_origin not in CORS_ALLOWED_ORIGINS:
        CORS_ALLOWED_ORIGINS.append(public_origin)

# ---------------------------------------------------------------------------
# Telegram
# ---------------------------------------------------------------------------
TELEGRAM_BOT_TOKEN = env("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_BOT_USERNAME = env("TELEGRAM_BOT_USERNAME", "").lstrip("@")
TELEGRAM_MINI_APP_URL = env("TELEGRAM_MINI_APP_URL", "http://localhost:5173")
TELEGRAM_WEBHOOK_SECRET = env("TELEGRAM_WEBHOOK_SECRET", "")
TELEGRAM_AUTH_MAX_AGE_SECONDS = int(env("TELEGRAM_AUTH_MAX_AGE_SECONDS", "86400"))
TELEGRAM_ADMIN_CHAT_ID = env("TELEGRAM_ADMIN_CHAT_ID", "")

# ---------------------------------------------------------------------------
# AI (OpenAI-compatible provider, swappable via env)
# ---------------------------------------------------------------------------
AI_API_KEY = env("AI_API_KEY", "")
AI_BASE_URL = env("AI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
AI_VISION_MODEL = env("AI_VISION_MODEL", "gpt-4o-mini")
AI_CHAT_MODEL = env("AI_CHAT_MODEL", "gpt-4o-mini")
AI_TIMEOUT_SECONDS = int(env("AI_TIMEOUT_SECONDS", "45"))
AI_MAX_IMAGE_MB = int(env("AI_MAX_IMAGE_MB", "6"))
AI_PROVIDER = env("AI_PROVIDER", "openai-compatible")

# ---------------------------------------------------------------------------
# Subscriptions / payments
# ---------------------------------------------------------------------------
ALLOW_DEV_LOGIN = env_bool("ALLOW_DEV_LOGIN", DEBUG)
ALLOW_TEST_PAYMENTS = env_bool("ALLOW_TEST_PAYMENTS", DEBUG)
PAYMENT_PROVIDER = env("PAYMENT_PROVIDER", "manual")
CLICK_MERCHANT_ID = env("CLICK_MERCHANT_ID", "")
CLICK_SERVICE_ID = env("CLICK_SERVICE_ID", "")
CLICK_SECRET_KEY = env("CLICK_SECRET_KEY", "")
PAYME_MERCHANT_ID = env("PAYME_MERCHANT_ID", "")
PAYME_SECRET_KEY = env("PAYME_SECRET_KEY", "")

# Eslatmalar dvigateli: scheduler qadam oralig‘i (sekund)
REMINDER_SCHEDULER_INTERVAL = int(env("REMINDER_SCHEDULER_INTERVAL", "60"))

# Business limits (authoritative source: subscriptions.Plan rows)
FREE_DAILY_ANALYSIS_LIMIT = 1
PRO_DAILY_ANALYSIS_LIMIT = 3
PRO_PLUS_DAILY_ANALYSIS_LIMIT = 7

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "kunai-local",
    }
}

# Railway/nginx kabi proksi orqasida HTTPS to‘g‘ri aniqlanishi uchun
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "simple": {"format": "[{levelname}] {asctime} {name}: {message}", "style": "{"}
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "simple"}
    },
    "root": {"handlers": ["console"], "level": "INFO"},
    "loggers": {
        "django.request": {"handlers": ["console"], "level": "ERROR", "propagate": False},
        "kunai": {"handlers": ["console"], "level": "INFO", "propagate": False},
    },
}
