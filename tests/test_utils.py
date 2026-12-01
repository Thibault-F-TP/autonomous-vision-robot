import src.utils
import src.moteurs.moteur as moteur

def calcul_position_cible(xbalise, ybalise, xi, yi):
    xcible, ycible, Theta = src.utils.rapprocher_balise(xbalise, ybalise, xi, yi)
    return xcible, ycible, Theta

if __name__ == "__main__":
    # Exemple d'utilisation
    xbalise = 0.2  # Position x de la balise
    ybalise = 0  # Position y de la balise
    xi = 1.5       # Position x actuelle du robot
    yi = 0       # Position y actuelle du robot

    xcible, ycible, Theta = calcul_position_cible(xbalise, ybalise, xi, yi)
    print(f"Position cible: ({xcible}, {ycible}), Angle à tourner: {Theta} degrés")