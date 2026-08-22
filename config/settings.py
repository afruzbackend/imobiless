"""
Django settings for iMobile.uz
"""

from pathlib import Path
import os
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / '.env')


def env(key, default=None):
    return os.environ.get(key, default)


def env_bool(key, default=False):
    val = os.environ.get(key)
    if val is None:
        return default
    return val.lower() in ('1', 'true', 'yes', 'on')


DEBUG = env_bool('DEBUG', True)

_secret = env('SECRET_KEY')
if not _secret:
    if DEBUG:
        from django.core.management.utils import get_random_secret_key
        _secret = get_random_secret_key()
        import warnings
        warnings.warn(
            'SECRET_KEY .env faylida topilmadi — vaqtinchalik kalit ishlatilmoqda. '
            'Production uchun .env ga SECRET_KEY qo\'shing!',
            stacklevel=1,
        )
    else:
        raise RuntimeError(
            'SECRET_KEY .env faylida ko\'rsatilmagan! '
            'Production rejimida SECRET_KEY majburiy. '
            'Yarating: python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"'
        )
SECRET_KEY = _secret

ALLOWED_HOSTS = [h.strip() for h in env('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',') if h.strip()]

CSRF_TRUSTED_ORIGINS = [o.strip() for o in env('CSRF_TRUSTED_ORIGINS', '').split(',') if o.strip()]


# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.humanize',
    'django.contrib.sitemaps',
    'django.contrib.sites',

    # third party
    'rest_framework',

    # local
    'apps.accounts',
    'apps.catalog',
    'apps.cart',
    'apps.orders',
    'apps.pages',
    'apps.dashboard',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.locale.LocaleMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'apps.cart.middleware.CartMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'apps.catalog.context_processors.catalog_globals',
                'apps.cart.context_processors.cart',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'


# Database
if env('DB_ENGINE') == 'postgresql':
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': env('DB_NAME', 'imobile'),
            'USER': env('DB_USER', 'postgres'),
            'PASSWORD': env('DB_PASSWORD', ''),
            'HOST': env('DB_HOST', '127.0.0.1'),
            'PORT': env('DB_PORT', '5432'),
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }


AUTH_USER_MODEL = 'accounts.User'

AUTHENTICATION_BACKENDS = [
    'django.contrib.auth.backends.ModelBackend',
]

LOGIN_URL = 'accounts:login'
LOGIN_REDIRECT_URL = 'pages:home'
LOGOUT_REDIRECT_URL = 'pages:home'


# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
     'OPTIONS': {'min_length': 6}},
    {'NAME': 'apps.accounts.validators.StrongPasswordValidator'},
]


# Internationalization
LANGUAGE_CODE = 'uz'
TIME_ZONE = 'Asia/Tashkent'
USE_I18N = True
USE_TZ = True


# Static & media
STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

STORAGES = {
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage'},
}

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# Email — dev: prints verification codes to the console.
# To enable real Gmail sending, set EMAIL_HOST_USER + EMAIL_HOST_PASSWORD (Gmail App Password) in .env
if env('EMAIL_HOST_USER') and env('EMAIL_HOST_PASSWORD'):
    EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
    EMAIL_HOST = env('EMAIL_HOST', 'smtp.gmail.com')
    EMAIL_PORT = int(env('EMAIL_PORT', '587'))
    EMAIL_USE_TLS = env_bool('EMAIL_USE_TLS', True)
    EMAIL_HOST_USER = env('EMAIL_HOST_USER')
    EMAIL_HOST_PASSWORD = env('EMAIL_HOST_PASSWORD')
    DEFAULT_FROM_EMAIL = env('DEFAULT_FROM_EMAIL', f'iMobile <{EMAIL_HOST_USER}>')
else:
    EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
    DEFAULT_FROM_EMAIL = 'iMobile <no-reply@imobile.uz>'


REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.AllowAny',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
}


# Payment (demo / mock mode). Switch to real Payme/Click later.
PAYMENT_MODE = env('PAYMENT_MODE', 'demo')


# ───── Telegram bot (yangi buyurtmalar haqida adminga xabar) ─────
# @BotFather'dan token oling, /start bosgach, chat_id'ni oling.
# Token faqat .env orqali beriladi — kodda saqlanmaydi.
TELEGRAM_BOT_TOKEN = env('TELEGRAM_BOT_TOKEN', '')
TELEGRAM_CHAT_ID = env('TELEGRAM_CHAT_ID', '')


# ───── Rasm foni (rembg) ─────
# Mahsulot rasmi yuklanganda orqa fon avtomatik olib tashlanadi.
# O'chirish uchun .env ga: REMBG_ENABLED=False
REMBG_ENABLED = env_bool('REMBG_ENABLED', True)
REMBG_MAX_SIDE = int(env('REMBG_MAX_SIDE', '1600'))  # ishlovdan oldin kichraytirish (px)
REMBG_MODEL_PATH = env('REMBG_MODEL_PATH', str(BASE_DIR / 'models' / 'u2net.onnx'))


# Do'kon ma'lumotlari — sayt bo'ylab {{ store }} orqali ishlatiladi
# (apps/catalog/context_processors.py). Kontakt o'zgarsa faqat shu yer tahrirlanadi.
_IM_MAP = 'https://yandex.uz/maps/org/imobile_c1/108209047738/?ll=69.293032%2C41.309146&z=16'

STORE = {
    'name': 'iMobile',
    'short_name': 'iMobile',
    'tagline': "16 yildan ortiq tajriba · Rasmiy kafolat",
    'domain': 'imobile.uz',
    'address': "Toshkent, Buyuk Ipak Yo'li 53 (C1 Ecorn)",
    # TODO: mijozdan raqam olingach shu ikki maydonni almashtiring
    'phones': [
        '+998 90 000-00-00',
    ],
    'phone_labels': {
        '+998 90 000-00-00': 'Savdo bo\'limi',
    },
    'work_hours': "Har kuni 10:00 — 22:00",
    'instagram': 'https://www.instagram.com/imobile.uz/',
    'instagram_handle': '@imobile.uz',
    'telegram': 'https://t.me/imobiletg',           # kanal
    'telegram_manager': 'https://t.me/ziyod_1',     # menejer
    'taplink': 'https://taplink.cc/imobile.uzc1',
    'map': _IM_MAP,
    'lat': 41.309146,
    'lng': 69.293032,
    'features': ['Trade-in', 'Rasmiy kafolat', "Ro'yxatdan o'tgan IMEI",
                 "Toshkent bo'ylab yetkazib berish"],
    'branches': [
        {
            'city': 'Toshkent',
            'name': 'iMobile — C1 Ecorn',
            'address': "Buyuk Ipak Yo'li 53, C1 Ecorn savdo markazi",
            'lat': 41.309146, 'lng': 69.293032,
            'map': _IM_MAP,
        },
    ],
}

MESSAGE_STORAGE = 'django.contrib.messages.storage.session.SessionStorage'
SITE_ID = 1


# ───── Security hardening (production) ─────
if not DEBUG:
    SECURE_SSL_REDIRECT = True
    SECURE_HSTS_SECONDS = 31536000       # 1 yil
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    CSRF_COOKIE_HTTPONLY = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    CSRF_COOKIE_SAMESITE = 'Lax'
    X_FRAME_OPTIONS = 'DENY'
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin'

# Session timeout — 2 soat
SESSION_COOKIE_AGE = 7200
SESSION_SAVE_EVERY_REQUEST = True

# ───── Rate limiting / brute-force himoyasi ─────
# EmailCode uchun: IP boshiga 1 daqiqada max urinishlar
EMAIL_CODE_MAX_ATTEMPTS = int(env('EMAIL_CODE_MAX_ATTEMPTS', '5'))
EMAIL_CODE_COOLDOWN_SECONDS = int(env('EMAIL_CODE_COOLDOWN_SECONDS', '60'))
# Login uchun: IP boshiga max urinishlar (vaqt oynasi ichida)
LOGIN_MAX_ATTEMPTS = int(env('LOGIN_MAX_ATTEMPTS', '5'))
LOGIN_COOLDOWN_SECONDS = int(env('LOGIN_COOLDOWN_SECONDS', '300'))


SKETCHFAB_API_TOKEN = env("a0c2760ae9d74ff09881a6344cda2af1")