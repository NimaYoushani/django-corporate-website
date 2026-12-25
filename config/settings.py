"""تنظیمات Django وب‌سایت سازگار صنعت کاسپین.

همهٔ مقادیر حساس و وابسته به هاست از فایل ``.env`` کنار ``manage.py`` (یا از متغیرهای
محیطی) خوانده می‌شوند؛ نمونهٔ آن در ``.env.example`` است. این فایل را ویرایش نکنید.
"""
import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

from apps.core.utils.envfile import load_env_file

BASE_DIR = Path(__file__).resolve().parent.parent

# فایل .env (در صورت وجود) خوانده می‌شود؛ متغیرهای محیطی واقعی اولویت دارند.
load_env_file(BASE_DIR / ".env")


def env(name, default=None):
    value = os.environ.get(name)
    return default if value is None or value == "" else value


def env_bool(name, default=False):
    value = os.environ.get(name)
    if value is None or value == "":
        return default
    return value.strip().lower() in ("1", "true", "yes", "on")


def env_int(name, default=0):
    try:
        return int(os.environ.get(name, default))
    except (TypeError, ValueError):
        return default


def env_list(name, default=""):
    return [item.strip() for item in str(env(name, default)).split(",") if item.strip()]


# ---------------------------------------------------------------------------
# هستهٔ امنیتی
# ---------------------------------------------------------------------------
DEBUG = env_bool("DJANGO_DEBUG", False)

SECRET_KEY = env("DJANGO_SECRET_KEY")
if not SECRET_KEY:
    if DEBUG:
        SECRET_KEY = "dev-only-insecure-key-do-not-use-in-production"
    else:
        raise ImproperlyConfigured(
            "DJANGO_SECRET_KEY تنظیم نشده است. فایل .env.example را به .env کپی کنید و "
            "یک مقدار تصادفی بلند برای DJANGO_SECRET_KEY بگذارید."
        )

ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "sscaspian.com,www.sscaspian.com")
if DEBUG:
    ALLOWED_HOSTS += ["localhost", "127.0.0.1", "[::1]"]

# نشانی کامل سایت (بدون / پایانی)؛ برای canonical، sitemap و Open Graph
SITE_URL = str(env("SITE_URL", "http://127.0.0.1:8000" if DEBUG else "https://sscaspian.com")).rstrip("/")

_local_hosts = ("localhost", "127.0.0.1", "[::1]")
CSRF_TRUSTED_ORIGINS = env_list("DJANGO_CSRF_TRUSTED_ORIGINS", "")
if not CSRF_TRUSTED_ORIGINS:
    CSRF_TRUSTED_ORIGINS = [
        "https://%s" % host
        for host in ALLOWED_HOSTS
        if host and host != "*" and not host.startswith(".") and host not in _local_hosts
    ]
    if SITE_URL.startswith("https://") and SITE_URL not in CSRF_TRUSTED_ORIGINS:
        CSRF_TRUSTED_ORIGINS.append(SITE_URL)

# آدرس پنل مدیریت؛ برای امنیت بیشتر می‌توان آن را تغییر داد (مثلاً: panel-x7/ ) و حتماً با / تمام شود.
ADMIN_URL = str(env("DJANGO_ADMIN_URL", "admin/")).lstrip("/")
if not ADMIN_URL.endswith("/"):
    ADMIN_URL += "/"

# ---------------------------------------------------------------------------
# برنامه‌ها
# ---------------------------------------------------------------------------
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sitemaps",
    "apps.core.apps.CoreConfig",
    "apps.services.apps.ServicesConfig",
    "apps.projects.apps.ProjectsConfig",
    "apps.partners.apps.PartnersConfig",
    "apps.certificates.apps.CertificatesConfig",
    "apps.contact.apps.ContactConfig",
]

try:  # WhiteNoise اختیاری است؛ اگر نصب نباشد، فایل‌های static باید توسط وب‌سرور سرو شوند.
    import whitenoise  # noqa: F401

    HAS_WHITENOISE = True
except ImportError:
    HAS_WHITENOISE = False

MIDDLEWARE = ["django.middleware.security.SecurityMiddleware"]
if HAS_WHITENOISE and not DEBUG:
    MIDDLEWARE.append("whitenoise.middleware.WhiteNoiseMiddleware")
MIDDLEWARE += [
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "apps.core.context_processors.site",
            ],
        },
    },
]

# ---------------------------------------------------------------------------
# پایگاه داده (SQLite به‌صورت پیش‌فرض؛ برای MySQL/MariaDB مقدار DB_ENGINE=mysql)
# ---------------------------------------------------------------------------
DB_ENGINE = str(env("DB_ENGINE", "sqlite")).lower()
if DB_ENGINE in ("mysql", "mariadb"):
    if not env("DB_NAME") or not env("DB_USER"):
        raise ImproperlyConfigured("برای MySQL مقادیر DB_NAME و DB_USER (و DB_PASSWORD) را در .env تنظیم کنید.")
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.mysql",
            "NAME": env("DB_NAME"),
            "USER": env("DB_USER"),
            "PASSWORD": env("DB_PASSWORD", ""),
            "HOST": env("DB_HOST", "localhost"),
            "PORT": env("DB_PORT", "3306"),
            "OPTIONS": {
                "charset": "utf8mb4",
                "init_command": "SET sql_mode='STRICT_TRANS_TABLES'",
            },
        }
    }
elif DB_ENGINE == "sqlite":
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": str(env("SQLITE_PATH", str(BASE_DIR / "db.sqlite3"))),
        }
    }
else:
    raise ImproperlyConfigured("DB_ENGINE باید sqlite یا mysql باشد.")

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 10}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# ---------------------------------------------------------------------------
# زبان و زمان
# ---------------------------------------------------------------------------
LANGUAGE_CODE = "fa"
TIME_ZONE = "Asia/Tehran"
USE_I18N = True
USE_TZ = True

# ---------------------------------------------------------------------------
# فایل‌های static و media
# ---------------------------------------------------------------------------
STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = Path(env("STATIC_ROOT", str(BASE_DIR / "staticfiles")))

MEDIA_URL = "/media/"
MEDIA_ROOT = Path(env("MEDIA_ROOT", str(BASE_DIR / "media")))
# اگر وب‌سرور (Apache) خودش پوشهٔ media را سرو می‌کند می‌توانید این گزینه را False کنید.
SERVE_MEDIA = env_bool("DJANGO_SERVE_MEDIA", True)

STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": (
            "whitenoise.storage.CompressedStaticFilesStorage"
            if HAS_WHITENOISE
            else "django.contrib.staticfiles.storage.StaticFilesStorage"
        )
    },
}

FILE_UPLOAD_PERMISSIONS = 0o644
FILE_UPLOAD_DIRECTORY_PERMISSIONS = 0o755

# ---------------------------------------------------------------------------
# HTTPS و امنیت (متناسب با هاست؛ با متغیرهای .env قابل تنظیم است)
# ---------------------------------------------------------------------------
HTTPS_ENABLED = env_bool("DJANGO_HTTPS", not DEBUG)
if HTTPS_ENABLED:
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
SECURE_SSL_REDIRECT = env_bool("DJANGO_SSL_REDIRECT", False)
SECURE_HSTS_SECONDS = env_int("DJANGO_HSTS_SECONDS", 0)
SECURE_HSTS_INCLUDE_SUBDOMAINS = False
SECURE_REFERRER_POLICY = "same-origin"
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"
if env_bool("DJANGO_TRUST_PROXY_SSL", False):
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# برای محیط آزمایشی: موتورهای جست‌وجو را مسدود می‌کند (روی سایت نهایی False باشد).
BLOCK_ROBOTS = env_bool("DJANGO_BLOCK_ROBOTS", False)

# ---------------------------------------------------------------------------
# کش (برای محدودکردن نرخ ارسال فرم تماس؛ فایل‌محور تا بین پردازه‌های Passenger مشترک باشد)
# ---------------------------------------------------------------------------
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.filebased.FileBasedCache",
        "LOCATION": str(env("CACHE_DIR", str(BASE_DIR / "cache"))),
        "TIMEOUT": 3600,
    }
}

# ---------------------------------------------------------------------------
# ایمیل (فقط در صورت تنظیم EMAIL_HOST فعال می‌شود)
# ---------------------------------------------------------------------------
EMAIL_HOST = env("EMAIL_HOST", "")
EMAIL_PORT = env_int("EMAIL_PORT", 587)
EMAIL_HOST_USER = env("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_SSL = env_bool("EMAIL_USE_SSL", False)
EMAIL_USE_TLS = env_bool("EMAIL_USE_TLS", True) and not EMAIL_USE_SSL
EMAIL_TIMEOUT = 10
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", "no-reply@sscaspian.com")
SERVER_EMAIL = DEFAULT_FROM_EMAIL
CONTACT_EMAIL_ENABLED = bool(EMAIL_HOST)
CONTACT_NOTIFY_EMAIL = env("CONTACT_NOTIFY_EMAIL", "")
EMAIL_BACKEND = (
    "django.core.mail.backends.smtp.EmailBackend"
    if CONTACT_EMAIL_ENABLED
    else "django.core.mail.backends.console.EmailBackend"
)

# ---------------------------------------------------------------------------
# لاگ: روی کنسول (لاگ Passenger) و فایل logs/django.log
# ---------------------------------------------------------------------------
LOG_DIR = BASE_DIR / "logs"
_log_handlers = {"console": {"class": "logging.StreamHandler", "formatter": "simple"}}
_active_handlers = ["console"]
try:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    _log_handlers["file"] = {
        "class": "logging.handlers.RotatingFileHandler",
        "filename": str(LOG_DIR / "django.log"),
        "maxBytes": 2 * 1024 * 1024,
        "backupCount": 3,
        "encoding": "utf-8",
        "delay": True,
        "formatter": "verbose",
    }
    _active_handlers.append("file")
except OSError:
    pass

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "simple": {"format": "%(levelname)s %(name)s: %(message)s"},
        "verbose": {"format": "%(asctime)s %(levelname)s %(name)s: %(message)s"},
    },
    "handlers": _log_handlers,
    "loggers": {
        "django": {"handlers": _active_handlers, "level": "WARNING", "propagate": False},
        "apps": {"handlers": _active_handlers, "level": "INFO", "propagate": False},
    },
}
