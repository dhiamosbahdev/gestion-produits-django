"""
models.py - Définition des modèles de base de données

Django ORM transforme ces classes Python en tables SQL.
Chaque attribut = une colonne dans la base de données.
"""

from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone


class Categorie(models.Model):
    """
    Modèle Catégorie - Table 'produits_categorie' dans la BDD
    
    Relation OneToMany avec Produit :
    une catégorie peut avoir plusieurs produits.
    """
    nom = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Nom de la catégorie"
    )
    description = models.TextField(
        blank=True,
        verbose_name="Description"
    )
    date_creation = models.DateTimeField(
        default=timezone.now,
        verbose_name="Date de création"
    )

    class Meta:
        verbose_name = "Catégorie"
        verbose_name_plural = "Catégories"
        ordering = ['nom']  # Tri alphabétique par défaut

    def __str__(self):
        return self.nom


class Produit(models.Model):
    """
    Modèle Produit - Table 'produits_produit' dans la BDD
    
    ForeignKey = clé étrangère vers Categorie (relation N-1)
    ImageField = stockage de fichiers dans MEDIA_ROOT/produits/
    """
    nom = models.CharField(
        max_length=200,
        verbose_name="Nom du produit"
    )
    description = models.TextField(
        blank=True,
        verbose_name="Description détaillée"
    )
    prix = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name="Prix (€)"
    )
    stock = models.PositiveIntegerField(
        default=0,
        verbose_name="Quantité en stock"
    )
    # ForeignKey : suppression en cascade si catégorie supprimée
    categorie = models.ForeignKey(
        Categorie,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='produits',  # Permet : categorie.produits.all()
        verbose_name="Catégorie"
    )
    # ImageField nécessite Pillow : pip install Pillow
    image = models.ImageField(
        upload_to='produits/',  # Sous-dossier dans MEDIA_ROOT
        blank=True,
        null=True,
        verbose_name="Image"
    )
    disponible = models.BooleanField(
        default=True,
        verbose_name="Disponible"
    )
    date_ajout = models.DateTimeField(
        auto_now_add=True,  # Rempli automatiquement à la création
        verbose_name="Date d'ajout"
    )
    date_modification = models.DateTimeField(
        auto_now=True,  # Mis à jour automatiquement à chaque save()
        verbose_name="Dernière modification"
    )

    class Meta:
        verbose_name = "Produit"
        verbose_name_plural = "Produits"
        ordering = ['-date_ajout']  # Plus récent en premier

    def __str__(self):
        return f"{self.nom} - {self.prix}€"

    @property
    def en_stock(self):
        """Propriété calculée : True si stock > 0"""
        return self.stock > 0

    def get_image_url(self):
        """Retourne l'URL de l'image ou une image par défaut"""
        if self.image:
            return self.image.url
        return '/static/produits/img/no-image.svg'
