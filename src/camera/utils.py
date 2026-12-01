import numpy as np

def trilateration(P1, P2, P3, r1, r2, r3):
    """
    Calcule la position (x,y) à partir de 3 distances r1,r2,r3.
    Toutes les entrées (P et r) doivent être dans la même unité (ici m).
    """
    ex = (P2 - P1) / np.linalg.norm(P2 - P1)
    i = np.dot(ex, (P3 - P1))
    temp = (P3 - P1) - i * ex
    ey = temp / np.linalg.norm(temp)

    d = np.linalg.norm(P2 - P1)
    j = np.dot(ey, (P3 - P1))

    x = (r1**2 - r2**2 + d**2) / (2*d)
    y = (r1**2 - r3**2 + i**2 + j**2 - 2*i*x) / (2*j)

    final_pos = P1 + x * ex + y * ey
    return final_pos