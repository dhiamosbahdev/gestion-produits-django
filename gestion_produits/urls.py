"""
urls.py (projet) — Routeur principal

Inclut les URLs de chaque application installée.
C'est le point d'entrée de toutes les requêtes HTTP.
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Interface d'administration Django
    path('admin/', admin.site.urls),
    
    # Toutes les URLs de l'application 'produits'
    # (défini dans produits/urls.py avec app_name='produits')
    path('', include('produits.urls')),
    
    # Authentification DRF (pour l'interface web de l'API)
    path('api-auth/', include('rest_framework.urls')),
]

# ============================================================
# FICHIERS MÉDIAS en développement
# ============================================================
# En développement (DEBUG=True), Django sert les fichiers médias lui-même.
# En production, c'est le serveur web (Nginx, Apache) qui s'en charge.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
