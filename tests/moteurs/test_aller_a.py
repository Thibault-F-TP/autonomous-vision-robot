from src.moteurs import controller
import time 
from src.moteurs import moteur as m
from math import *

c = controller.Controller()
c.set_motor_shutdown_timeout(2)

def test_aller_a():
    positions_cibles = [(0.5,0.5),(0.5,-0.5),(0.75,0),(0.5,0)]
    for pos in positions_cibles:
        x_cible = pos[0]
        y_cible = pos[1]
        m.aller_a(x_cible,y_cible)
        print("Position cible : ", pos)
        print("Position approx : ", m.get_position_approx())


if __name__ == "__main__":
    test_aller_a()
    c.standby()
    time.sleep(0.5)
    print("Fin du test")