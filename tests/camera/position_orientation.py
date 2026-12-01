from src.moteurs import controller, moteur
from src.camera.utils import trilateration
from src.camera.detection import get_distances_from_frame, detecter_drapeaux_dans_frame, estimer_orientation_robot, prendre_photo
from src.camera.localisation import recherche_position, cartographier_drapeaux
from src.camera.config import marker_positions

import numpy as np
import cv2

# TEST 1: LOCALISATION + ORIENTATION
"""teste uniquement la premiere partie renvoyant position et angle"""

def test_localisation_orientation(ctrl, camera_index=0):
    print("\nTEST 1: Localisation + Orientation")
    robot_pos, robot_orientation = recherche_position(ctrl, camera_index)
    print(f"Position robot: {robot_pos}")
    print(f"Orientation robot: {robot_orientation}")




if __name__ == "__main__":
    ctrl = controller.Controller()
    
    # TEST 1
    test_localisation_orientation(ctrl, camera_index=0)
