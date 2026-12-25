from math import sqrt, radians, sin, cos

def normalize(vec : tuple[float,float]):
    koef = 0 if (vec[0]==0 and vec[1]==0) else 1/sqrt(vec[0]**2 + vec[1]**2)
    return (vec[0]*koef,vec[1]*koef)

def rotate_vec(vec: tuple[float,float], angle: float): #! degrees
    if(vec == (0,0)): return (0,0)
    elif (angle ==0): return vec
    norm = normalize(vec)
    norm = [norm[0],norm[1]]
    size = sqrt(vec[0]**2 + vec[1]**2)
    r = radians(angle)
    norm[0] = cos(r)*norm[0] - sin(r)*norm[1]
    norm[1] = sin(r)*norm[0] + cos(r)*norm[1]
    return (norm[0]*size,norm[1]*size)

def offset_vec(vec: tuple[float, float], offset:float,ticks: int):
    rand = ticks%(2*offset) - offset
    return rotate_vec(vec, rand)