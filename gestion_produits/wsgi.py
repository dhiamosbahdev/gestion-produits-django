"""
wsgi.py — Interface WSGI pour le déploiement en production
(Gunicorn, uWSGI, etc.)
"""
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gestion_produits.settings')
application = get_wsgi_application()
