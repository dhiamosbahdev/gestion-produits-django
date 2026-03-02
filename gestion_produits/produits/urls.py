"""
urls.py (application produits)

Définit les routes URL de l'application.
Chaque URL est associée à une vue.

Convention de nommage :
- name='liste' → utilisé dans les templates avec {% url 'produits:liste' %}
- app_name → permet le namespace (évite les conflits entre apps)
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# Namespace de l'application (pour {% url 'produits:...' %} dans les templates)
app_name = 'produits'

# ============================================================
# Routeur API REST — génère automatiquement toutes les URLs
# ============================================================
router = DefaultRouter()
router.register(r'produits', views.ProduitViewSet, basename='produit')
router.register(r'categories', views.CategorieViewSet, basename='categorie')

urlpatterns = [
    # -------------------------------------------------------
    # URLs des vues HTML classiques
    # -------------------------------------------------------
    path('', views.liste_produits, name='liste'),
    path('produit/<int:pk>/', views.detail_produit, name='detail'),
    path('nouveau/', views.creer_produit, name='creer'),
    path('modifier/<int:pk>/', views.modifier_produit, name='modifier'),
    path('supprimer/<int:pk>/', views.supprimer_produit, name='supprimer'),

    # -------------------------------------------------------
    # URLs AJAX (appelées par JavaScript)
    # -------------------------------------------------------
    path('ajax/toggle/<int:pk>/', views.ajax_toggle_disponibilite, name='ajax_toggle'),
    path('ajax/stock/<int:pk>/', views.ajax_modifier_stock, name='ajax_stock'),
    path('ajax/recherche/', views.ajax_recherche, name='ajax_recherche'),

    # -------------------------------------------------------
    # URLs API REST (via le routeur DRF)
    # Génère : /api/produits/, /api/produits/{id}/, etc.
    # -------------------------------------------------------
    path('api/', include(router.urls)),
]
