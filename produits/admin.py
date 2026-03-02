"""
admin.py - Interface d'administration Django

Django Admin génère automatiquement une interface CRUD
complète pour gérer vos données, sans écrire une ligne de HTML !

Accès : http://localhost:8000/admin/
"""

from django.contrib import admin
from django.utils.html import format_html
from .models import Produit, Categorie


@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    """Administration des catégories."""
    list_display = ['nom', 'description', 'nb_produits', 'date_creation']
    search_fields = ['nom', 'description']
    
    def nb_produits(self, obj):
        return obj.produits.count()
    nb_produits.short_description = 'Nb produits'


@admin.register(Produit)
class ProduitAdmin(admin.ModelAdmin):
    """
    Administration des produits avec personnalisation avancée.
    """
    # Colonnes affichées dans la liste
    list_display = [
        'nom', 'prix_formate', 'stock', 'categorie',
        'disponible', 'apercu_image', 'date_ajout'
    ]
    
    # Filtres dans la barre latérale droite
    list_filter = ['disponible', 'categorie', 'date_ajout']
    
    # Barre de recherche
    search_fields = ['nom', 'description', 'categorie__nom']
    
    # Champs modifiables directement depuis la liste
    list_editable = ['disponible', 'stock']
    
    # Tri par défaut
    ordering = ['-date_ajout']
    
    # Pagination
    list_per_page = 20
    
    # Organisation du formulaire de détail en sections
    fieldsets = [
        ('Informations générales', {
            'fields': ['nom', 'description', 'categorie']
        }),
        ('Prix et stock', {
            'fields': ['prix', 'stock', 'disponible']
        }),
        ('Image', {
            'fields': ['image'],
            'classes': ['collapse']  # Section rétractable
        }),
        ('Dates (lecture seule)', {
            'fields': ['date_ajout', 'date_modification'],
            'classes': ['collapse']
        }),
    ]
    
    # Champs en lecture seule
    readonly_fields = ['date_ajout', 'date_modification']

    def prix_formate(self, obj):
        """Affiche le prix avec le symbole €."""
        return f"{obj.prix} €"
    prix_formate.short_description = 'Prix'
    prix_formate.admin_order_field = 'prix'  # Permet le tri

    def apercu_image(self, obj):
        """Affiche une miniature de l'image dans la liste."""
        if obj.image:
            return format_html(
                '<img src="{}" style="width:50px;height:50px;object-fit:cover;border-radius:4px;">',
                obj.image.url
            )
        return "—"
    apercu_image.short_description = 'Image'
