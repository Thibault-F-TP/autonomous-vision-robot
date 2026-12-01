from src.moteurs import controller, moteur
from src.camera.utils import trilateration
from src.camera.detection import get_distances_from_frame, detecter_drapeaux_dans_frame, estimer_orientation_robot,  prendre_photo
from src.camera.localisation import recherche_position, cartographier_drapeaux
from src.camera.config import marker_positions

import numpy as np


# TEST 2: CARTOGRAPHIE DRAPEAUX
"""teste la cartographie des drapeaux avec position et 
angle à initialiser ((0,0), 0° par défaut)"""

def test_cartographie_drapeaux(ctrl, camera_index=0):
    print("\nTEST 2: Cartographie des drapeaux")
    robot_angle_initial = 0.0
    robot_angle_initial = float(input("angle initiale :"))
    robot_pos = (0.0,0.0)
    x = float(input("position initiale x :"))
    y = float(input("position initiale y :"))
    robot_pos = (x, y)

    flags_map, angle = cartographier_drapeaux(ctrl, robot_pos, robot_angle_initial, camera_index)
    print(f"Drapeaux détectés: {flags_map}")
    print(f"Angle final : {angle}")

    

# EXECUTION DES TESTS

if __name__ == "__main__":
    ctrl = controller.Controller()
    
    # TEST 2
    test_cartographie_drapeaux(ctrl, camera_index=0)
        
 