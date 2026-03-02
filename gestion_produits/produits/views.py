"""
views.py - Vues Django (contrôleurs)

Trois types de vues illustrés :
1. Vues classiques (rendu HTML avec templates)
2. Vues AJAX (répondent en JSON à des requêtes dynamiques)
3. Vues API REST (avec Django REST Framework)
"""

import json
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Avg, Count

from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly

from .models import Produit, Categorie
from .serializers import ProduitSerializer, ProduitListSerializer, CategorieSerializer
from .forms import ProduitForm


# ============================================================
# 1. VUES CLASSIQUES — Rendu de templates HTML
# ============================================================

def liste_produits(request):
    """
    Vue principale : liste des produits avec filtrage et pagination.
    
    GET params:
      - q : recherche textuelle
      - categorie : filtre par catégorie (id)
      - disponible : filtre sur disponibilité
    """
    produits = Produit.objects.select_related('categorie').all()
    categories = Categorie.objects.annotate(nb=Count('produits')).all()

    # Recherche textuelle (Q objects = conditions OR)
    query = request.GET.get('q', '')
    if query:
        produits = produits.filter(
            Q(nom__icontains=query) |
            Q(description__icontains=query) |
            Q(categorie__nom__icontains=query)
        )

    # Filtre par catégorie
    categorie_id = request.GET.get('categorie')
    if categorie_id:
        produits = produits.filter(categorie_id=categorie_id)

    # Filtre disponibilité
    if request.GET.get('disponible') == 'true':
        produits = produits.filter(disponible=True, stock__gt=0)

    # Statistiques pour le dashboard
    stats = {
        'total': produits.count(),
        'prix_moyen': produits.aggregate(Avg('prix'))['prix__avg'],
        'en_stock': produits.filter(stock__gt=0).count(),
    }

    # Pagination : 9 produits par page
    paginator = Paginator(produits, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'categories': categories,
        'stats': stats,
        'query': query,
        'categorie_selectionnee': categorie_id,
    }
    return render(request, 'produits/liste.html', context)


def detail_produit(request, pk):
    """
    Vue détail d'un produit.
    get_object_or_404 : retourne 404 si l'objet n'existe pas.
    """
    produit = get_object_or_404(Produit, pk=pk)
    
    # Produits similaires (même catégorie, exclu lui-même)
    similaires = Produit.objects.filter(
        categorie=produit.categorie,
        disponible=True
    ).exclude(pk=pk)[:3]

    return render(request, 'produits/detail.html', {
        'produit': produit,
        'similaires': similaires,
    })


def creer_produit(request):
    """
    Vue formulaire : création d'un produit.
    
    Pattern classique Django :
    - GET  → afficher le formulaire vide
    - POST → valider et sauvegarder
    """
    if request.method == 'POST':
        form = ProduitForm(request.POST, request.FILES)  # FILES pour les images
        if form.is_valid():
            produit = form.save()
            messages.success(request, f'✅ Produit "{produit.nom}" créé avec succès !')
            return redirect('produits:detail', pk=produit.pk)
        else:
            messages.error(request, '❌ Erreur dans le formulaire.')
    else:
        form = ProduitForm()

    return render(request, 'produits/formulaire.html', {
        'form': form,
        'titre': 'Nouveau produit',
        'action': 'Créer',
    })


def modifier_produit(request, pk):
    """Vue modification d'un produit existant."""
    produit = get_object_or_404(Produit, pk=pk)

    if request.method == 'POST':
        form = ProduitForm(request.POST, request.FILES, instance=produit)
        if form.is_valid():
            produit = form.save()
            messages.success(request, f'✅ Produit "{produit.nom}" modifié avec succès !')
            return redirect('produits:detail', pk=produit.pk)
    else:
        form = ProduitForm(instance=produit)

    return render(request, 'produits/formulaire.html', {
        'form': form,
        'produit': produit,
        'titre': f'Modifier : {produit.nom}',
        'action': 'Modifier',
    })


def supprimer_produit(request, pk):
    """Vue suppression avec confirmation."""
    produit = get_object_or_404(Produit, pk=pk)

    if request.method == 'POST':
        nom = produit.nom
        produit.delete()
        messages.success(request, f'🗑️ Produit "{nom}" supprimé.')
        return redirect('produits:liste')

    return render(request, 'produits/confirmer_suppression.html', {
        'produit': produit
    })


# ============================================================
# 2. VUES AJAX — Répondent en JSON (appelées par JavaScript)
# ============================================================

@require_http_methods(["POST"])
def ajax_toggle_disponibilite(request, pk):
    """
    Vue AJAX : bascule la disponibilité d'un produit sans recharger la page.
    
    Appelée par fetch() en JavaScript.
    Retourne du JSON : { success, disponible, message }
    """
    produit = get_object_or_404(Produit, pk=pk)
    produit.disponible = not produit.disponible
    produit.save(update_fields=['disponible'])  # Optimisation : ne met à jour que ce champ

    return JsonResponse({
        'success': True,
        'disponible': produit.disponible,
        'message': f"Produit {'activé' if produit.disponible else 'désactivé'}"
    })


@require_http_methods(["POST"])
def ajax_modifier_stock(request, pk):
    """
    Vue AJAX : modifie le stock d'un produit.
    
    Corps de la requête (JSON) : { "delta": 1 } ou { "delta": -1 }
    """
    try:
        data = json.loads(request.body)
        delta = int(data.get('delta', 0))
    except (json.JSONDecodeError, ValueError):
        return JsonResponse({'success': False, 'error': 'Données invalides'}, status=400)

    produit = get_object_or_404(Produit, pk=pk)
    nouveau_stock = produit.stock + delta

    if nouveau_stock < 0:
        return JsonResponse({'success': False, 'error': 'Stock insuffisant'}, status=400)

    produit.stock = nouveau_stock
    produit.save(update_fields=['stock'])

    return JsonResponse({
        'success': True,
        'stock': produit.stock,
        'en_stock': produit.en_stock,
    })


def ajax_recherche(request):
    """
    Vue AJAX : recherche en temps réel (autocomplete).
    Retourne jusqu'à 5 suggestions en JSON.
    """
    q = request.GET.get('q', '').strip()
    resultats = []

    if len(q) >= 2:  # Minimum 2 caractères pour la recherche
        produits = Produit.objects.filter(
            nom__icontains=q,
            disponible=True
        )[:5]
        
        resultats = [
            {
                'id': p.pk,
                'nom': p.nom,
                'prix': str(p.prix),
                'categorie': p.categorie.nom if p.categorie else None,
                'url': f'/produits/{p.pk}/',
            }
            for p in produits
        ]

    return JsonResponse({'resultats': resultats, 'query': q})


# ============================================================
# 3. API REST — ViewSet Django REST Framework
# ============================================================

class ProduitViewSet(viewsets.ModelViewSet):
    """
    API REST complète pour les produits.
    
    ModelViewSet génère automatiquement :
    - GET    /api/produits/        → liste
    - POST   /api/produits/        → créer
    - GET    /api/produits/{id}/   → détail
    - PUT    /api/produits/{id}/   → modifier (complet)
    - PATCH  /api/produits/{id}/   → modifier (partiel)
    - DELETE /api/produits/{id}/   → supprimer
    
    + Actions personnalisées définies avec @action
    """
    queryset = Produit.objects.select_related('categorie').all()
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    # Recherche et filtrage automatique
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['nom', 'description', 'categorie__nom']
    ordering_fields = ['prix', 'date_ajout', 'stock', 'nom']
    ordering = ['-date_ajout']

    def get_serializer_class(self):
        """
        Sérializer différent selon l'action :
        - list : version allégée (moins de données)
        - autres : version complète
        """
        if self.action == 'list':
            return ProduitListSerializer
        return ProduitSerializer

    def get_queryset(self):
        """
        Filtrage dynamique via query params :
        GET /api/produits/?categorie=1&disponible=true&prix_max=100
        """
        qs = super().get_queryset()
        
        categorie = self.request.query_params.get('categorie')
        if categorie:
            qs = qs.filter(categorie_id=categorie)
        
        disponible = self.request.query_params.get('disponible')
        if disponible == 'true':
            qs = qs.filter(disponible=True)
        
        prix_min = self.request.query_params.get('prix_min')
        if prix_min:
            qs = qs.filter(prix__gte=prix_min)
        
        prix_max = self.request.query_params.get('prix_max')
        if prix_max:
            qs = qs.filter(prix__lte=prix_max)
        
        return qs

    @action(detail=False, methods=['get'])
    def statistiques(self, request):
        """
        Action personnalisée : GET /api/produits/statistiques/
        @action(detail=False) = pas d'ID dans l'URL
        """
        stats = Produit.objects.aggregate(
            total=Count('id'),
            prix_moyen=Avg('prix'),
            en_stock=Count('id', filter=Q(stock__gt=0)),
        )
        return Response(stats)

    @action(detail=True, methods=['post'])
    def toggle_disponibilite(self, request, pk=None):
        """
        Action personnalisée : POST /api/produits/{id}/toggle_disponibilite/
        @action(detail=True) = nécessite un ID
        """
        produit = self.get_object()
        produit.disponible = not produit.disponible
        produit.save()
        serializer = self.get_serializer(produit)
        return Response(serializer.data)


class CategorieViewSet(viewsets.ModelViewSet):
    """API REST pour les catégories."""
    queryset = Categorie.objects.annotate(nombre_produits=Count('produits')).all()
    serializer_class = CategorieSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['nom', 'description']
