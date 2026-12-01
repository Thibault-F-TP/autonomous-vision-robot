import time
from src.moteurs import moteur
from src.moteurs.moteur import state
from src import utils
from src.camera import localisation

if __name__ == "__main__":

    position, angle = localisation.recherche_position(moteur.c, camera_index=0)
    time.sleep(1)

    state.x = position[0]
    state.y = position[1]
    #state.angle = angle

    x11, y11 = 57,139
    x5, y5 = -139, 57

    xproche, yproche, Theta = utils.rapprocher_balise(x11/100,y11/100)
    time.sleep(1)
    moteur.aller_a(xproche,yproche)
    time.sleep(1)
    moteur.tourner(Theta - moteur.state.angle)
    time.sleep(1)
    xproche, yproche, Theta = utils.rapprocher_balise(x5/100,y5/100)
    time.sleep(1)
    moteur.aller_a(xproche,yproche)
    time.sleep(1)
    moteur.tourner(Theta - moteur.state.angle)
    time.sleep(1)