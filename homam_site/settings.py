"""
Django settings for the Homam & Pooja Services website.
Secrets (DB password, Cashfree keys) are read from the .env file. SMTP is set in the admin panel.
"""
import os
from pathlib import Path

import pymysql
from dotenv import load_dotenv

# PyMySQL stands in for mysqlclient (no C compiler needed on Windows).
pymysql.version_info = (2, 2, 1, "final", 0)
pymysql.install_as_MySQLdb()

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def env_bool(name, default=False):
    return os.getenv(name, str(default)).strip().lower() in ("1", "true", "yes", "on")


SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "django-insecure-change-me")
DEBUG = env_bool("DJANGO_DEBUG", True)
ALLOWED_HOSTS = [h.strip() for h in os.getenv("DJANGO_ALLOWED_HOSTS", "127.0.0.1,localhost").split(",") if h.strip()]
CSRF_TRUSTED_ORIGINS = [o.strip() for o in os.getenv("DJANGO_CSRF_TRUSTED_ORIGINS", "").split(",") if o.strip()]
# Render (and most hosts) end HTTPS before Django: trust their header so links and Cashfree use https
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
# Live / Render (DEBUG off): cookies only over https, http → https, and browsers told to use https only.
# HSTS starts at 1 day; raise DJANGO_HSTS_SECONDS (e.g. 31536000) once the real domain runs fine on https.
if not DEBUG:
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_SSL_REDIRECT = env_bool("DJANGO_SSL_REDIRECT", True)
    SECURE_HSTS_SECONDS = int(os.getenv("DJANGO_HSTS_SECONDS", "86400"))

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",
    "core.apps.CoreConfig",
    "services.apps.ServicesConfig",
    "bookings.apps.BookingsConfig",
    "blog.apps.BlogConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",   # serves /static/ on Render
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "core.middleware.OldAddressRedirectMiddleware",   # old shastrigal.net links → new pages (301)
    "core.middleware.SeoHeadMiddleware",   # canonical, share preview tags; noindex on the Render test copy
]

ROOT_URLCONF = "homam_site.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "core.context_processors.site_context",
            ],
        },
    },
]

WSGI_APPLICATION = "homam_site.wsgi.application"

# DATABASE_URL set (Render → Neon PostgreSQL) → use it. Not set (your computer) → the MySQL settings below.
DATABASE_URL = os.getenv("DATABASE_URL", "").strip()

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": os.getenv("DB_NAME", "homam_db"),
        "USER": os.getenv("DB_USER", "root"),
        "PASSWORD": os.getenv("DB_PASSWORD", ""),
        "HOST": os.getenv("DB_HOST", "127.0.0.1"),
        "PORT": os.getenv("DB_PORT", "3306"),
        "OPTIONS": {
            "charset": "utf8mb4",
            "init_command": "SET sql_mode='STRICT_TRANS_TABLES'",
        },
    }
}
if DATABASE_URL:
    import dj_database_url
    DATABASES["default"] = dj_database_url.parse(DATABASE_URL, conn_max_age=300, conn_health_checks=True)

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-in"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
# Files Google needs at the site root: /robots.txt, /sitemap.xml and the Search Console verification file.
# Everything in root_files/ is served at / by WhiteNoise (replace the files there to update them).
WHITENOISE_ROOT = BASE_DIR / "root_files"
# Serve uploaded images (/media/) from Django itself when DEBUG is off – for the Render test site,
# where the media folder is deployed with the code. (A big live site would use cloud storage instead.)
SERVE_MEDIA = env_bool("SERVE_MEDIA", False)

# All uploaded images and videos live in /media
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"
DATA_UPLOAD_MAX_MEMORY_SIZE = 50 * 1024 * 1024
FILE_UPLOAD_MAX_MEMORY_SIZE = 50 * 1024 * 1024

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ---------- Email ----------
# SMTP server, login and password are set in the admin panel (Website Settings → Email (SMTP) Settings).
# This backend is only the fallback for anything that sends mail without those settings.
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
EMAIL_TO_CONSOLE = env_bool("EMAIL_TO_CONSOLE", False)   # True = never send real mails (testing)
# Render only: set BREVO_API_KEY in Render → Environment and all emails go through Brevo's API (Render blocks
# SMTP ports). Leave it out of the local .env – locally the admin panel's SMTP settings are used.
BREVO_API_KEY = os.getenv("BREVO_API_KEY", "")
SITE_URL = os.getenv("SITE_URL", "")   # optional; on Render RENDER_EXTERNAL_URL is used for the email logo

# ---------- Cashfree ----------
# App ID starting with "TEST" = sandbox (no real money); live keys = production. Webhooks are signed with the secret key.
CASHFREE_APP_ID = os.getenv("CASHFREE_APP_ID", "")
CASHFREE_SECRET_KEY = os.getenv("CASHFREE_SECRET_KEY", "")
# full web address of the live site, e.g. https://www.shastrigal.net – used in emails sent by the webhook
SITE_URL = os.getenv("SITE_URL", "")
PAYMENT_CURRENCY = os.getenv("PAYMENT_CURRENCY", "INR")

SESSION_COOKIE_AGE = 60 * 60 * 24 * 14  # cart lasts two weeks
X_FRAME_OPTIONS = "SAMEORIGIN"
