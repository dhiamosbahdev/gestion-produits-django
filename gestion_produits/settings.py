"""
settings.py — Configuration globale du projet Django

Ce fichier contrôle tous les aspects du projet :
base de données, applications installées, fichiers statiques, etc.
"""

import os
from pathlib import Path

# Chemin racine du projet
BASE_DIR = Path(__file__).resolve().parent.parent

# ============================================================
# SÉCURITÉ
# ============================================================
# /!\ En production : utiliser une vraie clé secrète et DEBUG=False
SECRET_KEY = 'django-insecure-exemple-pédagogique-changez-moi-en-production'
DEBUG = True  # Jamais True en production !
ALLOWED_HOSTS = ['*']  # En production : ['mondomaine.com']

# ============================================================
# APPLICATIONS INSTALLÉES
# ============================================================
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Django REST Framework — API REST
    'rest_framework',
    
    # Notre application
    'produits',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',  # Protection CSRF (tokens dans les formulaires)
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'gestion_produits.urls'

# ============================================================
# TEMPLATES — Moteur de rendu HTML
# ============================================================
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],  # Dossier global de templates
        'APP_DIRS': True,  # Django cherche aussi dans chaque app/templates/
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                # Nécessaire pour {% if messages %} dans les templates
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'gestion_produits.wsgi.application'

# ============================================================
# BASE DE DONNÉES
# ============================================================
# SQLite par défaut (fichier local, parfait pour le développement)
# En production : PostgreSQL, MySQL, etc.
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# ============================================================
# FICHIERS STATIQUES (CSS, JS, images de l'application)
# ============================================================
STATIC_URL = '/static/'

# Dossiers où Django cherche les fichiers statiques
STATICFILES_DIRS = [
    # Ajoutez ici d'autres dossiers statiques globaux si besoin
]

# Destination pour collectstatic (production uniquement)
STATIC_ROOT = BASE_DIR / 'static_root'

# ============================================================
# FICHIERS MÉDIAS (uploads utilisateurs)
# ============================================================
MEDIA_URL = '/media/'                    # URL publique
MEDIA_ROOT = BASE_DIR / 'media'         # Dossier physique de stockage

# ============================================================
# DJANGO REST FRAMEWORK — Configuration API
# ============================================================
REST_FRAMEWORK = {
    # Format de réponse par défaut
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
        'rest_framework.renderers.BrowsableAPIRenderer',  # Interface web interactive
    ],
    # Permissions par défaut (lecture libre, écriture authentifiée)
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticatedOrReadOnly',
    ],
    # Pagination automatique
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 10,
}

# ============================================================
# INTERNATIONALISATION
# ============================================================
LANGUAGE_CODE = 'fr-fr'
TIME_ZONE = 'Europe/Paris'
USE_I18N = True
USE_TZ = True

# ============================================================
# MESSAGES FLASH — Correspondance type → classe Bootstrap
# ============================================================
from django.contrib.messages import constants as messages_constants

MESSAGE_TAGS = {
    messages_constants.DEBUG: 'secondary',
    messages_constants.INFO: 'info',
    messages_constants.SUCCESS: 'success',
    messages_constants.WARNING: 'warning',
    messages_constants.ERROR: 'danger',
}

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
