# Module Camera

## Description
Ce module permet de :
- Localiser le robot via des marqueurs ArUco
- Estimer son orientation
- Cartographier des drapeaux

## Structure
- `config.py` : constantes, matrices caméra, positions repères
- `utils.py` : fonctions utilitaires (`trilateration`)
- `detection.py` : prendre photo, détection de marqueurs, estimation orientation, détection drapeaux
- `localisation.py` : localisation robot, cartographie complète

## Bibliothèques requises
- Python
- numpy
- opencv-python
- opencv-contrib-python (pour ArUco)
- math
- time
- src.moteurs