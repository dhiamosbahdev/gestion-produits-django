#!/usr/bin/env python
"""
manage.py — Outil en ligne de commande Django

Commandes utiles :
  python manage.py runserver          → Démarrer le serveur de développement
  python manage.py makemigrations     → Créer des migrations depuis models.py
  python manage.py migrate            → Appliquer les migrations sur la BDD
  python manage.py createsuperuser    → Créer un compte administrateur
  python manage.py shell              → Console Python interactive avec Django
  python manage.py collectstatic      → Rassembler les fichiers statiques
  python manage.py loaddata fixtures  → Charger des données de test
"""

import os
import sys


def main():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gestion_produits.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Django n'est pas installé. Lancez : pip install django"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
