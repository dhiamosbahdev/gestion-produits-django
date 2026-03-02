"""
serializers.py - Sérialisation pour l'API REST

Les sérializers convertissent les objets Django (QuerySet, Model)
en JSON/XML et inversement (désérialisation pour les requêtes POST/PUT).

Nécessite : pip install djangorestframework
"""

from rest_framework import serializers
from .models import Produit, Categorie


class CategorieSerializer(serializers.ModelSerializer):
    """
    Sérializer pour les catégories.
    
    ModelSerializer génère automatiquement les champs
    depuis le modèle Django - moins de code !
    """
    # Champ calculé : nombre de produits dans la catégorie
    nombre_produits = serializers.SerializerMethodField()

    class Meta:
        model = Categorie
        fields = ['id', 'nom', 'description', 'nombre_produits', 'date_creation']
        read_only_fields = ['date_creation']

    def get_nombre_produits(self, obj):
        """Méthode appelée pour SerializerMethodField"""
        return obj.produits.count()


class ProduitSerializer(serializers.ModelSerializer):
    """
    Sérializer pour les produits.
    
    Inclut des champs en lecture seule calculés,
    et une validation personnalisée du prix.
    """
    # Champs en lecture seule (calculés)
    en_stock = serializers.ReadOnlyField()  # Propriété du modèle
    image_url = serializers.SerializerMethodField()
    
    # Afficher le nom de la catégorie (pas seulement l'ID)
    categorie_nom = serializers.CharField(
        source='categorie.nom',
        read_only=True
    )

    class Meta:
        model = Produit
        fields = [
            'id', 'nom', 'description', 'prix', 'stock',
            'categorie', 'categorie_nom', 'image', 'image_url',
            'disponible', 'en_stock', 'date_ajout', 'date_modification'
        ]
        read_only_fields = ['date_ajout', 'date_modification']

    def get_image_url(self, obj):
        """Retourne l'URL absolue de l'image"""
        request = self.context.get('request')
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        return None

    def validate_prix(self, value):
        """
        Validation personnalisée : le prix doit être positif.
        Méthode nommée validate_<field_name> pour valider un champ.
        """
        if value <= 0:
            raise serializers.ValidationError("Le prix doit être supérieur à 0.")
        return value

    def validate(self, attrs):
        """
        Validation globale : cohérence entre plusieurs champs.
        Appelée après la validation de chaque champ individuel.
        """
        if attrs.get('disponible') and attrs.get('stock', 0) == 0:
            raise serializers.ValidationError(
                "Un produit disponible doit avoir un stock > 0."
            )
        return attrs


class ProduitListSerializer(serializers.ModelSerializer):
    """
    Sérializer allégé pour les listes (moins de données = plus rapide).
    Utilisé pour les endpoints qui retournent beaucoup d'objets.
    """
    categorie_nom = serializers.CharField(source='categorie.nom', read_only=True)

    class Meta:
        model = Produit
        fields = ['id', 'nom', 'prix', 'stock', 'disponible', 'categorie_nom', 'date_ajout']
