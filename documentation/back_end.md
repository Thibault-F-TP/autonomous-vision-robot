# Back End

## 1. Réception des commandes depuis le site web

Le serveur local est créé à l’aide du module standard *http.server* de Python.  
Il permet d’écouter les requêtes HTTP envoyées par la page web du robot.

Pour intercepter les requêtes *POST* provenant du front-end (JavaScript),  
on utilise une classe personnalisée héritée de *http.server.SimpleHTTPRequestHandler*.

Les paramètres de chaque requête sont ensuite analysés à l’aide du module *urllib.parse*,  
ce qui permet d’extraire les informations envoyées par le site web (par exemple l’état des touches Z, Q, S, D).

Ces informations sont utilisées pour maintenir un dictionnaire contenant l’état courant des touches du clavier,  
indiquant quelles directions sont actuellement actives.

Ces états seront ensuite utilisés pour calculer la vitesse et la direction à appliquer aux moteurs du robot.  
Dans cette version de test, les vitesses sont simplement affichées dans la console pour vérification.

