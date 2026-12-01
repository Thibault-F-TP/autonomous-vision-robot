import math
from urllib import response
import requests
import time
import threading

from src.camera import localisation
from src.camera import central_flag_id
from src.moteurs import controller
from src.moteurs import moteur
from src.moteurs.moteur import state
from src import utils

BASE_URL = "http://[2a09:6847:fa10:1410::287]:3000"
ADMIN_URL = "http://proj103.r2.enst.fr"
ROBOT_TOKEN = "gQCXpkqoOLcFAwcGpDy3J5E9rXCiO7z2"

headers = {
    "Authorization": f"Bearer {ROBOT_TOKEN}",
    "Content-Type": "application/json"
}


class RobotController:

    def __init__(self):
        self.beacons_submitted = False 
        self.current_pos = {"x": 0.0, "y": 0.0}
        self.angle = 270
        self.ctrl  = controller.Controller()

    def get_position(self):
        """Récupérer la position actuelle du robot (triangulation, GPS, etc.)"""
        return { "x":self.current_pos["x"], "y":self.current_pos["y"] }

    def update_position_server(self):
        """Envoyer la position actuelle au serveur"""
        position = self.get_position()
        requests.post(f"{BASE_URL}/robots/me/position", headers=headers, json=position)

    def map_beacons(self):
        """Détecter les balises et retourner leurs positions"""
        flags_positions, angle = localisation.cartographier_drapeaux(self.ctrl, (self.current_pos["x"],self.current_pos["y"]), robot_angle_initial=self.angle, camera_index=0)
        F=[]
        print(flags_positions)
        for flag_id, pos in flags_positions.items():
            F.append({
                "id": str(flag_id),
                "x": int(round(pos[0] * 100)),
                "y": int(round(pos[1] * 100))
            })
        print(F)
        message = requests.post(f"{BASE_URL}/system/beacons", 
                      headers=headers, 
                      json={"beacons": F})
        print(message.json())
        # return [
        #     {"id": "1", "x": 10.5, "y": 20.3},
        #     {"id": "2", "x": 50.0, "y": 30.0},
        #     {"id": "3", "x": 80.5, "y": 15.2}
        # ]

    def navigate_to_beacon(self,beacon_id):
        """Naviguer vers une balise spécifique"""

        info_beacon = requests.get(f"{BASE_URL}/system/beacons/"+str(beacon_id), 
                                   headers=headers) # : ?
        Xcible = info_beacon.json()["x"]
        Ycible = info_beacon.json()["y"]
        xproche, yproche, Theta = utils.rapprocher_balise(Xcible/100,Ycible/100)
        print(f"Nav vers : {Xcible/100},{Ycible/100} -> point proche {xproche},{yproche} avec angle {Theta}")
        
        moteur.aller_a(xproche,yproche)
        print(moteur.state.x,moteur.state.y)
        moteur.tourner(Theta - moteur.state.angle)
        print(moteur.state.angle)
        time.sleep(10)
        print(f"Navigation vers balise: {beacon_id}")

    def capture_beacon(self, beacon_id):
        """Capturer une balise après l'avoir atteinte"""
        closest_id = central_flag_id.central_flag_id()
        print(f"Balise détectée: {closest_id}")

        if beacon_id == closest_id and closest_id is not None:

            #Poster la capture au serveur
            requests.post(f"{BASE_URL}/system/capture/{beacon_id}", headers=headers)

            #Poster la capture au serveur admin
            pos = self.get_position()
            inner = utils.outin(pos["x"],pos["y"])
            sector = utils.sector(pos["x"],pos["y"])
            requests.post(f"{ADMIN_URL}/api/marker?id={beacon_id}&sector={sector}&inner={inner}")
            moteur.danser()
        else :
            print("Autre balise détectée, capture annulée.")


    def run(self):
        print("Running :")
        
        while True:
            
            # check phase
            try:
                response = requests.get(f"{BASE_URL}/system/goal", headers=headers)
                data = response.json()
                goal = data.get("goal")
            except Exception as e:
                print(f"Erreur connection: {e}")
                time.sleep(2)
                continue

            if goal == "idle":
                print("Status: Idle. En attente du démrarrage...")
            
            elif goal == "waiting_for_robots":
                print("Status: Waiting for robots. En attente des autres robots...")

            elif goal == "waiting_for_robots_restart":
                print("Status: waiting for robots restart. Manche terminée, redémarrage...")
                requests.post(f"{BASE_URL}/system/start", headers=headers)
                self.beacons_submitted = False
            
            elif goal == "beacon_mapping":
                if not self.beacons_submitted:
                    print("Status: beacon mapping. Cartographie des balises...")
                    beacons = self.map_beacons()
                    requests.post(f"{BASE_URL}/system/beacons", 
                                headers=headers, 
                                json={"beacons": beacons})
                    self.beacons_submitted = True
                    print(f"Balises soumises: {beacons}")

            elif goal == "beacon_assignment":
                print("Status : beacon assignment. Assignation des balises en cours...")
            
            elif goal == "playing":
                assigned = data.get("assigned_beacons", [])
                print(f"Jeu actif ! Assigned beacons: {assigned}")
                for b_id in assigned:
                    self.navigate_to_beacon(b_id)
                    self.update_position_server()
                    self.capture_beacon(b_id)
                    
                    position, angle = localisation.recherche_position(self.ctrl, camera_index=0)

                    moteur.state.x = position[0]
                    moteur.state.y = position[1] #on met directement à jour dans moteur
                    moteur.state.angle = angle

                    self.current_pos["x"] = position[0]
                    self.current_pos["y"] = position[1]
                    self.angle = angle

        self.update_position_server()

    def start_robot(self):
    
        # 1. Se positionner et trianguler
        print("Positionnement et triangulation...")
        moteur.avancer(1)
        position, angle = localisation.recherche_position(self.ctrl, camera_index=0)

        moteur.state.x = position[0]
        moteur.state.y = position[1] #on met directement à jour dans moteur
        moteur.state.angle = angle

        self.current_pos["x"] = position[0]
        self.current_pos["y"] = position[1]
        self.angle = angle

        self.update_position_server()
        
        # 2. Signaler au serveur que le robot est prêt
        response = requests.post(f"{BASE_URL}/system/start", headers=headers)
        print(f"Robot enregistré: {response.json()}")

        # 3. Lancer la boucle principale
        self.run()

def thread_communication(robot):
    """Envoie la position au serveur toutes les 1ms en tâche de fond."""
    while True:
        curr_x = moteur.state.x
        curr_y = moteur.state.y
        curr_angle = moteur.state.angle

        try:            
            response = requests.post(f"{BASE_URL}/robots/me/position", 
                          headers=headers, 
                          json={"x": curr_x*100, "y": curr_y*100})
            #print("Response serveur robot :", response.json())
            requests.post(f"{ADMIN_URL}/api/pos?x={curr_x*100}&y={curr_y*100}&angle={curr_angle}")
        except Exception as e:
            print(f"Erreur com: {e}")
        
        robot.current_pos["x"] = curr_x
        robot.current_pos["y"] = curr_y
        robot.angle = curr_angle
        
        time.sleep(1)

def main():
        
    robot = RobotController()

    # lancer envoi
    comm_thread = threading.Thread(target=thread_communication, args=(robot,), daemon=True)
    comm_thread.start()

    # lancement robot
    robot.start_robot()

if __name__ == "__main__":
    main()