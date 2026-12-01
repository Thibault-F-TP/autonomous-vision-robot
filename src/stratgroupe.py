import src.moteurs.moteur as moteur
import src.communication_suivi.communication_suivi as communication_suivi
import src.camera.localisation as camera
import src.camera.central_flag_id as capture
from src.serveur import backend
import threading
import os
import http.server
from math import acos, sqrt, degrees, atan2, cos, sin, pi
import requests
import time

BASE_URL = "http://[2a09:6847:fa10:1410::287]:3000"
ROBOT_TOKEN = "ROBOT_TOKEN_1"

headers = {
    "Authorization": f"Bearer {ROBOT_TOKEN}",
    "Content-Type": "application/json"
}
global mode, x_approx, y_approx, x_exact, y_exact, angle_r, liste_drapeaux, drapeau_trouve
serveur_thread = threading.Thread(target=serveur_commandes)
serveur_thread.start()
serveur_commandes()
if mode == 1:
    auto_mode()
elif mode == 0:
    print("Mode manuel activé.")
    
def serveur_commandes():
    backend.start_server(port=8080)

# Renvoie les coordonnées et l'angle à tourner pour se positionner face à la balise
def rapprocher_balise(xbalise,ybalise,xi,yi):
	#Calcul du cos et sin
	cos = xbalise/1.50
	sin = ybalise/1.50
	#Calcul nouvelles positions
	xcible=round(cos*130)/100
	ycible=round(sin*130)/100
	#calcul de l'angle initial d'arrivé	
	#calcul distance parcourue au carrée
	d=sqrt((xbalise-xi)**2+(ybalise-yi)**2)
	anglei=degrees(atan2((ybalise-yi),(xbalise-xi)))
    #on calcule l'angle à avoir
	anglecible=degrees(atan2(ybalise,xbalise))
	#angle à tourner
	Theta= anglecible - anglei
	return xcible,ycible,Theta

### Fonctions du robot type API:
def get_position():
    global x_exact, y_exact, angle_r
    """Récupérer la position actuelle du robot (triangulation, GPS, etc.)"""
    (x_exact,y_exact),angle_r = recherche_position(ctrl, camera_index=0)

    return {"x": x_exact, "y": y_exact}

def update_position():
    """Envoyer la position actuelle au serveur"""
    position = get_position()
    requests.post(f"{BASE_URL}/robots/me/position", headers=headers, json=position)

def map_beacons():
    """Détecter les balises et retourner leurs positions"""
    flags_positions = camera.cartographier_drapeaux(ctrl, robot_pos, robot_angle_initial=0.0, camera_index=0)
    F=[]
    for i in flags_positions:
        F.append({"id": i, "x": flags_positions[i][0], "y": flags_positions[i][1]})
    return F

def navigate_to_beacon(beacon_id):
    global x_exact, y_exact, angle_r
    """Naviguer vers une balise spécifique"""
    info_beacon=requests.get(f"{BASE_URL}/system/beacons/:"+str(beacon_id), headers=headers, json=position)
    Xcible=info_beacon[x]
    Ycible=info_beacon[y]
    xproche,yproche,Theta=rapprocher_balise(Xcible,Ycible,x_exact, y_exact)
    moteur.aller_a(xproche,yproche)
    print(f"Navigation vers balise: {beacon_id}")

def capture_beacon(beacon_id):
    """Capturer une balise après l'avoir atteinte"""
    closest_id=capture.central_flag_id()
    if beacon_id == closest_id :
        response = requests.post(f"{BASE_URL}/system/capture/{beacon_id}", headers=headers)
    else :

    return response.json()

### implémentation stratégie de groupe
def start_robot():
    
    # 1. Se positionner et trianguler
    print("Positionnement et triangulation...")
    update_position()

    # 2. Signaler au serveur que le robot est prêt
    response = requests.post(f"{BASE_URL}/system/start", headers=headers)
    print(f"Robot enregistré: {response.json()}")

    # 3. Lancer la boucle principale
    main_loop()

def main_loop():
    beacons_submitted = False

    while True:
        update_position()

        response = requests.get(f"{BASE_URL}/system/goal", headers=headers)
        goal_data = response.json()
        goal = goal_data["goal"]

        if goal == "idle":
            print("En attente du démarrage...")

        elif goal == "waiting_for_robots":
            print("En attente des autres robots...")

        elif goal == "waiting_for_robots_restart":
            print("Manche terminée, redémarrage...")
            requests.post(f"{BASE_URL}/system/start", headers=headers)
            beacons_submitted = False

        elif goal == "beacon_mapping" and not beacons_submitted:
            print("Cartographie des balises...")
            beacons = map_beacons()
            requests.post(
                f"{BASE_URL}/system/beacons",
                headers=headers,
                json={"beacons": beacons}
            )
            print(f"Balises soumises: {beacons}")
            beacons_submitted = True

        elif goal == "beacon_assignment":
            print("Assignation des balises en cours...")

        elif goal == "playing":
            print("Jeu actif!")
            assigned_beacons = goal_data.get("assigned_beacons", [])
            for beacon_id in assigned_beacons:
                navigate_to_beacon(beacon_id)
                update_position()
                capture_beacon(beacon_id)
                print(f"Balise {beacon_id} capturée!")

        time.sleep(0.5)

'''
def auto_mode():
    
    drapeau_trouve = False
    global_url = "http://proj103.r2.enst.fr"
    status = communication_suivi.get_status(global_url)

    while(not status or status['status'] != 1):
        status = communication_suivi.get_status(global_url)
    liste_drapeaux = communication_suivi.get_drapeau(global_url)
    liste_drapeaux = [{'id': 5, 'sector': 'A'}, {'id': 6, 'sector': 'B'}]  #placeholder
    moteur.init_position(1.50,0,180) 
    moteur.avancer(1) # positionnement initial
    #x_approx, y_approx = camera.m2_marker_rasp() #update position_exacte
    x_approx, y_approx, angle_r = 1.85,-0.25,180  #placeholder
    #Drapeau au centre
    indice_drapeau = 0
    id_drapeau = liste_drapeaux[indice_drapeau]['id']
    indice_deplacement = 0
    while(not drapeau_trouve):
        x_dep, y_dep, angle_dep = rapprocher_balise(inner[indice_deplacement][0],inner[indice_deplacement][1], x_approx, y_approx)
        print("Aller a, tourner de", x_dep,y_dep,angle_dep)
        x_approx, y_approx, angle_r = moteur.aller_a(x_dep, y_dep)
        communication_suivi.send_position(global_url, x_approx, y_approx)
        print("GOOONE")
        sleep(1)
        #x_approx, y_approx, angle_r = moteur.tourner(-angle_dep)
        print("depl fini")
        #id_drapeau_courant = camera.detecter_drapeau()
        id_drapeau_courant = -1  #placeholder
        print("renitialisation du if courant")
        if(id_drapeau == id_drapeau_courant):
            success = communication_suivi.capture_drapeau(liste_drapeaux[indice_drapeau]['id'], liste_drapeaux[indice_drapeau]['sector'],1, global_url)
            print("Drapeau capturé")
            success = True  #placeholder
            if(success):
                drapeau_trouve = True
        else:
            indice_deplacement += 1 #on passe au point de déplacement suivant
            print("incrémentation")
    #x_approx, y_approx = camera.m2_marker_rasp()
    for indice_drapeau in range(1, len(liste_drapeaux)):
        indice_deplacement = 0
        id_drapeau = liste_drapeaux[indice_drapeau]['id']
        while(not drapeau_trouve):
            x_dep, y_dep, angle_dep = rapprocher_balise(outer[indice_deplacement],outer[indice_deplacement], x_approx, y_approx)
            x_approx, y_approx, angle_r = moteur.aller_a(x_dep, y_dep)
            x_approx, y_approx, angle_r = moteur.tourner(angle_dep)
            #id_drapeau_courant = camera.detecter_drapeau()
            if(id_drapeau == id_drapeau_courant):
                #success = communication_suivi.capture_drapeau(liste_drapeaux[id_drapeau]['id'], liste_drapeaux[id_drapeau]['sector'], 0, global_url)
                success = True  #placeholder
                print("Drapeau capturé")
                if(success):
                    drapeau_trouve = True
                else:
                    indice_deplacement += 1 #on passe au point de déplacement suivant
        #x_approx, y_approx = camera.m2_marker_rasp()
'''

'''
A chaque nouvelle vague (tant que l'épreuve n'est pas terminée)

    Demander au serveur de suivi quels sont les drapeaux à capturer
    si on est à p_M1 :
        si on doit capturer M1 :
            - on s'assure que M1 est en face de la caméra (sinon se mettre en face... : potentiel problème si on ne trouve pas le drapeau)
            - capture_marker(M1)
        si on doit capturer M2 :
            - aller à p_M2
            - on s'assure que M2 est en face de la caméra 
            - capture_marker(M2)
        (stop : on reste à notre position)
    sinon si on est à p_M2 :
        si on doit capturer M2 :
            - on s'assure que M2 est en face de la caméra 
            - capture_marker(M2)
        si on doit capturer M1 :
        (stop : on reste à notre position)
            - aller à p_M1
            - on s'assure que M1 est en face de la caméra 
            - capture_marker(M1)
    (au cas où un robot serait down:
    Tant que le serveur de gestion n'a pas dit "Vague réussie":
        Demander au serveur de gestion si on doit capturer un autre drapeau "M0"
        Si on doit capturer M0 :
            - aller à p_M0 (attention aux collisions + si le robot qui est down est arrêté à la position de capture, il faut le pousser avec le nouveau robot...)
            - on s'assure que M0 est en face de la caméra 
            - capture_marker(M0)
    Aller à p_M1 ou p_M2 si on y est pas déjà (le plus proche si pas de collision)
    )
    Tant que le serveur de gestion n'a pas dit "Vague suivante":
        attendre

'''
