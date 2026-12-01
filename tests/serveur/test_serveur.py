import threading
import time
import requests
import http.server
from src.serveur import backend

port = 8080
url = f"http://localhost:{port}"

def start_server():
    server = http.server.HTTPServer(("localhost", port), backend.Handler)
    server_thread = threading.Thread(target=server.serve_forever)
    server_thread.daemon = True
    server_thread.start()
    time.sleep(0.5)
    return server

def test_server_reachable():

    try:
        server = start_server()
        
        response = requests.get(f"{url}/status", timeout=2)
        print(f"GET /status, Status: {response.status_code}")
        assert response.status_code == 200
        
        response = requests.post(f"{url}/commandes?Q=true&S=false&D=false&Z=false", timeout=2)
        print(f"POST /commandes (Q=true), Status: {response.status_code}")
        assert response.status_code == 200
        
        # plusieurs touches
        response = requests.post(f"{url}/commandes?Q=true&D=true&Z=false&S=false", timeout=2)
        print(f"POST /commandes (Q=true, D=true), Status: {response.status_code}")
        assert response.status_code == 200
        
        server.shutdown()
        print("Fin des tests")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    test_server_reachable()
