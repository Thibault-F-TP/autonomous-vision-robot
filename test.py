from math import atan2, degrees, sqrt
import time

# Variables globales simulant la position et l'orientation actuelles
x_r = 0
y_r = 0
angle_r = 180  # en degrés

def info_deplacement(x,y):
    global angle_r, x_r, y_r
    dx = x - x_r
    dy = y - y_r        
    angle_triangle = degrees(atan2(abs(dy),abs(dx)))
    print('angle_triangle', angle_triangle)
    if(dx<=0 and dy>=0):
        angle_total=180 + angle_triangle
    elif(dx<=0 and dy<=0):
        angle_total=180 - angle_triangle
    elif(dx>=0 and dy<=0):
        angle_total=angle_triangle
    else:
        angle_total=360-angle_triangle
        
    distance = sqrt(dx**2 + dy**2)
    angle_tourner = angle_total - angle_r

    return angle_tourner, distance

print(info_deplacement(75,-75))
