// Fonction pour mettre à jour le statut
function updateStatus() {
    fetch('/status')
        .then(response => response.json())
        .then(data => {
            document.getElementById('position-x').textContent = data.X;
            document.getElementById('position-y').textContent = data.Y;
        })
        .catch(err => console.error("Erreur de récupération du statut:", err));
}

// Mise à jour initiale et toutes les secondes
updateStatus();
setInterval(updateStatus, 1000);

// Envoie une commande au serveur Python
function sendCommand(Q_val, S_val, D_val, Z_val) {
    fetch(`/commandes?Q=${Q_val}&S=${S_val}&D=${D_val}&Z=${Z_val}`, {
        method: 'POST'
    }).catch(err => console.error("Erreur d'envoi:", err));
}

// État des touches
const keysPressed = {'q': false, 's': false, 'd': false, 'z': false};

// Gestion clavier
document.addEventListener('keydown', (e) => {
    const key = e.key.toLowerCase();
    if (key in keysPressed) {
        keysPressed[key] = true;
        handleMovement();
    }
});

document.addEventListener('keyup', (e) => {
    const key = e.key.toLowerCase();
    if (key in keysPressed) {
        keysPressed[key] = false;
        handleMovement();
    }
});

// Gestion boutons HTML
function setupButton(id, key) {
    const btn = document.getElementById(id);
    btn.addEventListener('mousedown', () => {
        keysPressed[key] = true;
        handleMovement();
    });
    btn.addEventListener('mouseup', () => {
        keysPressed[key] = false;
        handleMovement();
    });
    btn.addEventListener('mouseleave', () => {
        keysPressed[key] = false;
        handleMovement();
    });
}

// Initialisation des boutons
setupButton('btn-up', 'z');
setupButton('btn-left', 'q');
setupButton('btn-down', 's');
setupButton('btn-right', 'd');

// Envoi des états actuels au serveur
function handleMovement() {
    sendCommand(keysPressed['q'], keysPressed['s'], keysPressed['d'], keysPressed['z']);
}

//gestion du focus pour le rendu visuel

// Mapping touches ↔ boutons
const keyMap = {
    'z': 'btn-up',
    's': 'btn-down',
    'q': 'btn-left',
    'd': 'btn-right'
};

// État des touches
const keysPressed_visuelle = { 'z': false, 's': false, 'q': false, 'd': false };

// Fonction pour mettre à jour le focus et la classe active
function updateButtonFocus() {
    // On enlève le focus et la classe active de tous les boutons
    Object.values(keyMap).forEach(id => {
        const btn = document.getElementById(id);
        btn.classList.remove('active');
    });

    // On ajoute le focus et active uniquement sur les touches actuellement pressées
    for (const key in keysPressed_visuelle) {
        if (keysPressed_visuelle[key]) {
            const btn = document.getElementById(keyMap[key]);
            btn.classList.add('active');
            btn.focus({ preventScroll: true }); // focus visuel sans scroll
        }
    }
}

// Gestion clavier
document.addEventListener('keydown', e => {
    const key = e.key.toLowerCase();
    if (keyMap[key]) {
        keysPressed_visuelle[key] = true;
        updateButtonFocus();
    }
});

document.addEventListener('keyup', e => {
    const key = e.key.toLowerCase();
    if (keyMap[key]) {
        keysPressed_visuelle[key] = false;
        updateButtonFocus();
    }
});

// Permet de basculer l'affichage entre mode manuel et automatique

function toggleModeDisplay(isAutoMode) {
    if (isAutoMode) {
        // Masquer contrôles manuels
        document.getElementById('manual-controls').style.display = 'none';
        // Afficher panel auto
        document.getElementById('auto-mode-panel').style.display = 'block';
        
        // ✅ FORCER LE REDIMENSIONNEMENT DU CANVAS
        setTimeout(() => {
            const container = document.getElementById('vision-container');
            const canvas = document.getElementById('vision');
            
            // Forcer les bonnes dimensions
            canvas.width = container.clientWidth;
            canvas.height = container.clientHeight;
            
            console.log('Canvas forcé à:', canvas.width, 'x', canvas.height);
            
            // Déclencher un nouveau dessin
            if (typeof resizeCanvas === 'function') {
                resizeCanvas();
            }
        }, 100);
        
    } else {
        // Afficher contrôles manuels
        document.getElementById('manual-controls').style.display = 'block';
        // Masquer panel auto
        document.getElementById('auto-mode-panel').style.display = 'none';
    }
}

// Envoie de l'info pour mode manuel (False car case pas cochée) ou automatique (True car case cochée)
document.getElementById('mode').addEventListener('change', () => {
    const etat = document.getElementById('mode').checked;
    fetch(`/mode?=${etat}`, {
        method: 'POST'
    }).catch(err => console.error("Erreur d'envoi:", err));
    toggleModeDisplay(etat);
});
