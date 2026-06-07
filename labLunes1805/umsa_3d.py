from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController

app = Ursina(title='UMSA - Informatica', borderless=False)

# Cielo
Sky(color=color.rgb(100,170,255))

# Luz
DirectionalLight(direction=(1,-2,1))
AmbientLight(color=color.rgb(150,160,170))

def box(pos, scale, col):
    return Entity(model='cube', position=pos, scale=scale,
                  color=col, collider='box')

def tree(pos):
    Entity(model='cube', position=(pos[0], pos[1]+0.75, pos[2]),
           scale=(0.3, 1.5, 0.3), color=color.rgb(100,65,30), collider='box')
    Entity(model='sphere', position=(pos[0], pos[1]+1.9, pos[2]),
           scale=1.8, color=color.rgb(35,120,45))

# ══════════════════════
# PASILLO INTERIOR
# ══════════════════════
PW, PH, PL = 7, 4, 22   # ancho, alto, largo  (z: 0 → PL)

# Piso
box((0, 0, PL/2),       (PW, .2, PL),      color.rgb(210,190,150))
# Techo
box((0, PH, PL/2),      (PW, .2, PL),      color.rgb(235,220,195))
# Pared izquierda
box((-PW/2, PH/2, PL/2),(0.3, PH, PL),     color.rgb(220,195,155))
# Pared derecha
box(( PW/2, PH/2, PL/2),(0.3, PH, PL),     color.rgb(220,195,155))
# Pared fondo
box((0, PH/2, PL+.15),  (PW, PH, .3),      color.rgb(200,175,135))

# Ventanas pared fondo
for wx in [-2.2, 0, 2.2]:
    Entity(model='cube', position=(wx, PH/2+.3, PL+.1),
           scale=(1.3, 2.4, .08), color=color.rgb(140,195,240))

# Cuadros pared izquierda
for pz in [5, 11, 17]:
    box((-PW/2+.18, PH/2, pz), (.05, 1.5, 2.2), color.rgb(170,140,100))
    box((-PW/2+.20, PH/2, pz), (.03, 1.2, 1.8), color.rgb(245,235,215))

# Basureros
Entity(model='cylinder', position=(-2.5, .5, 4),
       scale=(.45,1,.45), color=color.rgb(30,100,180), collider='box')
Entity(model='cylinder', position=( 2.5, .5, 8),
       scale=(.45,1,.45), color=color.rgb(180,35,35),  collider='box')

# ══════════════════════
# GRADAS  (z: -2 → -9, bajan 3m)
# ══════════════════════
N  = 12
SD = 0.65    # profundidad escalón
SH = 0.27    # altura escalón

for i in range(N):
    sz = -(2 + i*SD + SD/2)
    sy = -(i*SH)
    box((0, sy, sz), (PW+1, SH, SD), color.rgb(185,168,138))
    # barandas
    for side in [-1, 1]:
        Entity(model='cube',
               position=(side*(PW/2+.4), sy+SH, sz),
               scale=(.12, SH*3, SD+.05),
               color=color.rgb(150,130,105))

GY = -(N * SH)          # nivel del jardín
GZ0 = -(2 + N*SD)      # z donde empieza el jardín

# ══════════════════════
# JARDÍN
# ══════════════════════
GW, GL = 30, 45

# Piso jardín
box((0, GY-.1, GZ0-GL/2), (GW, .2, GL), color.rgb(55,125,40))

# Camino central
box((0, GY+.01, GZ0-GL/2), (2.6, .1, GL), color.rgb(165,155,140))

# Árboles en filas
for row in range(6):
    for side in [-1, 1]:
        tree((side*8, GY+.75, GZ0-5-row*7))

# Arbustos
for bx2, bz2 in [(-4,GZ0-8),(4,GZ0-8),(-4,GZ0-22),(4,GZ0-22),
                  (-10,GZ0-15),(10,GZ0-15),(-10,GZ0-30),(10,GZ0-30)]:
    Entity(model='sphere', position=(bx2, GY+.6, bz2),
           scale=(1.3, 1.0, 1.3), color=color.rgb(45,115,38))

# Bancas
for bx3, bz3 in [(-5,GZ0-10),(5,GZ0-10),(-5,GZ0-28),(5,GZ0-28)]:
    box((bx3, GY+.42, bz3), (1.9, .12, .5), color.rgb(115,75,38))
    for px in [-.75, .75]:
        box((bx3+px, GY+.22, bz3), (.1, .42, .12), color.rgb(90,58,28))

# Muros perimetrales
box((-GW/2, GY+.9, GZ0-GL/2), (.4, 1.8, GL+2), color.rgb(180,165,140))
box(( GW/2, GY+.9, GZ0-GL/2), (.4, 1.8, GL+2), color.rgb(180,165,140))

# ══════════════════════
# EDIFICIO INFORMÁTICA
# ══════════════════════
BZ = GZ0 - GL - 5
BY = GY

# Cuerpo principal
box((0,  BY+8,  BZ-4), (22, 16, 9),  color.rgb(210,148,58))
# Ala izquierda
box((-13, BY+5, BZ-2), (7, 10, 7),   color.rgb(204,142,55))
# Ala derecha
box(( 13, BY+5, BZ-2), (7, 10, 7),   color.rgb(204,142,55))

# Fachada vidrio
Entity(model='cube', position=(0, BY+9, BZ+.2),
       scale=(12, 13, .3), color=color.rgb(80,145,210), alpha=.55)

# Letrero
box((0, BY+15, BZ), (16, .9, .6),    color.rgb(245,185,55))

# Ventanas alas
for wx2 in [-13, 13]:
    for wy2 in [3, 6, 9]:
        for wz2 in [-1, -4]:
            Entity(model='cube',
                   position=(wx2, BY+wy2, BZ+wz2),
                   scale=(.2, 1.3, 1.7),
                   color=color.rgb(110,165,215))

# Entrada
box((0, BY+1.8, BZ+.6),  (4.5, 3.6, .3), color.rgb(70,55,28))
box((0, BY+.1,  BZ+2.5), (6,   .2,  5),  color.rgb(185,168,142))

# Columnas
for cx2 in [-2.8, 2.8]:
    Entity(model='cylinder', position=(cx2, BY+2.2, BZ+1),
           scale=(.35, 4.4, .35), color=color.rgb(225,190,135), collider='box')

# Suelo frente edificio
box((0, BY-.1, BZ+4), (GW, .2, 8), color.rgb(170,160,142))

# ══════════════════════
# JUGADOR
# ══════════════════════
player = FirstPersonController(
    position = Vec3(0, 2, PL-2),
    speed    = 5,
    mouse_sensitivity = Vec2(60, 60)
)
player.gravity = 0.5

# HUD
Text('UMSA — Informática  |  WASD: mover  Mouse: mirar  Esc: salir',
     origin=(0,0), position=(0, .47), scale=1.1,
     color=color.rgb(255,230,80), background=True)

def update():
    if held_keys['escape']:
        application.quit()

app.run()