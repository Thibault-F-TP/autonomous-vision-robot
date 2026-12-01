"""
prendre_photo: prend une photo et la retourne
get_distances_from_frame: renvoie un dict {1: r1, 2: r2, 3: r3, 4: r4} en mètres ou None
estimer_orientation_robot: renvoie l'angle du robot en degrés (0 = vers +X) ou None
detecter_drapeaux_dans_frame : détecte drapeaux (IDs 5-16) + leur position 
                               dict: {flag_id: (x_absolue, y_absolue, distance)}
"""
import cv2
import math
import numpy as np
import time 
import cv2.aruco as aruco
from .config import (
    aruco_dict, parameters,
    camera_matrix, dist_coeffs,
    MARKER_SIZE_REF, MARKER_SIZE_FLAG
)

def prendre_photo(camera_index=0):
    """
    Prend une photo et la retourne.
    """
    cap = cv2.VideoCapture(camera_index)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    if not cap.isOpened():
        raise RuntimeError("Impossible d'ouvrir la caméra")
    
    # Vider le buffer et prendre une photo fraîche
    ret, frame = cap.read()
    time.sleep(0.05)
    ret, frame = cap.read()
    
    cap.release()
    
    if ret and frame is not None:
        return frame
    return None


def get_distances_from_frame(frame):
    """
    Analyse la frame et renvoie un dict {1: r1, 2: r2, 3: r3, 4: r4} en mètres.
    Si un repère non détecté -> valeur None.
    """
    d = {1: None, 2: None, 3: None, 4: None}

    if frame is None:
        return d

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    corners, ids, _ = aruco.detectMarkers(gray, aruco_dict, parameters=parameters)
    if ids is None:
        return d

    # Pour chaque marqueur détecté, estimer la pose si c'est un repère (1-4)
    for i, marker_id in enumerate(ids.flatten()):
        if marker_id not in [1, 2, 3, 4]:
            continue
        rvecs, tvecs, _ = aruco.estimatePoseSingleMarkers([corners[i]], MARKER_SIZE_REF, camera_matrix, dist_coeffs)
        tvec = tvecs[0][0]
        d[marker_id] = float(np.linalg.norm(tvec))

    print(d)
    return d


def estimer_orientation_robot(frame, robot_pos, marker_positions):
    """
    Estime l'orientation du robot en utilisant un repère de référence visible.
    
    Args:
        frame: Image capturée
        robot_pos: (x, y) position du robot en mètres
        marker_positions : dict des positions des repères {1: P1, 2: P2, ...}
    
    Returns:
        float : angle du robot en degrés (0 = vers +X) ou None si échec
    """
    if frame is None:
        return None
    
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    corners, ids, _ = aruco.detectMarkers(gray, aruco_dict, parameters=parameters)
    
    if ids is None:
        return None
    
    robot_x, robot_y = robot_pos
    
    # Chercher un repère de référence (IDs 1-4)
    for i, marker_id in enumerate(ids.flatten()):
        if marker_id not in [1, 2, 3, 4]:
            continue
        
        # Position connue du repère dans le repère global
        marker_global_pos = marker_positions[marker_id]
        
        # Estimer la pose pour obtenir la position relative dans le repère caméra
        rvecs, tvecs, _ = aruco.estimatePoseSingleMarkers(
            [corners[i]], 
            MARKER_SIZE_REF, 
            camera_matrix, 
            dist_coeffs
        )
        tvec = tvecs[0][0]
        
        # Angle où le repère devrait être vu (angle théorique)
        dx_global = marker_global_pos[0] - robot_x
        dy_global = marker_global_pos[1] - robot_y
        angle_theorique = math.degrees(math.atan2(dy_global, dx_global))
        
        # Angle où le repère est effectivement vu dans la caméra
        angle_camera = math.degrees(math.atan2(tvec[0], tvec[2]))
        
        # L'orientation du robot est la différence
        orientation_robot = angle_theorique - angle_camera
        
        # Normaliser entre 0 et 360
        orientation_robot = orientation_robot % 360
        
        print(f"Orientation estimée via repère {marker_id}: {orientation_robot:.1f}°")
        return orientation_robot
    
    return None


def detecter_drapeaux_dans_frame(frame, robot_x, robot_y, robot_angle_deg):
    """
    Détecte les drapeaux (IDs 5-16) dans une frame et calcule leur position absolue.
    
    Args:
        frame: Image OpenCV
        robot_x, robot_y: Position du robot en mètres
        robot_angle_deg: Angle du robot en degrés (orientation de sa caméra)
    
    Returns:
        dict: {flag_id: (x_absolue, y_absolue, distance)}
    """
    detections = {}
    
    if frame is None:
        return detections
    
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    corners, ids, _ = aruco.detectMarkers(gray, aruco_dict, parameters=parameters)
    
    if ids is None:
        return detections
    
    for i, marker_id in enumerate(ids.flatten()):
        # Ne traiter que les drapeaux (IDs 5-16)
        if marker_id < 5 or marker_id > 16:
            continue
        
        # Estimer la pose du marqueur
        rvecs, tvecs, _ = aruco.estimatePoseSingleMarkers(
            [corners[i]], 
            MARKER_SIZE_FLAG, 
            camera_matrix, 
            dist_coeffs
        )
        
        # tvec = [x, y, z] dans le repère caméra
        # x: droite, y: bas, z: profondeur
        tvec = tvecs[0][0]
        
        # Distance et angle relatif au robot
        distance = float(np.linalg.norm(tvec))
        angle_relatif_cam = math.atan2(tvec[0], tvec[2])  # angle horizontal
        
        # Angle absolu dans le repère global
        angle_absolu_rad = math.radians(robot_angle_deg) + angle_relatif_cam
        
        # Position absolue du drapeau
        flag_x = robot_x + distance * math.cos(angle_absolu_rad)
        flag_y = robot_y + distance * math.sin(angle_absolu_rad)
        
        detections[marker_id] = (flag_x, flag_y, distance)
    
    return detections