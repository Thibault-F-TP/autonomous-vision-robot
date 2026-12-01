"""données nécessaires à la caméra"""

import numpy as np
import cv2
import cv2.aruco as aruco


# CAMERA & ARUCO
camera_matrix = np.array([
    [2.01152126e+03, 0.00000000e+00, 7.55762377e+02],
    [0.00000000e+00, 2.01462735e+03, 3.93192708e+02],
    [0.00000000e+00, 0.00000000e+00, 1.00000000e+00]
], dtype=np.float32)

dist_coeffs = np.array([
    [-8.58285535e-02, 8.77833256e-01, -6.51437786e-03, -6.18376532e-03, -7.13899528e+00]
], dtype=np.float32)

aruco_dict = aruco.getPredefinedDictionary(aruco.DICT_6X6_50)
parameters = aruco.DetectorParameters()

# tailles (m)
MARKER_SIZE_FLAG = 0.02 / 1.67
MARKER_SIZE_REF = 0.10 / 1.67

# REPERES (EN METRES) 
P1 = np.array([0.0, 1.50])   # repère 1 (m)
P2 = np.array([1.50, 0.0])   # repère 2 (m)
P3 = np.array([0.0, -1.50])  # repère 3 (m)
P4 = np.array([-1.50, 0.0])  # repère 4 (m)

marker_positions = {1: P1, 2: P2, 3: P3, 4: P4}

