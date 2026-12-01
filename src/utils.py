from math import atan2, degrees, sqrt, pi

# Renvoie les coordonnées et l'angle à tourner pour se positionner face à la balise
def rapprocher_balise(xbalise,ybalise):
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
	if not outin(xbalise,ybalise):
		anglei=degrees(atan2((ybalise),(xbalise)))
	else:
		anglei=degrees(atan2((ycible),(xcible)))-180
    #on calcule l'angle à avoir
	#angle à tourner
	Theta= anglei
	return xcible,ycible,Theta

def outin(x,y):
	if x**2+y**2 < 1**2:
		return True
	else:
		return False		
	
def sector(x,y):
	alpha = atan2(y, x)
	if pi/4 <= alpha < pi/2:
		return 'A'
	elif 0 <= alpha < pi/4:
		return 'B'
	elif -pi/4 <= alpha < 0:
		return 'C'
	elif -pi/2 <= alpha < -pi/4:
		return 'D'
	elif -3*pi/4 <= alpha < -pi/2:
		return 'E'
	elif -pi <= alpha < -3*pi/4:
		return 'F'
	elif 3*pi/4 <= alpha < pi:
		return 'G'
	elif pi/2 <= alpha < 3*pi/4:
		return 'H'
	else:
		return None