import requests
import json
import threading

battery_level=0
POS_XY= (0,0)

global_url="http://proj103.r2.enst.fr" 


def send_position(global_url,x,y):
    """Envoie la position actuelle au serveur de suivi"""
    try:
        
        # Préparer l'URL et les paramètres
        url = global_url+"/api/pos"
        params = {'x': x, 'y': y}
        
        # Envoyer la requête POST
        response = requests.post(url, params=params)
        
        # Vérifier le code de statut
        if response.status_code == 200:
            print(f"Position envoyée avec succès: x={x}, y={y}")
        elif response.status_code == 503:
            print("L'épreuve n'est pas encore démarrée")
        elif response.status_code == 401:
            print("Erreur d'authentification")
        elif response.status_code == 400:
            print(f"Erreur de requête: {response.text}")
        else:
            print(f"Erreur inattendue: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"Erreur lors de l'envoi de la position: {e}")
    
    return

def capture_drapeau(marker_id, sector, inner, global_url):
    """
    Signale la capture d'un drapeau au serveur
    Args:
        marker_id (int): ID du marqueur trouvé (entre 5 et 16)
        sector (str): Secteur où se trouve le marqueur (A à H)
        inner (int): entier valant 1 si le marqueur se trouve sur le cercle intérieur, 0 sinon
    Returns:
        bool: True si la capture a été enregistrée avec succès
    """
    
    try:
        url = global_url+"/api/marker"
        params = {
            'id': marker_id,
            'sector': sector,
            'inner': inner
        }
        
        response = requests.post(url, params=params)
        
        if response.status_code == 200:
            print(f"Drapeau capturé avec succès: ID={marker_id}, Secteur={sector}, Inner={inner}")
            return True
        elif response.status_code == 400:
            print(f"Erreur: Position du drapeau invalide ou drapeau non dans la liste courante")
        elif response.status_code == 503:
            print("L'épreuve n'est pas encore démarrée")
        else:
            print(f"Erreur inattendue: {response.status_code}")
        return False
            
    except requests.exceptions.RequestException as e:
        print(f"Erreur lors de la capture du drapeau: {e}")
        return False

def get_status(global_url):
    """
    Récupère l'état actuel de la course
    Returns:
        dict: Les informations de statut ou None en cas d'erreur
    """
    
    try:
        url = global_url+"/api/status"
        response = requests.get(url)
        
        if response.status_code == 200:
            data = response.json()
            # Afficher les informations importantes
            if data['status'] == 2:
                print("Mode test actif")
            elif data['status'] == 1:
                print("Course en cours")
            else:
                print("Course non démarrée")
                
            # Afficher notre position et le nombre de nos drapeaux
            for pos in data.get('positions', []):
                if pos.get('team') == 1:  #Nous sommes l'équipe 1
                    print(f"Notre position: X={pos['x']}, Y={pos['y']}")
                    print(f"Nombre de drapeaux capturés: {pos['num_markers']}")
            
            # Afficher les drapeaux capturés
            our_markers = [m for m in data.get('markers', []) if m.get('team') == 1]
            if our_markers:
                print("\nNos drapeaux capturés:")
                for marker in our_markers:
                    status = "validé" if marker['valid'] else "en attente de validation"
                    print(f"- Drapeau {marker['id']} (Secteur {marker['sector']}, "
                          f"{'intérieur' if marker['inner'] else 'extérieur'}): {status}")
            
            return data
            
        elif response.status_code == 503:
            print("L'épreuve n'est pas encore démarrée")
        else:
            print(f"Erreur inattendue: {response.status_code}")
        return None
            
    except requests.exceptions.RequestException as e:
        print(f"Erreur lors de la récupération du statut: {e}")
        return None

def get_drapeau(global_url):
    """Récupère la liste des drapeaux cibles depuis le serveur"""
    
    try:
        # Faire la requête GET
        url = global_url+"/api/list"
        response = requests.get(url) #recupere la reponse du serveur
        
        # Vérifier le code de statut
        if response.status_code == 200:
            data = response.json() #convertit la reponse en json en objet python
            markers = data.get('markers', []) # get peremet d'avoir une liste vide si pas de markers contrairement a si on fait data['markers']
            print(f"Drapeaux à capturer : {markers}")
            return markers
        elif response.status_code == 503:
            print("L'épreuve n'est pas encore démarrée")
        elif response.status_code == 401:
            print("Erreur d'authentification")
        else:
            print(f"Erreur inattendue: {response.status_code}")
        return []
            
    except requests.exceptions.JSONDecodeError as e:
        print(f"Erreur de décodage JSON: {e}")
        return []
    except requests.exceptions.RequestException as e:
        print(f"Erreur de connexion: {e}")
        return []
    except Exception as e:
        print(f"Erreur inattendue: {e}")
        return []


