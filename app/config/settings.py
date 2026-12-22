import os
from pathlib import Path

import django.core.exceptions

BASE_DIR = Path(__file__).resolve().parent.parent

_collectstatic = os.environ.get("APP_COLLECTSTATIC") == "1"


def _get_env(name: str) -> str:
    if _collectstatic:
        return "collectstatic-dummy"
    value = os.environ.get(name)
    if value is None:
        filename = os.environ.get(f"{name}_FILE")
        if filename is None:
            raise django.core.exceptions.ImproperlyConfigured(f"{name} is not set")
        try:
            value = Path(filename).read_text().strip()
        except Exception as exc:
            raise django.core.exceptions.ImproperlyConfigured(
                f"Could not read {name}_FILE at {filename}"
            ) from exc
    return value


SECRET_KEY = _get_env("APP_DJANGO_SECRET_KEY")
assert SECRET_KEY is not None

DEBUG = _get_env("APP_DJANGO_DEBUG") == "1"

ALLOWED_HOSTS = []

INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.staticfiles",
    "rest_framework",
    "drf_spectacular",
    "common",
    "users",
    "records",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "users.auth.session_authentication_middleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

if _collectstatic:
    DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": _get_env("APP_DB"),
            "USER": _get_env("APP_DB_USER"),
            "PASSWORD": _get_env("APP_DB_PASSWORD"),
            "HOST": _get_env("APP_DB_HOST"),
            "PORT": _get_env("APP_DB_PORT"),
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

LANGUAGE_CODE = "en-us"

TIME_ZONE = "UTC"

USE_I18N = True

USE_TZ = True

REST_FRAMEWORK = {
    "DEFAULT_RENDERER_CLASSES": [
        "common.renderers.PydanticJSONRenderer",
    ],
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "users.auth.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "EXCEPTION_HANDLER": "common.exceptions.pydantic_exception_handler",
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "UNAUTHENTICATED_USER": "users.auth.AnonymousUser",
}

SPECTACULAR_SETTINGS = {
    "TITLE": "Django Test API",
    "DESCRIPTION": "hello world",
    "VERSION": "0.1.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "SERVE_PERMISSIONS": ["rest_framework.permissions.AllowAny"],
    "SERVE_AUTHENTICATION": None,
}

SESSION_ENGINE = "users.session_backend"
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SECURE = not DEBUG
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_AGE = 14 * 24 * 60 * 60

STATIC_ROOT = BASE_DIR / "static"
STATIC_URL = "static/"
