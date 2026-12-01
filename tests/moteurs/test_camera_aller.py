from camera import localisation
import moteur
from math import *




def test():
    c = moteur.controller.Controller()
    c.set_motor_shutdown_timeout(2)
    position, angle = localisation.recherche_position(c, camera_index=0)
    print("Position détectée : ", position)
    print("Angle détecté : ", angle)
    c.standby()
    moteur.aller_a(0.5,0.5)
    moteur.aller_a(0.5,-0.5)