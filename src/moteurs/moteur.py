from src.moteurs import controller
from src.moteurs import fit_avancer
from src.moteurs import fit_tourner
import time 
from math import *


# Position approximative du robot en cm, l'angle est par rapport à l'axe 
# Ox dans le sens horaire en degré

class RobotState:
    def __init__(self):
        self.x = 0.0
        self.y = 0.0
        self.angle = 270.0  

state = RobotState()
c = controller.Controller()

c.set_motor_shutdown_timeout(10)


diametre_roue = 0.0642 #m 
largeur_demie_roue = 1.335*0.01 #m
distance_roues = 13.36*0.01 #m
circonference_roues = pi*diametre_roue #m
gear_ratio = 120 #tours moteur/tour roues
ticks_by_turn = gear_ratio*8*4 # car 8 pôles et 4 fronts


def vitesse_meters_to_ticks(v):
    return v*gear_ratio/circonference_roues

vitesse_reelle = 0.05 #(m/s)
vitesse_ticks = round(vitesse_meters_to_ticks(vitesse_reelle)) #ticks/centième de s
vitesse_reelle_rotation = 0.05 #(m/s)
vitesse_ticks_rotation = round(vitesse_meters_to_ticks(vitesse_reelle_rotation))

def m_to_ticks(distance):
    return round(distance*ticks_by_turn/circonference_roues)

def angle_to_ticks(angle):
    rayon = distance_roues/2
    distance = radians(angle)*rayon
    return m_to_ticks(distance)

MIN_SPEED = vitesse_ticks // 10 

def diff_wraparound(current, ref):
    diff = current - ref
    if diff < -32768:      # Wraparound vers le haut
        diff += 65536
    elif diff > 32768:     # Wraparound vers le bas
        diff -= 65536
    return diff

def get_ticks(ticks_initiaux):
    ticks_actuel = list(c.get_raw_encoder_ticks()) 
    values = [diff_wraparound(ticks_actuel[0], ticks_initiaux[0]), diff_wraparound(ticks_actuel[1], ticks_initiaux[1])]
    return values


def avancer(distance): #en m
    print(f"avancer de {distance} m")
    while distance > 1.25:
        avancer(1.25)
        distance -= 1.25
    theta = radians(state.angle)
    x_ancien = state.x
    y_ancien = state.y
    x_nouveau = x_ancien + distance * cos(theta)
    y_nouveau = y_ancien + distance * sin(theta)    
    ticks_cible = m_to_ticks(distance) * fit_avancer.facteur_distance(distance)
    ticks = 0
    ticks_sum = [0,0]
    c.standby()
    
    ticks_ralentissement = 2000
    speed_cst = [-vitesse_ticks, -vitesse_ticks] # Vitesse initiale
    ticks_initiaux = list(c.get_raw_encoder_ticks()) 
    while(ticks < ticks_cible):
        time.sleep(0.001)
        ticks_neg_sum = get_ticks(ticks_initiaux)
        ticks_sum = -ticks_neg_sum[0], -ticks_neg_sum[1]
        ticks = round((ticks_sum[0] + ticks_sum[1])/2)
        #on acutilise la position en fonction du nombre de ticks passé
        state.x = x_ancien + distance * cos(theta) * abs(ticks/ticks_cible)
        state.y = y_ancien + distance * sin(theta) * abs(ticks/ticks_cible)
        #print(f"position théorique pendant l'avancement: x={state.x}, y={state.y}")
        # --- CORRECTION ICI : Calcul de la vitesse ---
        ticks_restants = ticks_cible - ticks
        facteur = 1.0
        if ticks_ralentissement/2 < ticks_restants <= ticks_ralentissement:
            facteur = 0.5
        elif ticks_restants <= ticks_ralentissement/2:
            facteur = 0.1 # Augmenté de 0.01 à 0.1 pour éviter d'être trop lent
        
        # Calcul de la nouvelle vitesse avec un MINIMUM
        nouvelle_vitesse = round(-vitesse_ticks * facteur)
        if abs(nouvelle_vitesse) < MIN_SPEED:
            nouvelle_vitesse = -MIN_SPEED # Force une vitesse minimale
            
        speed_cst = [nouvelle_vitesse, nouvelle_vitesse]
        # ---------------------------------------------
    
        ecart = abs(ticks_sum[0] - ticks_sum[1])
        if abs(ecart) > 5:
            if abs(ticks_sum[0]) > abs(ticks_sum[1]):
                speed = [int(speed_cst[0]*0.90*max((1-ecart/100),0)), int(speed_cst[1])]
            else:
                speed = [int(speed_cst[0]), int(speed_cst[1]*0.90*max((1-ecart/100),0))]
        else:
            speed = speed_cst
        #print('avancer: ticks=',ticks,'ticks_gauche=',ticks_sum[0],'ticks_droite=',ticks_sum[1])
        c.set_motor_speed(int(speed[0]), int(speed[1]))
    c.standby()
    state.x = x_nouveau
    state.y = y_nouveau
    return state.x, state.y, state.angle

# angle en degré, positif pour droite, négatif pour gauche
def tourner(angle): #positif sens trigo
    if abs(angle) > 180:
        angle = -copysign(360 - abs(angle), angle)
    angle_i = state.angle
    angle_f = angle_i + angle
    ticks_ralentissement = 2000
    c.standby()
    ticks = 0
    ticks_sum = [0,0]

    ticks_cible = angle_to_ticks(abs(angle)) * fit_tourner.facteur_angle(abs(angle))
    # Définition direction
    dir_g = -1 if angle <= 0 else 1
    dir_d = 1 if angle <= 0 else -1
    
    speed_cst_base = [vitesse_ticks_rotation, vitesse_ticks_rotation]
    speed_cst = list(speed_cst_base)

    ticks_initiaux = list(c.get_raw_encoder_ticks()) 
    while(ticks < ticks_cible):
        time.sleep(0.001)      
        ticks_neg_sum =  get_ticks(ticks_initiaux)
        ticks_sum = -ticks_neg_sum[0], -ticks_neg_sum[1]
        ticks = round((abs(ticks_sum[0]) + abs(ticks_sum[1]))/2)
        #acutalisation en continue de l'angle en contiue
        state.angle = angle_i + angle * (ticks/ticks_cible)
        state.angle %= 360
    
        # --- CORRECTION ICI : Gestion ralentissement rotation ---
        ticks_restants = ticks_cible - ticks
        facteur = 1.0
        if ticks_restants <= ticks_ralentissement:
            facteur = 0.3

        # Application du facteur avec vitesse MINIMALE
        val_g = round(speed_cst_base[0] * facteur)
        val_d = round(speed_cst_base[1] * facteur)
        
        speed_cst = [val_g, val_d]
        # --------------------------------------------------------

        ecart = abs(ticks_sum[0] - ticks_sum[1])
        # (logique correction trajectoire inchangée, s'assurer d'utiliser speed_cst calculé au dessus)
        if abs(ecart) > 5:
            if abs(ticks_sum[0]) > abs(ticks_sum[1]):
                speed = [int(speed_cst[0]*0.90*max((1-ecart/100),0)), int(speed_cst[1])]
            else:
                speed = [int(speed_cst[0]), int(speed_cst[1]*0.90*max((1-ecart/100),0))]
        else:
            speed = speed_cst
        # print('tourner: ticks=',ticks,'ticks_gauche=',ticks_sum[0],'ticks_droite=',ticks_sum[1])
        c.set_motor_speed(int(speed[0]*dir_g), int(speed[1]*dir_d))
    c.standby()
    #print(angle_to_ticks(abs(angle)) , fit_tourner.facteur_angle(abs(angle)))
    state.angle = angle_f
    state.angle %= 360
    return state.x, state.y, state.angle


def danser():
    return tourner(360)

def arreter(temps):
    c.standby()
    time.sleep(temps)
    c.standby()

def get_position_approx():
    return (state.x, state.y, state.angle)

def info_deplacement(x,y):
    #print("information dans info deplacement",state.angle,state.x,state.y)
    dx = x - state.x
    dy = y - state.y        
    angle_triangle = degrees(atan2(dy,dx))
    print('angle_triangle', angle_triangle)
    print('distance', sqrt(dx**2 + dy**2))
    distance = sqrt(dx**2 + dy**2)
    return angle_triangle, distance

def aller_a(x,y):
    c.standby()
    time.sleep(1)
    angle_a_tourner, distance = info_deplacement(x,y)
    print("angle a tourner", angle_a_tourner, "distance", distance)
    c.standby()
    time.sleep(1)
    tourner(angle_a_tourner-state.angle)
    c.standby()
    time.sleep(1)
    return avancer(distance)
    # à vérifier si il y a besoin d'un return