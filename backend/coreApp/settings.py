# ============================================================
# coreApp/settings.py
# BizTrack — Smart Business Analytics Dashboard
# Author: Derick Francis
# ============================================================

# ------------------------------------------------------------
# SECTION 1: IMPORTS
# What:  Pull in the tools we need before any configuration
# Why:   Path handles cross-platform file paths.
#        decouple reads secrets from .env so they never
#        appear in source code.
# ------------------------------------------------------------

from pathlib import Path
from datetime import timedelta
from decouple import config, Csv


# ------------------------------------------------------------
# SECTION 2: BASE DIRECTORY
# What:  The absolute path to the `backend/` folder.
# Why:   Every other path in this file is built relative to
#        BASE_DIR, so moving the project never breaks paths.
# How:   __file__ = this file (settings.py)
#        .resolve() = make it absolute
#        .parent    = coreApp/  →  .parent again = backend/
# ------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent


# ------------------------------------------------------------
# SECTION 3: SECURITY SETTINGS
# What:  The three most critical security knobs in Django.
# ------------------------------------------------------------

# SECRET_KEY — read from .env, no fallback intentionally.
# If .env is missing, crash loudly rather than run insecurely.
SECRET_KEY = config('SECRET_KEY')

# DEBUG — cast to bool because decouple returns strings.
# "False" as a string is truthy in Python — cast=bool fixes that.
# default=False means: if DEBUG is missing from .env, stay safe.
DEBUG = config('DEBUG', default=False, cast=bool)

# ALLOWED_HOSTS — which domains Django will respond to.
# Csv() splits "localhost,127.0.0.1" into ['localhost', '127.0.0.1'].
# Production: add your Render domain here.
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='localhost,127.0.0.1', cast=Csv())


# ------------------------------------------------------------
# SECTION 4: INSTALLED APPS
# What:  Every Django app that's active in this project.
# Why split into 3 groups: readability + easier debugging.
#        DJANGO_APPS    = Django's own built-in apps
#        THIRD_PARTY    = packages we installed via pip
#        LOCAL_APPS     = apps we wrote ourselves
# ------------------------------------------------------------

DJANGO_APPS = [
    'django.contrib.admin',         # Admin panel at /admin/
    'django.contrib.auth',          # Built-in User model + authentication
    'django.contrib.contenttypes',  # Tracks every model (needed by permissions)
    'django.contrib.sessions',      # Session management
    'django.contrib.messages',      # One-time flash messages
    'django.contrib.staticfiles',   # Serves static files in development
]

THIRD_PARTY_APPS = [
    'rest_framework',                            # Django REST Framework — our API layer
    'rest_framework_simplejwt',                  # JWT access + refresh tokens
    'rest_framework_simplejwt.token_blacklist',  # Invalidate tokens on logout
    'corsheaders',                               # Allow React frontend to call this API
]

LOCAL_APPS = [
    'accounts',    # Custom user model, registration, login
    'expenses',    # Expense tracking with categories
    'dashboard',   # Analytics aggregations
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS


# ------------------------------------------------------------
# SECTION 5: MIDDLEWARE
# What:  A pipeline of hooks — every request passes through
#        these top-to-bottom before reaching a view.
#        Every response passes through bottom-to-top on the way out.
# CRITICAL: CorsMiddleware MUST be first — it needs to handle
#        preflight OPTIONS requests before anything else touches them.
# ------------------------------------------------------------

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',                          # ← MUST be first
    'django.middleware.security.SecurityMiddleware',                  # HTTPS redirect, HSTS headers
    'django.contrib.sessions.middleware.SessionMiddleware',           # Session handling
    'django.middleware.common.CommonMiddleware',                      # URL normalisation, Content-Length
    'django.middleware.csrf.CsrfViewMiddleware',                      # CSRF token validation
    'django.contrib.auth.middleware.AuthenticationMiddleware',        # Populates request.user
    'django.contrib.messages.middleware.MessageMiddleware',           # Flash messages
    'django.middleware.clickjacking.XFrameOptionsMiddleware',         # X-Frame-Options: DENY
]


# ------------------------------------------------------------
# SECTION 6: URL + WSGI ROUTING
# What:  Where Django finds URL patterns and the WSGI entry point.
# Why coreApp: Our config folder is named coreApp, not core.
#        Getting this wrong causes ModuleNotFoundError on startup.
# ------------------------------------------------------------

ROOT_URLCONF = 'coreApp.urls'
WSGI_APPLICATION = 'coreApp.wsgi.application'


# ------------------------------------------------------------
# SECTION 7: TEMPLATES
# What:  Django's HTML rendering engine configuration.
# Why we need it even in an API project: The admin panel at
#        /admin/ is built with Django templates.
# APP_DIRS: True  →  Django auto-finds templates/ inside each app.
# DIRS            →  Additional template directories outside apps.
# ------------------------------------------------------------

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',    # Injects DEBUG into templates
                'django.template.context_processors.request',  # Injects request object
                'django.contrib.auth.context_processors.auth', # Injects user, perms
                'django.contrib.messages.context_processors.messages', # Injects messages
            ],
        },
    },
]


# ------------------------------------------------------------
# SECTION 8: DATABASE
# What:  Use PostgreSQL, credentials loaded from .env.
# Why PostgreSQL, not SQLite: We want to catch PostgreSQL-specific
#        behaviour (data types, constraints, JSON fields) in
#        development, not only after deploying to production.
# ENGINE: psycopg2 is the driver — installed as psycopg2-binary.
# HOST:   'localhost' in dev, Supabase host string in production.
# PORT:   PostgreSQL default is 5432.
# ------------------------------------------------------------

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME':     config('DB_NAME'),
        'USER':     config('DB_USER'),
        'PASSWORD': config('DB_PASSWORD'),
        'HOST':     config('DB_HOST', default='localhost'),
        'PORT':     config('DB_PORT', default='5432'),
    }
}


# ------------------------------------------------------------
# SECTION 9: PASSWORD VALIDATION
# What:  Rules Django enforces when a user sets/changes a password.
# Why:   Production apps never accept "password123". These
#        validators protect users from weak passwords.
# Don't: Remove these for "dev convenience" — keep them always.
# ------------------------------------------------------------

AUTH_PASSWORD_VALIDATORS = [
    # Rejects passwords too similar to the user's username or email
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    # Minimum 8 characters by default
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    # Checks against 20,000 most commonly used passwords
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    # Rejects passwords that are entirely numeric (e.g., "12345678")
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]


# ------------------------------------------------------------
# SECTION 10: INTERNATIONALISATION
# What:  Language, timezone, and locale settings.
# TIME_ZONE: 'Asia/Kolkata' = IST (UTC+5:30).
#        Django stores all datetimes in UTC internally but
#        displays/processes them in this timezone.
# USE_TZ: True = timezone-aware datetimes throughout.
#        CRITICAL for analytics — never turn this off or your
#        date-based aggregations will have timezone bugs.
# ------------------------------------------------------------

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Asia/Kolkata'
USE_I18N = True
USE_TZ = True


# ------------------------------------------------------------
# SECTION 11: STATIC AND MEDIA FILES
# STATIC_URL:   URL prefix for app's own CSS/JS/images.
# STATIC_ROOT:  Where `collectstatic` gathers files for deployment.
# MEDIA_URL:    URL prefix for user-uploaded files.
# MEDIA_ROOT:   Filesystem folder where uploads are stored.
# Production note: For deployed apps, serve media via
#        Cloudinary or AWS S3, not from the Django server.
# ------------------------------------------------------------

STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'


# ------------------------------------------------------------
# SECTION 12: DEFAULT PRIMARY KEY TYPE
# What:  Auto-generated PK type for every model that doesn't
#        specify one explicitly.
# BigAutoField: 64-bit integer — effectively unlimited row count.
# Alternative: AutoField (32-bit, ~2 billion rows) — too small
#        for a growing analytics app.
# ------------------------------------------------------------

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# ------------------------------------------------------------
# SECTION 13: CORS (Cross-Origin Resource Sharing)
# What:  Controls which frontend origins can call this API.
# Why:   Browsers block cross-origin requests by default.
#        React on localhost:5173 and Django on localhost:8000
#        are different origins — CORS headers are required.
# CORS_ALLOW_CREDENTIALS: True allows the Authorization header
#        (with JWT tokens) to be sent cross-origin.
# Don't: CORS_ALLOW_ALL_ORIGINS = True in production — this
#        opens your API to every domain on the internet.
# ------------------------------------------------------------

CORS_ALLOWED_ORIGINS = config('CORS_ALLOWED_ORIGINS', cast=Csv())
CORS_ALLOW_CREDENTIALS = True


# ------------------------------------------------------------
# SECTION 14: DJANGO REST FRAMEWORK
# What:  Global defaults for every API view in the project.
# DEFAULT_AUTHENTICATION_CLASSES: Every endpoint expects a JWT
#        token in the Authorization: Bearer <token> header.
# DEFAULT_PERMISSION_CLASSES: Every endpoint requires login by
#        default. Public endpoints (login, register) will
#        override this with AllowAny individually.
# DEFAULT_RENDERER_CLASSES: API always returns JSON.
#        Removes the browsable HTML API in production.
# PAGE_SIZE: List endpoints return max 20 records per page.
#        Prevents dumping thousands of rows in one response.
# ------------------------------------------------------------

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
    'DEFAULT_RENDERER_CLASSES': (
        'rest_framework.renderers.JSONRenderer',
    ),
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
}


# ------------------------------------------------------------
# SECTION 15: JWT CONFIGURATION (SimpleJWT)
# ACCESS_TOKEN_LIFETIME:  60 mins — short-lived, minimises
#        damage if stolen. Frontend silently refreshes it.
# REFRESH_TOKEN_LIFETIME: 7 days — stored securely, used to
#        get new access tokens without re-login.
# ROTATE_REFRESH_TOKENS:  New refresh token issued on every
#        refresh — old one can't be reused.
# BLACKLIST_AFTER_ROTATION: Old refresh token is invalidated
#        in DB. That's why token_blacklist is in INSTALLED_APPS.
# UPDATE_LAST_LOGIN:       Records last login time — useful
#        for analytics and security audits.
# SIGNING_KEY:             Uses SECRET_KEY to sign tokens.
#        If SECRET_KEY changes, ALL existing tokens break.
# AUTH_HEADER_TYPES:       Client sends: Authorization: Bearer <token>
# ------------------------------------------------------------

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME':  timedelta(minutes=60),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS':  True,
    'BLACKLIST_AFTER_ROTATION': True,
    'UPDATE_LAST_LOGIN': True,
    'ALGORITHM': 'HS256',
    'SIGNING_KEY': config('SECRET_KEY'),
    'AUTH_HEADER_TYPES': ('Bearer',),
    'AUTH_TOKEN_CLASSES': ('rest_framework_simplejwt.tokens.AccessToken',),
}


# ------------------------------------------------------------
# SECTION 16: CELERY (Async Task Queue)
# What:  Configuration for background task processing.
# BROKER_URL:    Where Celery sends tasks — Redis DB 0.
# RESULT_BACKEND: Where task results are stored — Redis DB 0.
# ACCEPT_CONTENT: Only JSON — prevents arbitrary Python object
#        deserialisation (a security risk with pickle).
# CELERY_TIMEZONE: Must match Django TIME_ZONE for scheduled
#        tasks (Celery Beat) to fire at the correct times.
# TASK_TRACK_STARTED: Records when a task begins executing,
#        not just when it was queued — useful for monitoring.
# BizTrack use cases: Email PDF reports, monthly summaries,
#        bulk data imports, scheduled analytics generation.
# ------------------------------------------------------------

CELERY_BROKER_URL        = config('CELERY_BROKER_URL', default='redis://localhost:6379/0')
CELERY_RESULT_BACKEND    = config('CELERY_RESULT_BACKEND', default='redis://localhost:6379/0')
CELERY_ACCEPT_CONTENT    = ['json']
CELERY_TASK_SERIALIZER   = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE          = 'Asia/Kolkata'
CELERY_TASK_TRACK_STARTED = True


# ------------------------------------------------------------
# SECTION 17: REDIS CACHE
# What:  Use Redis as Django's cache backend.
# Why Redis DB 1: Separated from Celery (DB 0) to avoid
#        cache entries colliding with task results.
# BizTrack use case: Cache expensive dashboard aggregation
#        queries so they don't hit the DB on every request.
# ------------------------------------------------------------

CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': config('REDIS_URL', default='redis://localhost:6379/1'),
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        }
    }
}


# ------------------------------------------------------------
# SECTION 18: EMAIL (SendGrid via SMTP)
# EMAIL_BACKEND:  Django's built-in SMTP backend.
# EMAIL_HOST:     SendGrid's SMTP relay server.
# EMAIL_PORT 587: STARTTLS — starts unencrypted, upgrades to TLS.
# EMAIL_USE_TLS:  Encrypt the email in transit.
# EMAIL_HOST_USER: Literally the string 'apikey' — this is
#        how SendGrid SMTP authentication works. Always 'apikey'.
# EMAIL_HOST_PASSWORD: Your actual SendGrid API key from .env.
# Dev tip: Switch to console backend during development so
#        emails print to terminal instead of actually sending.
# ------------------------------------------------------------

EMAIL_BACKEND       = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST          = 'smtp.sendgrid.net'
EMAIL_PORT          = 587
EMAIL_USE_TLS       = True
EMAIL_HOST_USER     = 'apikey'
EMAIL_HOST_PASSWORD = config('SENDGRID_API_KEY', default='')
DEFAULT_FROM_EMAIL  = config('DEFAULT_FROM_EMAIL', default='noreply@biztrack.com')


# ------------------------------------------------------------
# SECTION 19: LOGGING
# What:  Controls what gets logged and where it goes.
# disable_existing_loggers: False — keep Django's own loggers.
# formatters.verbose: Includes timestamp, module, process ID —
#        essential for production debugging.
# handlers.console: Logs go to stdout — Render/Docker captures
#        stdout automatically in production.
# root level WARNING: Catch-all. Only serious issues bubble up.
# django logger INFO: Show Django's own request/response logs.
# DJANGO_LOG_LEVEL from .env: Lets you set DEBUG in development
#        (very verbose) and INFO or WARNING in production.
# ------------------------------------------------------------

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'WARNING',
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': config('DJANGO_LOG_LEVEL', default='INFO'),
            'propagate': False,
        },
    },
}