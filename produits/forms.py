"""
forms.py - Formulaires Django

ModelForm génère automatiquement les champs HTML
depuis le modèle Django. Inclut validation automatique.
"""

from django import forms
from .models import Produit, Categorie


class ProduitForm(forms.ModelForm):
    """
    Formulaire produit basé sur le modèle.
    
    ModelForm offre :
    - Génération automatique des champs
    - Validation des types de données
    - Gestion des fichiers (images)
    - Sauvegarde directe en BDD avec form.save()
    """

    class Meta:
        model = Produit
        fields = ['nom', 'description', 'prix', 'stock', 'categorie', 'image', 'disponible']
        
        # Personnalisation des widgets HTML
        widgets = {
            'nom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom du produit...',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Description détaillée...',
            }),
            'prix': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'step': '0.01',
            }),
            'stock': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
            }),
            'categorie': forms.Select(attrs={
                'class': 'form-select',
            }),
            'image': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
            }),
            'disponible': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }
        
        # Labels personnalisés
        labels = {
            'nom': 'Nom du produit',
            'prix': 'Prix (€)',
            'stock': 'Quantité en stock',
            'disponible': 'Disponible à la vente',
        }

    def clean_prix(self):
        """Validation personnalisée du prix."""
        prix = self.cleaned_data.get('prix')
        if prix is not None and prix <= 0:
            raise forms.ValidationError("Le prix doit être supérieur à 0 €.")
        return prix

    def clean(self):
        """Validation croisée de plusieurs champs."""
        cleaned_data = super().clean()
        disponible = cleaned_data.get('disponible')
        stock = cleaned_data.get('stock')
        
        if disponible and stock == 0:
            self.add_error('stock', "Le stock doit être > 0 pour un produit disponible.")
        
        return cleaned_data
