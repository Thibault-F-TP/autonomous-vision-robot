"""calibre la caméra depuis les images_test"""

import cv2
import numpy as np
import glob

# --- CHECKERBOARD SETTINGS ---
checkerboard_size = (4, 3)       # nombre de coins intérieurs
square_size = 0.0037             # en mètres

# critères du sous-pixel
criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)

# préparation des points 3D (z = 0 car c’est un plan)
objp = np.zeros((checkerboard_size[0] * checkerboard_size[1], 3), np.float32)
objp[:, :2] = np.mgrid[0:checkerboard_size[0], 0:checkerboard_size[1]].T.reshape(-1, 2)
objp *= square_size

objpoints = []   # Points 3D
imgpoints = []   # Points image

# --- CHEMIN DES IMAGES A MODIFIER ---
images = glob.glob("images_test/*.jpg")

for fname in images:
    img = cv2.imread(fname)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    ret, corners = cv2.findChessboardCorners(gray, checkerboard_size, None)

    if ret:
        objpoints.append(objp)
        corners2 = cv2.cornerSubPix(gray, corners, (11, 11), (-1, -1), criteria)
        imgpoints.append(corners2)
        print(f"Coins détectés dans : {fname}")
    else:
        print(f"Coins non détectés dans : {fname}")

# --- CALIBRATION ---
ret, camera_matrix, dist_coeffs, rvecs, tvecs = cv2.calibrateCamera(
    objpoints, imgpoints, gray.shape[::-1], None, None
)

print("\n=== Calibration terminée ===")
print("Camera matrix :\n", camera_matrix)
print("Distortion coefficients :\n", dist_coeffs)

# --- SAUVEGARDE ---
np.savez("camera_params.npz",
         camera_matrix=camera_matrix,
         dist_coeffs=dist_coeffs)

print("\nParamètres enregistrés dans camera_params.npz") 