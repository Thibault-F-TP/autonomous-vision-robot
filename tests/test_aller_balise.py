import time
from src.moteurs import moteur
from src.moteurs.moteur import state
from src import utils
from src.camera import localisation

if __name__ == "__main__":

    position, angle = localisation.recherche_position(moteur.c, camera_index=0)

    state.x = position[0]
    state.y = position[1]
    #state.angle = angle
    print("Position initiale:", state.x, state.y, state.angle)

    x11, y11 = 57,139
    x5, y5 = -139, 57

    xproche, yproche, Theta = utils.rapprocher_balise(x11/100,y11/100)
    print(f"Nav vers : {x11/100},{y11/100} -> point proche {xproche},{yproche} avec angle {Theta}")
    moteur.aller_a(xproche,yproche)
    print("State apres aller_a :", moteur.state.x, moteur.state.y)
    moteur.tourner(Theta - moteur.state.angle)
    print("Angle apres tourner:", moteur.state.angle)

    xproche, yproche, Theta = utils.rapprocher_balise(x5/100,y5/100)
    print(f"Nav vers : {x5/100},{y5/100} -> point proche {xproche},{yproche} avec angle {Theta}")
    moteur.aller_a(xproche,yproche)
    print("State apres aller_a :", moteur.state.x, moteur.state.y)
    moteur.tourner(Theta - moteur.state.angle)
    print("Angle apres tourner:", moteur.state.angle)
