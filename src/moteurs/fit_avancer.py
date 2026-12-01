from math import *
import numpy as np
import scipy as sns 
#ce fichier de test à été utilisé pour étalonner les coeficients de déplacement du robot pour plusieurs distance
# car le coeficient n'est pas le même pour plusieurs distances


liste_distances = [0,0.05,0.1,0.15,0.2,0.3,0.5,0.75, 1.0,1.25]
liste_distance_reel = [0,0.049,0.1,0.15,0.2,0.304,0.504,0.755,1.001,1.251]


f=sns.interpolate.interp1d(liste_distances,liste_distance_reel,kind='cubic')

def facteur_distance(d):
    if d==0:
        return 1
    return d/f(d)

#le test fonctionne avec l'un des membres qui rentre la distance parcouru pour chaque distance, et le fichier renvoie à la fin la liste des valeurs réelles
