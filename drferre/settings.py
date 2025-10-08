"""
Django settings for drferre project.

Configura la plataforma "Dr. Ferre" combinando frontend existente con backend Django.
"""

from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'django-insecure-5ho6@6ug=h!fu**1y-^rhs1+1v%(#6nj8xnq4f(xa6t391ib'

DEBUG = True

ALLOWED_HOSTS: list[str] = []

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.humanize',
    'core.apps.CoreConfig',
    'cuentas.apps.CuentasConfig',
    'tienda.apps.TiendaConfig',
    'vendedor.apps.VendedorConfig',
    'ventas.apps.VentasConfig',
    'backoffice.apps.BackofficeConfig',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'core.middleware.PerfilBloqueadoMiddleware',
]

ROOT_URLCONF = 'drferre.urls'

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
                'ventas.context_processors.cart_context',
                'tienda.context_processors.categorias_disponibles',
            ],
        },
    },
]

WSGI_APPLICATION = 'drferre.wsgi.application'
ASGI_APPLICATION = 'drferre.asgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {'min_length': 8},
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

LANGUAGE_CODE = 'es'
TIME_ZONE = 'America/Santiago'
USE_I18N = True
USE_TZ = True

STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

LOGIN_URL = 'cuentas:login'
LOGIN_REDIRECT_URL = 'core:redireccion'
LOGOUT_REDIRECT_URL = 'tienda:home'

EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

SESSION_COOKIE_AGE = 60 * 60 * 8
SESSION_SAVE_EVERY_REQUEST = True
CART_SESSION_KEY = 'drferre_carrito'

REPORT_EXPORT_DIR = BASE_DIR / 'exports'
REPORT_EXPORT_DIR.mkdir(exist_ok=True)

IVA_RATE = 0.19

ROLE_ADMIN = 'ADMIN'
ROLE_VENDEDOR = 'VENDEDOR'
ROLE_CLIENTE = 'CLIENTE'
ROLE_CHOICES = (
    (ROLE_ADMIN, 'Administrador'),
    (ROLE_VENDEDOR, 'Vendedor'),
    (ROLE_CLIENTE, 'Cliente'),
)






