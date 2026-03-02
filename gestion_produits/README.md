# 🗂️ GestoProd — Application Django Pédagogique

Application complète de gestion de produits illustrant les concepts fondamentaux de Django.

---

## 📁 Structure du projet

```
django_produits/
│
├── manage.py                        ← Outil CLI Django
├── requirements.txt                 ← Dépendances pip
│
├── gestion_produits/                ← Dossier du PROJET
│   ├── settings.py                  ← ⚙️  Configuration globale
│   ├── urls.py                      ← 🌐 Routes principales
│   └── wsgi.py                      ← 🚀 Déploiement production
│
└── produits/                        ← Dossier de l'APPLICATION
    ├── models.py                    ← 🗄️  Modèles (base de données)
    ├── views.py                     ← 🎮 Vues (logique métier)
    ├── urls.py                      ← 🔗 Routes de l'application
    ├── serializers.py               ← 📡 Sérializers API REST
    ├── forms.py                     ← 📝 Formulaires
    ├── admin.py                     ← 🛡️  Interface admin
    │
    ├── templates/produits/          ← 🎨 Templates HTML
    │   ├── base.html                ← Template parent (héritage)
    │   ├── liste.html               ← ← hérite de base.html
    │   ├── detail.html              ← ← hérite de base.html
    │   ├── formulaire.html          ← ← hérite de base.html
    │   └── confirmer_suppression.html
    │
    ├── static/produits/             ← 📦 Fichiers statiques
    │   ├── css/style.css
    │   └── js/
    │       ├── main.js              ← Recherche AJAX (navbar)
    │       └── ajax.js              ← Toggle dispo + stock AJAX
    │
    ├── fixtures/
    │   └── initial_data.json        ← Données de test
    │
    └── migrations/
        └── 0001_initial.py          ← Migration initiale
```

---

## 🚀 Installation et démarrage

```bash
# 1. Cloner / copier le projet
cd django_produits

# 2. Créer un environnement virtuel
python -m venv venv
source venv/bin/activate       # Linux/Mac
# venv\Scripts\activate        # Windows

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Créer la base de données
python manage.py migrate

# 5. Charger les données de démonstration
python manage.py loaddata produits/fixtures/initial_data.json

# 6. Créer un superutilisateur (pour l'admin)
python manage.py createsuperuser

# 7. Lancer le serveur
python manage.py runserver
```

**URLs disponibles :**
| URL | Description |
|-----|-------------|
| `http://localhost:8000/` | Catalogue produits |
| `http://localhost:8000/admin/` | Interface d'administration |
| `http://localhost:8000/api/` | API REST (interface interactive) |
| `http://localhost:8000/api/produits/` | Liste JSON des produits |
| `http://localhost:8000/api/categories/` | Liste JSON des catégories |

---

## 🧩 Concepts Django illustrés

### 1. Models (models.py)
```python
class Produit(models.Model):
    nom = models.CharField(max_length=200)
    prix = models.DecimalField(max_digits=10, decimal_places=2)
    categorie = models.ForeignKey(Categorie, on_delete=models.SET_NULL)
    image = models.ImageField(upload_to='produits/')
```
- **ForeignKey** → Relation N-1 avec Categorie
- **ImageField** → Stockage de fichiers dans MEDIA_ROOT
- **auto_now / auto_now_add** → Dates automatiques

### 2. Héritage de templates
```html
{# base.html — Template parent #}
{% block content %}{% endblock %}

{# liste.html — Template enfant #}
{% extends 'produits/base.html' %}
{% block content %}
  <!-- Contenu spécifique -->
{% endblock %}
```

### 3. AJAX avec fetch()
```javascript
// Requête POST sans recharger la page
const response = await fetch(url, {
    method: 'POST',
    headers: { 'X-CSRFToken': getCSRFToken() },
    body: JSON.stringify({ delta: 1 })
});
const data = await response.json();
// Mettre à jour le DOM dynamiquement
```

### 4. API REST (serializers.py + views.py)
```python
# ViewSet → CRUD complet automatique
class ProduitViewSet(viewsets.ModelViewSet):
    queryset = Produit.objects.all()
    serializer_class = ProduitSerializer

# Endpoints générés automatiquement :
# GET  /api/produits/       → liste
# POST /api/produits/       → créer
# GET  /api/produits/{id}/  → détail
# PUT  /api/produits/{id}/  → modifier
# DELETE /api/produits/{id}/ → supprimer
```

### 5. Fichiers statiques et médias
```python
# settings.py
STATIC_URL = '/static/'       # CSS, JS de l'application
MEDIA_URL = '/media/'          # Uploads utilisateurs

# Dans les templates
{% load static %}
<link href="{% static 'produits/css/style.css' %}">
<img src="{{ produit.image.url }}">
```

---

## 🔌 Endpoints API REST

```bash
# Lister tous les produits
GET /api/produits/

# Filtrer par catégorie et prix
GET /api/produits/?categorie=1&prix_max=500

# Rechercher
GET /api/produits/?search=casque

# Statistiques (action personnalisée)
GET /api/produits/statistiques/

# Créer un produit
POST /api/produits/
Content-Type: application/json
{"nom": "Nouveau", "prix": "99.99", "stock": 10}

# Modifier la disponibilité
POST /api/produits/1/toggle_disponibilite/
```

---

## 📚 Pour aller plus loin

- [Documentation Django](https://docs.djangoproject.com/fr/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [Django ORM Queryset API](https://docs.djangoproject.com/fr/stable/ref/models/querysets/)
