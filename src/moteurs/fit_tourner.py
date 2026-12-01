from math import *
import numpy as np
import scipy as sns 
#ce fichier de test à été utilisé pour étalonner les coeficients de déplacement du robot pour plusieurs angles
# car le coeficient n'est pas le même pour plusieurs angles

liste_angles = [0,5,10,15,20,30,45,60,75,90,110,130,150,180]
liste_angles_reel = [0,5.5,10.8,15,19,29.5,45,59.6,72,85,105,125,142, 168]

g=sns.interpolate.interp1d(liste_angles,liste_angles_reel,kind='cubic')

def facteur_angle(a):
    if a==0:
        return 1
    return a/g(a)

#le test fonctionne avec l'un des membres qui rentre la distance parcouru pour chaque distance, et le fichier renvoie à la fin la liste des valeurs réelles
