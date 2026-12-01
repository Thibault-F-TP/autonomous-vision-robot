# Documentation moteur
### Sources externes
Le fichier controller.py contient toute les fonctions de base pour faire tourner les 2 moteurs
#### Fonctions utilisées
Les principales fonctions utiles sont :
    - get_raw_encoder_ticks() (permet d'obtenir les ticks de déplacement)
    - standby() (permet au robot de rester statiques)
    - sleep() (permet au robot de rester dans l'état et le mouvement actuel)
    - set_motor_speed() (modifie la vitesse du robot (pourcentage de la vitesse max))
### Description des solutions utilisées
Les calculs de positions sont réalisés avec les ticks

Le code controle en continue que l'écart entre les 2 moteurs restes très faible, et modifie en fonction les coeficients afin que la trajectoire soit la plus droite possible

Nous avons aussi ajouté une phase d'accélération et de décélération pour que les ticks soient le plus précis possibles et qu'il n'y ait pas de glissement au début où à la fonction

la concéquence de ces modifications, est que le coeficient permetant de passer des ticks à la distances réelle n'est plus linéaire en fonction de la distance

Nous avons donc approximer ce coeficient idéal par un polynome, en étalonant le robot sur une vingtaine de valeurs (fit_avancer et fit_tourner)

Pour le calcul des différents mouvements lors de l'étape autonome, nous avons utilisé un système de coordonnées quartesienne et une direction dans un repére fixe par rapport au robot et en translation par rapport à repére de l'évaluation

La fonction utilisé est aller_a, qui utilise avancer et tourner, et mets à jour en continue les informations de positions et de direction du robot en calculant la position depuis la dernière localisation donnée par la caméra


