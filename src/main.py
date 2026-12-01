import src.moteurs.moteur as moteur
import src.communication_suivi.communication_suivi as communication_suivi
#import src.camera.camera as camera
from src.serveur import backend
import threading
import os
import http.server
from time import sleep
from math import acos, sqrt, degrees, atan2, cos, sin, pi

def serveur_commandes():
    backend.start_server(port=8080)

global mode_global, x_approx, y_approx, x_exact, y_exact, angle_r, liste_drapeaux, drapeau_trouve
serveur_thread = threading.Thread(target=serveur_commandes())
serveur_thread.start()
mode_global=0
if mode_global == 1:
    print(f"ok")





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
        x_approx, y_approx, angle_r = moteur.tourner(angle_dep-angle_r)
        communication_suivi.send_position(global_url, x_approx, y_approx)
        print("GOOONE")
        sleep(1)
        x_approx, y_approx, angle_r = moteur.tourner(-angle_dep)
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
            x_approx, y_approx, angle_r = moteur.tourner(angle_dep-angle_r)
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

        

    

# Renvoie les coordonnées et l'angle à tourner pour se positionner face à la balise
def rapprocher_balise(xbalise,ybalise,xi,yi):
	#Calcul du cos et sin
	if sqrt((xbalise)**2+(ybalise)**2) > 1:
		cos = xbalise/1.50
		sin = ybalise/1.50
	#Calcul nouvelles positions
		xcible=round(cos*120)/100
		ycible=round(sin*120)/100
	else:
		xcible = round(xbalise*2*100)/100
		ycible = round(ybalise*2*100)/100
	#calcul de l'angle initial d'arrivé	
	#calcul distance parcourue au carrée
	anglei=degrees(atan2((ybalise-yi),(xbalise-xi)))
    #on calcule l'angle à avoir
	anglecible=degrees(atan2(ybalise,xbalise))
	#angle à tourner
	Theta= anglecible - anglei
	return xcible,ycible, anglei

#Positions balises
inner = [(0.20*cos(3*pi/8), 0.20*sin((3*pi/8))),
         (0.20*cos(pi/8), 0.20*sin((pi/8))),
         (0.20*cos(-pi/8), 0.20*sin(-(pi/8))),
         (0.20*cos(-(3*pi/8)), 0.20*sin(-(3*pi/8)))]         

outer = [(1.5*cos(3*pi/8), 1.5*sin((3*pi/8))),
         (1.5*cos(pi/8), 1.5*sin((pi/8))),
         (1.5*cos(-pi/8),1.5*sin(-pi/8)),
         (1.5*cos(-(3*pi/8)),1.5*sin(-(3*pi/8)))]

