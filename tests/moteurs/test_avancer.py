from src.moteurs import controller
import time 
from src.moteurs import moteur as m
from math import *
import argparse 

c = controller.Controller()
c.set_motor_shutdown_timeout(2)

def test_avancer(distance):
    print(f"--- DÉBUT DU TEST : AVANCER DE {distance}m ---")

    ticks = m.avancer(distance)
    
    c.standby()
    time.sleep(2)

    c.standby()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Script de test pour avancer")
    parser.add_argument("distance", type=float, help="Distance à parcourir en mètres (ex: 1.5)")
    args = parser.parse_args()

    test_avancer(args.distance)
    
    
    print("Position approximée après avancer : ", m.get_position_approx())
    c.standby()
    time.sleep(0.5)
    print("Fin du test")