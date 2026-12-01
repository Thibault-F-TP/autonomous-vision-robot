from src.moteurs import controller, moteur
from src.camera.utils import trilateration
from src.camera.detection import get_distances_from_frame, detecter_drapeaux_dans_frame, estimer_orientation_robot, prendre_photo
from src.camera.localisation import recherche_position, cartographier_drapeaux
from src.camera.config import marker_positions

import numpy as np

# TEST 3: CARTOGRAPHIE COMPLETE

def test_cartographie_complete(ctrl, camera_index=0):
    """ Fonction 2 en 1: localise le robot puis cartographie les drapeaux.
    Returns: position_robot, angle, carte_drapeaux)
    """
    print("ÉTAPE 1: Localisation du robot avec orientation")
    
    robot_pos, robot_orientation = recherche_position(ctrl, camera_index)
    
    if robot_pos is None:
        print("Échec de la localisation du robot.")
        return None, None, {}
    
    # Si orientation inconnue, utiliser 0 par défaut (avec avertissement)
    if robot_orientation is None:
        print("Orientation inconnue, utilisation de 0° par défaut")
        robot_orientation = 0.0
    
    print(f"\nRobot localisé à: ({robot_pos[0]:.3f}, {robot_pos[1]:.3f}) m")
    print(f"Orientation: {robot_orientation:.1f}°")
    
    print("\n")
    print("ÉTAPE 2: Cartographie des drapeaux")
    
    flags_map, angle = cartographier_drapeaux(
        ctrl, 
        robot_pos, 
        robot_angle_initial=robot_orientation,
        camera_index=camera_index
    )
    
    print("\n")
    print("RÉSULTATS FINAUX")
    print(f"Position robot: ({robot_pos[0]:.3f}, {robot_pos[1]:.3f}) m")
    print(f"Orientation robot: {angle:.1f}°")
    print(f"Drapeaux détectés: {len(flags_map)}")
    for flag_id, (x, y) in sorted(flags_map.items()):
        print(f"  - Drapeau {flag_id:2d}: ({x:6.3f}, {y:6.3f}) m")
    
    return robot_pos, angle, flags_map



if __name__ == "__main__":
    ctrl = controller.Controller()
    
    test_cartographie_complete(ctrl, camera_index=0)
