/**
 * main.js — JavaScript global chargé sur toutes les pages
 * 
 * Gestion de la recherche en temps réel (autocomplete AJAX)
 * dans la barre de navigation.
 */

// ============================================================
// RECHERCHE RAPIDE — Autocomplete dans la navbar
// ============================================================

const inputRechercheRapide = document.getElementById('input-recherche-rapide');
const suggestionRapides = document.getElementById('suggestions-rapides');

if (inputRechercheRapide) {
    let timeoutId;  // Pour le debounce

    inputRechercheRapide.addEventListener('input', function () {
        const query = this.value.trim();

        // Debounce : attendre 300ms après la dernière frappe
        clearTimeout(timeoutId);

        if (query.length < 2) {
            fermerSuggestions();
            return;
        }

        timeoutId = setTimeout(() => rechercherProduits(query), 300);
    });

    // Fermer les suggestions en cliquant ailleurs
    document.addEventListener('click', function (e) {
        if (!e.target.closest('#form-recherche-rapide')) {
            fermerSuggestions();
        }
    });

    // Navigation clavier dans les suggestions
    inputRechercheRapide.addEventListener('keydown', function (e) {
        const items = suggestionRapides.querySelectorAll('.dropdown-item');
        const actif = suggestionRapides.querySelector('.dropdown-item.active');

        if (e.key === 'Escape') {
            fermerSuggestions();
        } else if (e.key === 'ArrowDown') {
            e.preventDefault();
            const suivant = actif ? actif.nextElementSibling : items[0];
            if (suivant) {
                actif?.classList.remove('active');
                suivant.classList.add('active');
            }
        } else if (e.key === 'ArrowUp') {
            e.preventDefault();
            const precedent = actif ? actif.previousElementSibling : items[items.length - 1];
            if (precedent) {
                actif?.classList.remove('active');
                precedent.classList.add('active');
            }
        } else if (e.key === 'Enter') {
            e.preventDefault();
            if (actif) actif.click();
        }
    });
}

/**
 * Effectue une requête AJAX pour la recherche et affiche les suggestions.
 * @param {string} query - Texte de recherche
 */
async function rechercherProduits(query) {
    try {
        // fetch() = API JavaScript moderne pour les requêtes HTTP
        const response = await fetch(`/ajax/recherche/?q=${encodeURIComponent(query)}`);
        
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        
        // response.json() = parse la réponse JSON automatiquement
        const data = await response.json();
        
        afficherSuggestions(data.resultats);
        
    } catch (error) {
        console.error('Erreur de recherche:', error);
    }
}

/**
 * Affiche les suggestions dans la liste déroulante.
 * @param {Array} resultats - Liste des produits trouvés
 */
function afficherSuggestions(resultats) {
    suggestionRapides.innerHTML = '';

    if (resultats.length === 0) {
        suggestionRapides.innerHTML = `
            <li class="dropdown-item-text text-muted small">Aucun résultat</li>
        `;
    } else {
        resultats.forEach(produit => {
            const li = document.createElement('li');
            li.innerHTML = `
                <a class="dropdown-item py-2" href="${produit.url}">
                    <div class="d-flex justify-content-between align-items-center">
                        <span>${produit.nom}</span>
                        <span class="text-primary fw-bold ms-3">${produit.prix} €</span>
                    </div>
                    ${produit.categorie ? `<small class="text-muted">${produit.categorie}</small>` : ''}
                </a>
            `;
            suggestionRapides.appendChild(li);
        });
    }

    suggestionRapides.style.display = 'block';
}

function fermerSuggestions() {
    if (suggestionRapides) {
        suggestionRapides.style.display = 'none';
        suggestionRapides.innerHTML = '';
    }
}

// ============================================================
// TOKEN CSRF — Nécessaire pour les requêtes AJAX POST
// ============================================================

/**
 * Récupère le token CSRF depuis les cookies.
 * Django requiert ce token pour toutes les requêtes POST/PUT/DELETE.
 * Sans lui, Django retourne HTTP 403 Forbidden.
 */
function getCSRFToken() {
    const cookies = document.cookie.split(';');
    for (const cookie of cookies) {
        const [name, value] = cookie.trim().split('=');
        if (name === 'csrftoken') return value;
    }
    return '';
}

// Exposer la fonction globalement pour ajax.js
window.getCSRFToken = getCSRFToken;
