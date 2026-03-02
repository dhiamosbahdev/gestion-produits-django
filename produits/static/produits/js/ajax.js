/**
 * ajax.js — Interactions AJAX sur les pages catalogue et détail
 * 
 * Utilise l'API fetch() moderne (pas besoin de jQuery).
 * Les requêtes POST nécessitent le token CSRF Django.
 */

// ============================================================
// TOGGLE DISPONIBILITÉ — Boutons dans la liste des produits
// ============================================================

document.querySelectorAll('.toggle-dispo').forEach(btn => {
    btn.addEventListener('click', async function () {
        const id = this.dataset.id;
        const url = this.dataset.url;
        
        // Désactiver le bouton pendant la requête (éviter double-clic)
        this.disabled = true;

        try {
            // Requête POST AJAX avec le token CSRF
            const response = await fetch(url, {
                method: 'POST',
                headers: {
                    // En-tête CSRF obligatoire pour les requêtes POST Django
                    'X-CSRFToken': window.getCSRFToken(),
                    'Content-Type': 'application/json',
                },
            });

            if (!response.ok) throw new Error(`HTTP ${response.status}`);

            // Parsing de la réponse JSON
            const data = await response.json();

            if (data.success) {
                // Mise à jour de l'icône SANS recharger la page
                const icon = this.querySelector('i');
                if (data.disponible) {
                    icon.className = 'bi bi-toggle-on text-success';
                } else {
                    icon.className = 'bi bi-toggle-off text-danger';
                }

                // Notification non-intrusive (toast Bootstrap)
                afficherToast(data.message, data.disponible ? 'success' : 'warning');
                
                // Mise à jour du badge sur la carte produit
                const carte = document.querySelector(`.product-card[data-produit-id="${id}"]`);
                if (carte) {
                    const badge = carte.querySelector('.badge.position-absolute');
                    if (badge) {
                        badge.textContent = data.disponible ? 'En stock' : 'Indisponible';
                        badge.className = `badge ${data.disponible ? 'bg-success' : 'bg-danger'} position-absolute top-0 end-0 m-2`;
                    }
                }
            }
        } catch (error) {
            console.error('Erreur toggle disponibilité:', error);
            afficherToast('Erreur de connexion', 'danger');
        } finally {
            // Réactiver le bouton dans tous les cas
            this.disabled = false;
        }
    });
});

// ============================================================
// GESTION DU STOCK — Boutons +/- sur la page de détail
// ============================================================

document.querySelectorAll('.stock-btn').forEach(btn => {
    btn.addEventListener('click', async function () {
        const url = this.dataset.url;
        const delta = parseInt(this.dataset.delta);
        
        this.disabled = true;

        try {
            const response = await fetch(url, {
                method: 'POST',
                headers: {
                    'X-CSRFToken': window.getCSRFToken(),
                    // Content-Type JSON : le corps sera du JSON
                    'Content-Type': 'application/json',
                },
                // Corps de la requête en JSON : { "delta": 1 } ou { "delta": -1 }
                body: JSON.stringify({ delta }),
            });

            const data = await response.json();

            if (data.success) {
                // Mise à jour du compteur de stock
                const stockValeur = document.getElementById('stock-valeur');
                if (stockValeur) {
                    // Animation de mise à jour
                    stockValeur.style.transform = 'scale(1.3)';
                    stockValeur.style.transition = 'transform 0.2s';
                    stockValeur.textContent = data.stock;
                    setTimeout(() => {
                        stockValeur.style.transform = 'scale(1)';
                    }, 200);
                }

                // Mise à jour du statut en stock/rupture
                const stockStatus = document.getElementById('stock-status');
                if (stockStatus) {
                    if (data.en_stock) {
                        stockStatus.innerHTML = '<i class="bi bi-circle-fill text-success"></i> En stock';
                    } else {
                        stockStatus.innerHTML = '<i class="bi bi-circle-fill text-danger"></i> Rupture';
                    }
                }

                afficherToast(
                    delta > 0 ? `Stock +${delta} → ${data.stock} unités` : `Stock ${delta} → ${data.stock} unités`,
                    'info'
                );
            } else {
                afficherToast(data.error || 'Erreur', 'danger');
            }
        } catch (error) {
            console.error('Erreur modification stock:', error);
            afficherToast('Erreur de connexion', 'danger');
        } finally {
            this.disabled = false;
        }
    });
});

// ============================================================
// TOASTS — Notifications non-intrusives (Bootstrap 5)
// ============================================================

/**
 * Affiche une notification toast Bootstrap.
 * @param {string} message - Texte du message
 * @param {string} type - 'success' | 'warning' | 'danger' | 'info'
 */
function afficherToast(message, type = 'info') {
    // Créer le conteneur si nécessaire
    let container = document.getElementById('toast-container');
    if (!container) {
        container = document.createElement('div');
        container.id = 'toast-container';
        container.className = 'toast-container position-fixed bottom-0 end-0 p-3';
        container.style.zIndex = '1100';
        document.body.appendChild(container);
    }

    // Correspondance type → couleur Bootstrap
    const couleurs = {
        success: 'bg-success text-white',
        warning: 'bg-warning text-dark',
        danger: 'bg-danger text-white',
        info: 'bg-info text-dark',
    };

    const toastEl = document.createElement('div');
    toastEl.className = `toast align-items-center ${couleurs[type] || couleurs.info} border-0`;
    toastEl.setAttribute('role', 'alert');
    toastEl.innerHTML = `
        <div class="d-flex">
            <div class="toast-body fw-semibold">${message}</div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" 
                    data-bs-dismiss="toast"></button>
        </div>
    `;

    container.appendChild(toastEl);

    // Initialiser et afficher via l'API Bootstrap JS
    const toast = new bootstrap.Toast(toastEl, { delay: 3000 });
    toast.show();

    // Supprimer du DOM après la disparition
    toastEl.addEventListener('hidden.bs.toast', () => toastEl.remove());
}
