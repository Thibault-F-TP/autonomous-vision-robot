
from src.moteurs import moteur as moteur
import http.server
import os
from urllib.parse import urlparse, parse_qs
import json
import threading
import time
import subprocess
from src.moteurs.moteur import state


# État des touches clavierS
keysPressed = {'q': False, 's': False, 'd': False, 'z': False}
running = True
global mode_global  
mode_global = 0 # 0 pour manuel, 1 pour auto

# Process pour api.py en mode automatique
api_process = None

def changeMode(mode):
    global mode_global, api_process
    old_mode = mode_global
    mode_global = mode
    
    if mode == 1 and old_mode == 0:  # Passage en mode auto
        print("Activation mode automatique - Lancement api.py")
        try:
            # Chemin vers la racine du projet (où se trouve le dossier src)
            project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
            api_process = subprocess.Popen(
                ['python3', '-m', 'src.api'],
                cwd=project_root
            )
            print(f"api.py lancé avec PID: {api_process.pid}")
            print(f"Répertoire de travail: {project_root}")
        except Exception as e:
            print(f"Erreur lancement api.py: {e}")
            
    elif mode == 0 and old_mode == 1:  # Passage en mode manuel
        print("Activation mode manuel - Arrêt api.py")
        if api_process and api_process.poll() is None:
            api_process.terminate()
            api_process.wait()
            print("api.py arrêté")
        moteur.c.standby()  # Arrêter les moteurs
    

def gestion_moteurs():

    """Thread qui gère les moteurs en continu basé sur les touches"""
    vitesse_precedente = (0, 0)  # Pour éviter d'envoyer la même commande
    derniere_commande = 0  # timestamp de la dernière commande envoyée
    
    while running:
        if mode_global==0:  
            keys_copy = keysPressed.copy()
            
            # Calculer les vitesses moteur basées sur les touches
            vitesse_gauche = 0
            vitesse_droite = 0
            
            # Avancer/Reculer
            if keys_copy['z']:
                vitesse_gauche = -100
                vitesse_droite = -100
            elif keys_copy['s']:
                vitesse_gauche = 100
                vitesse_droite = 100
            
            # Rotation (cumule avec avancer/reculer)
            if keys_copy['q']:
                vitesse_gauche = 50
                vitesse_droite = -50
            elif keys_copy['d']:
                vitesse_gauche = -50
                vitesse_droite = 50
            
            vitesse_actuelle = (vitesse_gauche, vitesse_droite)
            temps_actuel = time.time()
            
            # N'envoyer une commande QUE si la vitesse a changé
            if vitesse_actuelle != vitesse_precedente:
                try:
                    if vitesse_gauche != 0 or vitesse_droite != 0:
                        moteur.c.set_motor_speed(vitesse_gauche, vitesse_droite)
                    else:
                        moteur.c.standby()
                    
                    vitesse_precedente = vitesse_actuelle
                    derniere_commande = temps_actuel
                    
                except Exception as e:
                    print(f"Erreur moteur: {e}")
                    time.sleep(0.5)  # Pause plus longue en cas d'erreur I2C
        else:
            moteur.c.standby()
            time.sleep(2) # Pause plus longue en mode auto            
        time.sleep(0.1)  # 100ms entre vérifications (réduit la charge)

moteur_thread = threading.Thread(target=gestion_moteurs, daemon=True)
moteur_thread.start()
print("Thread moteur démarré...")

# gestion communication
# ========================
x = 0
y = 0

# Serveur HTTP

def str_to_bool(s):
    '''Convertit une chaîne en booléen adapte le code javascript au python'''
    return s.lower() == "true"

class Handler(http.server.SimpleHTTPRequestHandler):
    # Désactiver les logs verbeux pour améliorer les performances
    def log_message(self, format, *args):
        pass  # Ne rien afficher pour chaque requête
    
    def do_GET(self):
        if self.path == "/status":
            # Lire la position depuis robot_state
            x, y, angle = state.x, state.y, state.angle
            
            # Réponse JSON envoyée au front-end
            data = {
                "X": x, 
                "Y": y,
                "angle": angle,
                "mode": mode_global
            }
            response = json.dumps(data).encode()

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(response)

        elif self.path == "/favicon.ico": #stop les erreurs du au favicon
            self.send_response(204)  # Pas de contenu, mais réponse OK
            self.end_headers()


        else:
            # Sert les fichiers statiques (HTML/JS/CSS)
            if self.path == "/":
                self.path = "/index.html"
            return http.server.SimpleHTTPRequestHandler.do_GET(self)

    def do_POST(self):
        if self.path.startswith("/commandes"):
            try:
                params = parse_qs(urlparse(self.path).query)
                
                keysPressed['q'] = str_to_bool(params.get("Q", ["false"])[0])
                keysPressed['s'] = str_to_bool(params.get("S", ["false"])[0])
                keysPressed['d'] = str_to_bool(params.get("D", ["false"])[0])
                keysPressed['z'] = str_to_bool(params.get("Z", ["false"])[0])

                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"OK")

            except Exception as e:
                print("Erreur:", e)
                self.send_error(400)

        elif self.path.startswith("/mode"):
            try:
                params =  urlparse(self.path).query
                if params == '=true':
                    changeMode(1)
                elif params == '=false':
                    changeMode(0)
                else:
                    raise ValueError("Paramètre de mode invalide")
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"OK")

            except Exception as e:
                print('Failed to parse POST ' + str(self.path)+ ': ' + str(e) )
                self.send_error(400)

        else:
            self.send_error(404)



# Démarrage du serveur
def start_server(port=8080):
    global server
    os.chdir(os.path.dirname(__file__))
    print(f"Serveur démarré sur http://robotpi-61.enst.fr:{port}")
    server = http.server.HTTPServer(("", port), Handler)
    server.serve_forever()

if __name__ == "__main__":
    PORT = 8080
    print(f"Serveur de test démarré sur http://robotpi-61.enst.fr:{PORT}")
    server = http.server.HTTPServer(("", PORT), Handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt du serveur...")
        running = False  # Arrête le thread de position
        moteur_thread.join(timeout=1)
        moteur.c.standby()
        print("Moteurs arrêtés.")