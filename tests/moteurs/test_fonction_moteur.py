from src.moteurs import controller
import time 
from team1.src.moteurs import moteur as m
from math import *

c = controller.Controller()
c.set_motor_shutdown_timeout(2)

def test_dance():
    [ticks_gauche,ticks_droite] = m.danser()
    if ticks_droite==ticks_gauche:
        
        print("Le test est validé et le robot est orienté comme à l'origine")

    elif (ticks_droite-ticks_gauche) /ticks_gauche >= 0.01:
        print("Le robot n'est pas centré")

    return print("Ticks gauche = " + str(ticks_gauche) + ";  Ticks droite = "+ str(ticks_droite))

def test_tourner():
    #test tourner gauche de 360
    [ticks_gauche,ticks_droite] = m.tourner(-360)
    print("Test 360 gauche")
    print("Ticks gauche = " + str(ticks_gauche) + ";  Ticks droite = "+ str(ticks_droite))
    if ticks_gauche > 0 and ticks_droite < 0:
        print("Le robot à bien tourner à gauche")
    else:
        print("Erreur dans la direction de rotation")
    
    c.standby()
    time.sleep(2)
    c.standby()

    #test tourner droite de 360
    [ticks_gauche,ticks_droite]=m.tourner(360)
    print("Test 360 droit")
    print("Ticks gauche = " + str(ticks_gauche) + ";  Ticks droite = "+ str(ticks_droite))
    if ticks_gauche < 0 and ticks_droite > 0:
        print("Le robot à bien tourner à droite")
    else:
        print("Erreur dans la direction de rotation")

    c.standby()
    time.sleep(2)
    c.standby()
    return 

def test_avancer():
    distance = 1.5 # en m
    gauche = [0,0,0]
    droite = [0,0,0]
    for i in range(1):
        [ticks_gauche,ticks_droite] = m.avancer(distance)
        c.standby()
        time.sleep(2)
        c.standby()
        gauche[i] = ticks_gauche
        droite[i] = ticks_droite
        if ticks_gauche >=0 or ticks_droite >=0:
            print(ticks_gauche,ticks_droite)
            print("Le robot n'as pas avancé")
    c.standby()
    time.sleep(1)
    c.standby()
    return print(gauche,droite)

if __name__ == "__main__":
    m.init_position()
    test_avancer()
    print("Postion approximée après avancer : ", m.get_position_approx())
    c.standby()
    time.sleep(0.5)
    c.standby()
    test_tourner()
    print("Postion approximée après tourner : ", m.get_position_approx())
    c.standby()
    time.sleep(0.5)
    c.standby()
    test_dance()
    print("Postion approximée après danser : ", m.get_position_approx())
    c.standby()
    time.sleep(0.5)
    print("Fin du test")

    