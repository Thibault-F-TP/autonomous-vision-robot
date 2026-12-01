"""central_flag_id() retourne l'id du drapeau le plus au centre de l'image"""

import cv2
import cv2.aruco as aruco
import numpy as np

# Dictionnaire à utiliser 
aruco_dict = aruco.getPredefinedDictionary(aruco.DICT_6X6_50)
parameters = aruco.DetectorParameters()


def central_flag_id():
    """Retourne l'ID du drapeau le plus proche du centre de l'image, ou None."""
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise RuntimeError("Erreur ouverture caméra")

    # Lire une frame
    ret, frame = cap.read()
    cap.release()  # libérer la caméra immédiatement
    if not ret:
        print("Frame non lue")
        return None

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    corners, ids, _ = aruco.detectMarkers(gray, aruco_dict, parameters=parameters)

    if ids is None:
        print("pas de aruco")
        return None  # aucun marqueur détecté

    h, w = gray.shape
    cx = w / 2  # centre horizontal de l'image

    min_dist_x = float("inf")
    closest_id = None

    for i, marker_id in enumerate(ids.flatten()):
        if not (5 <= marker_id <= 16):
            continue

        pts = corners[i][0]   
        mx = np.mean(pts[:, 0])  
        dx = abs(mx - cx)

        if dx < min_dist_x:
            min_dist_x = dx
            closest_id = marker_id

    print("repère :", closest_id)
    return closest_id






