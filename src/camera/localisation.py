"""
recherche_position() renvoie ((x, y), orientation)
cartographier_drapeaux() renvoie dict: {flag_id: (x, y)}, angle_final
"""
import time
import cv2
import numpy as np
from src.moteurs import moteur
from src.camera.utils import trilateration
from src.camera.detection import prendre_photo, get_distances_from_frame, estimer_orientation_robot, detecter_drapeaux_dans_frame  
from src.camera.config import marker_positions

def recherche_position(ctrl, camera_index=0):
    """
    Fait tourner le robot en prenant des photos à chaque étape.
    Retourne ((x, y), orientation) en mètres et degrés, ou (None, None) si échec.
    """
    orientation = 270
    MAX_TOURS = 2
    STEP_DEG = 20  # degré
    TOTAL_STEPS = int((360 / STEP_DEG) * MAX_TOURS)
    
    dists_collected = {1: 9999.0, 2: 9999.0, 3: 9999.0, 4: 9999.0}
    last_frame_with_marker = None # Frame contenant un marqueur pour l'orientation
  
    try:
        for step in range(TOTAL_STEPS):
            # Robot tourne de STEP_DEG
            moteur.tourner(STEP_DEG)
            orientation += STEP_DEG
            time.sleep(0.2)  # Attendre stabilisation

            # Prendre une photo
            frame = prendre_photo(camera_index)
            
            if frame is not None:
                # Sauvegarder pour debug
                cv2.imwrite(f"testimage{step}.png", frame)
                
                # Extraire les distances
                dists = get_distances_from_frame(frame)
                print(f"Step {step}: {dists}")
                
                for i in dists_collected:
                    if dists[i] is not None:
                        dists_collected[i] = min(dists_collected[i], dists[i])

                # Si cette frame contient un marqueur, la garder pour l'orientation
                """ if any(dists[i] is not None for i in [1, 2, 3, 4]):
                    last_frame_with_marker = frame.copy() """

            # Arrêt anticipé si 3 repères détectés et robot voit un marqueur
            if sum(1 for v in dists_collected.values() if v < 9999.0) >= 3:
                """ if last_frame_with_marker is not None: """
                print("3 repères détectés + marqueur visible → arrêt du scan")
                break

    finally:
        ctrl.standby()

    print(f"Distances collectées: {dists_collected}")

    # Vérifier qu'on a assez de distances valides (au moins 3)
    valid = {k: v for k, v in dists_collected.items() if v < 9999.0}
    if len(valid) < 3:
        print("Impossible d'obtenir la position : trop de repères manquants.")
        return None, None

    # Trilateration avec les 3 repères les plus fiables
    best3 = sorted(valid.items(), key=lambda x: x[1])[:3]
    (ids, rs) = zip(*best3)

    P = [marker_positions[i] for i in ids]
    pos = trilateration(P[0], P[1], P[2], rs[0], rs[1], rs[2])
    print(f"Position estimée (m) : {pos}")
    
    # --- ORIENTATION ---
    """ orientation = None
    if last_frame_with_marker is not None:
        orientation = estimer_orientation_robot(
            last_frame_with_marker,
            (float(pos[0]), float(pos[1])),
            marker_positions)

    if orientation is not None:
        print(f"Orientation estimée du robot: {orientation:.1f}°")
    else:
        print("Impossible d'estimer l'orientation (aucun repère visible)") """

    return (float(pos[0]), float(pos[1])), orientation%360


def cartographier_drapeaux(ctrl, robot_pos, robot_angle_initial=0.0, camera_index=0):
    """
    Fait tourner le robot sur lui-même et détecte les drapeaux (IDs 5-16).
    Calcule leur position absolue dans le repère global.
    
    Args:
        ctrl: Contrôleur du robot
        robot_pos: tuple (x, y) position du robot en mètres dans le repère global
        robot_angle_initial: angle initial du robot en degrés (0 = vers +X)
        camera_index: index de la caméra
    
    Returns:
        dict: {flag_id: (x, y)} positions des drapeaux en mètres
    """
    STEP_DEG = 20  # Rotation par étape
    TOTAL_STEPS = int(360 / STEP_DEG)  # Un tour complet
    
    # Stockage: {flag_id: [(x, y, distance), ...]} pour moyenner
    flags_detections = {}
    
    robot_x, robot_y = robot_pos
    robot_angle_initial = float(robot_angle_initial)
    current_angle = robot_angle_initial  # Angle actuel du robot
    
    try:
        for step in range(TOTAL_STEPS):
            # Rotation du robot
            if step > 0:
                moteur.tourner(STEP_DEG)
                current_angle += STEP_DEG
                time.sleep(0.2)  # Attendre stabilisation
            
            # Prendre une photo
            frame = prendre_photo(camera_index)
            
            if frame is not None:
                # Sauvegarder pour debug (optionnel)
                # cv2.imwrite(f"scan_flags_{step}.png", frame)
                
                # Détection des drapeaux dans cette frame
                detections = detecter_drapeaux_dans_frame(
                    frame, 
                    robot_x, 
                    robot_y, 
                    current_angle
                )
                
                # Stocker les détections
                for flag_id, (x, y, dist) in detections.items():
                    if flag_id not in flags_detections:
                        flags_detections[flag_id] = []
                    flags_detections[flag_id].append((x, y, dist))
            
            print(f"Step {step+1}/{TOTAL_STEPS}, Angle: {current_angle:.1f}°, "
                  f"Drapeaux vus: {len(detections) if frame is not None else 0}")
    
    finally:
        ctrl.standby()
    
    # Moyenner les positions détectées pour chaque drapeau
    flags_positions = {}
    for flag_id, detections_list in flags_detections.items():
        if len(detections_list) > 0:
            # Moyenne simple de toutes les détections
            positions = np.array([(x, y) for x, y, _ in detections_list])
            
            avg_x = np.mean(positions[:, 0])
            avg_y = np.mean(positions[:, 1])
            
            flags_positions[flag_id] = (float(avg_x), float(avg_y))
            print(f"Drapeau {flag_id}: pos=({avg_x:.3f}, {avg_y:.3f})m, "
                  f"détections={len(detections_list)}")
    
    return flags_positions, (current_angle % 360.0)
