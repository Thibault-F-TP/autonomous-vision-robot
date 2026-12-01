# Front end

## 1. Lancer le front end
Le front end se lance automatiquement en même temps que le thread serveur principal. Une fois démarré, l'adresse du serveur est affichée dans le terminal, généralement `http://robotpi-61.enst.fr:8080`. 

Pour accéder au front end depuis un navigateur, il suffit de copier cette adresse et de la coller dans la barre d'adresse. L'interface se charge alors avec tous les éléments nécessaires pour contrôler et visualiser l'état du robot. L'interface web est alors simple d'utilisation et s'inspire des commandes utilisés dans les jeux videos.

## 2. Modifier le style du site
Toutes les modifications de style et d'apparence du site web se réalisent dans le fichier `main.css`, disponible dans le dossier `src/serveur/`. 

Ce fichier CSS contrôle :
- **Couleurs** : Les thèmes de couleur de l'interface
- **Typographie** : Les polices et tailles de texte
- **Mise en page** : L'organisation et l'espacement des éléments
- **Boutons et contrôles** : L'apparence des boutons de commande et des zones interactives
- **Responsive design** : L'adaptation de l'interface à différentes résolutions d'écran

Pour modifier le style, ouvrez simplement le fichier `main.css` sur Visual studio ou autre. Les changements seront appliqués automatiquement au rechargement de la page dans le navigateur (il peut être nécessaire de vider le cache du navigateur pour voir les changements immédiatement **Ctrl+Maj+R**).

