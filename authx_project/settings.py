"""
Django settings for authx_project.

This project has TWO modes controlled by env var SECURITY_MODE:
  - SECURITY_MODE=vulnerable  (default) -> intentionally insecure (v1)
  - SECURITY_MODE=fixed                 -> hardened version (v2)

The toggling happens at the bottom of this file. Code paths in views
also check `settings.SECURITY_MODE` to alter behavior at runtime.
"""

from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# ----------------------------------------------------------------------
# Mode toggle: 'vulnerable' (default) | 'fixed'
# ----------------------------------------------------------------------
SECURITY_MODE = os.getenv('SECURITY_MODE', 'vulnerable').lower()

SECRET_KEY = os.getenv('SECRET_KEY', 'insecure-dev-key-change-me')
DEBUG = os.getenv('DEBUG', 'True') == 'True'
ALLOWED_HOSTS = ['*']  # Lab only

# ----------------------------------------------------------------------
# Applications
# ----------------------------------------------------------------------
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'accounts',
    'tickets',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'authx_project.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'accounts.context_processors.security_mode',
            ],
        },
    },
]

WSGI_APPLICATION = 'authx_project.wsgi.application'

# ----------------------------------------------------------------------
# Database (PostgreSQL)
# ----------------------------------------------------------------------
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME':     os.getenv('DB_NAME', 'authx_db'),
        'USER':     os.getenv('DB_USER', 'authx_user'),
        'PASSWORD': os.getenv('DB_PASSWORD', 'authx_password'),
        'HOST':     os.getenv('DB_HOST', 'localhost'),
        'PORT':     os.getenv('DB_PORT', '5432'),
    }
}

AUTH_USER_MODEL = 'accounts.User'

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Europe/Bucharest'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

LOGIN_URL = '/accounts/login/'
LOGIN_REDIRECT_URL = '/tickets/'
LOGOUT_REDIRECT_URL = '/accounts/login/'

# ----------------------------------------------------------------------
# Logging - audit trail (used by both modes, but used more in fixed)
# ----------------------------------------------------------------------
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '[{asctime}] {levelname} {name} :: {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file_audit': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': BASE_DIR / 'audit.log',
            'formatter': 'verbose',
        },
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'authx.audit': {
            'handlers': ['file_audit', 'console'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}

# ======================================================================
# MODE-SPECIFIC SETTINGS
# ======================================================================

if SECURITY_MODE == 'fixed':
    # ---------------- v2: HARDENED ----------------
    # Strong password hashing: Argon2 first
    PASSWORD_HASHERS = [
        'django.contrib.auth.hashers.Argon2PasswordHasher',
        'django.contrib.auth.hashers.PBKDF2PasswordHasher',
        'django.contrib.auth.hashers.BCryptSHA256PasswordHasher',
    ]
    # Strong password validators
    AUTH_PASSWORD_VALIDATORS = [
        {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
         'OPTIONS': {'min_length': 12}},
        {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
        {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
        {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    ]
    # Cookie / session hardening
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    SESSION_COOKIE_AGE = 60 * 30          # 30 minutes
    SESSION_EXPIRE_AT_BROWSER_CLOSE = True
    CSRF_COOKIE_HTTPONLY = True
    CSRF_COOKIE_SAMESITE = 'Lax'
    # SECURE flag would also be True in production-with-HTTPS:
    # SESSION_COOKIE_SECURE = True
    # CSRF_COOKIE_SECURE   = True
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    X_FRAME_OPTIONS = 'DENY'
    # Brute-force protection: django-axes
    INSTALLED_APPS += ['axes']
    MIDDLEWARE += ['axes.middleware.AxesMiddleware']
    AUTHENTICATION_BACKENDS = [
        'axes.backends.AxesStandaloneBackend',
        'django.contrib.auth.backends.ModelBackend',
    ]
    AXES_FAILURE_LIMIT = 5
    AXES_COOLOFF_TIME = 0.25  # 15 minutes
    AXES_LOCKOUT_PARAMETERS = [['username', 'ip_address']]
    AXES_RESET_ON_SUCCESS = True
    # Password reset hardening
    PASSWORD_RESET_TIMEOUT = 60 * 15  # 15 minutes
else:
    # ---------------- v1: VULNERABLE ----------------
    # Weak hashing: unsalted MD5 (deliberately bad)
    PASSWORD_HASHERS = [
        'django.contrib.auth.hashers.UnsaltedMD5PasswordHasher',
    ]
    # No password validators -> trivial passwords allowed
    AUTH_PASSWORD_VALIDATORS = []
    # No cookie hardening - default insecure-ish settings
    SESSION_COOKIE_HTTPONLY = False     # vulnerable: JS can read it
    SESSION_COOKIE_SAMESITE = None
    SESSION_COOKIE_AGE = 60 * 60 * 24 * 30   # 30 days - way too long
    SESSION_EXPIRE_AT_BROWSER_CLOSE = False
    CSRF_COOKIE_HTTPONLY = False
    # No rate limiting - django-axes not installed
