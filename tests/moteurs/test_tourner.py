from src.moteurs import controller
import time 
from src.moteurs import moteur as m
from math import *
import argparse  

c = controller.Controller()
c.set_motor_shutdown_timeout(2)

def test_tourner(angle_test=90):
    print(f"--- DÉBUT DU TEST DE ROTATION : {angle_test}° ---")
    
    # Test tourner gauche
    # On utilise la variable angle_test (en négatif)
    [ticks_gauche, ticks_droite,angle] = m.tourner(angle_test)
    print(f"Test {angle_test} gauche")
    print("Ticks gauche = " + str(ticks_gauche) + ";  Ticks droite = "+ str(ticks_droite))
    
    if ticks_gauche < 0 and ticks_droite > 0:
        print("Le robot a bien tourné à gauche")
    else:
        print("Erreur dans la direction de rotation")
    
    c.standby()
    time.sleep(0.5)
    return 

if __name__ == "__main__":
    # 1. Configuration des arguments console
    parser = argparse.ArgumentParser(description="Script de test des moteurs")
    
    # Argument pour l'angle (optionnel, défaut 360)
    parser.add_argument("--angle", type=int, default=90, help="Angle de rotation en degrés (défaut: 360)")
    
    # Argument pour choisir le type de test (utile si tu ajoutes 'avancer' plus tard)
    parser.add_argument("--action", type=str, default="tourner", choices=["tourner", "avancer"], help="Type de test à effectuer")

    args = parser.parse_args()

    if args.action == "tourner":
        test_tourner(args.angle)
    
    elif args.action == "avancer":
        print("Test avancer non implémenté pour le moment...")
        # test_avancer(args.distance) # Exemple futur
    
    test_tourner(360)
    print("Position approximée finale : ", m.get_position_approx())
    c.standby()
    time.sleep(0.5)
    print("Fin du test")