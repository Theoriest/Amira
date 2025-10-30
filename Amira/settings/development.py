"""
Development settings for Amira project.

This environment uses SQLite3 for simplicity and has DEBUG enabled.
"""

from .base import *  # noqa

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = ['localhost', '127.0.0.1', '192.168.1.*', 'web', 'db', '0.0.0.0']

# Database - PostgreSQL for Docker, SQLite for local development
if os.getenv('DB_ENGINE') == 'django.db.backends.postgresql':
    # Docker PostgreSQL configuration
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': os.getenv('DB_NAME', 'amira_dev'),
            'USER': os.getenv('DB_USER', 'amira'),
            'PASSWORD': os.getenv('DB_PASSWORD', 'amira_dev_password'),
            'HOST': os.getenv('DB_HOST', 'db'),
            'PORT': os.getenv('DB_PORT', '5432'),
        }
    }
else:
    # SQLite for local development
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }

# Email Backend - Console for development
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# Cache - Simple in-memory cache for development
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'unique-snowflake',
    }
}

# Security settings relaxed for development
SECURE_SSL_REDIRECT = False
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
CSRF_TRUSTED_ORIGINS = []

# CORS settings
CORS_ALLOW_ALL_ORIGINS = True

# Disable security middleware for development
SECURE_HSTS_SECONDS = 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = False
SECURE_HSTS_PRELOAD = False

# Enhanced logging for development
LOGGING['handlers']['file']['level'] = 'DEBUG'
LOGGING['loggers']['django']['level'] = 'DEBUG'
LOGGING['loggers']['user']['level'] = 'DEBUG'
LOGGING['loggers']['Articles']['level'] = 'DEBUG'

# Celery (optional for development)
CELERY_ALWAYS_EAGER = True
CELERY_EAGER_PROPAGATES = True

# Static/Media files
STATICFILES_STORAGE = 'django.contrib.staticfiles.storage.StaticFilesStorage'
