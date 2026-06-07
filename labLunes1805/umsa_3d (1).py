from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController

app = Ursina(title='UMSA - Informatica', borderless=False)
window.color = color.rgb(100, 170, 255)   # fondo azul cielo

AmbientLight(color=color.rgb(180,185,200))
DirectionalLight(direction=(1,-2,1))

def wall(pos, scale, col):
    return Entity(model='cube', position=pos, scale=scale,
                  color=col, collider='box')

def cube_tree(x, y, z):
    wall((x, y+0.8, z),  (0.4, 1.6, 0.4), color.rgb(100,65,30))
    wall((x, y+2.2, z),  (2.0, 1.6, 2.0), color.rgb(35,130,45))

# ══════════════════════════════════════════
# PISO GENERAL (para no caer al vacío)
# ══════════════════════════════════════════
wall((0, -0.2, -60), (200, 0.4, 200), color.rgb(80,80,80))

# ══════════════════════════════════════════
# PASILLO  (jugador empieza aquí)
# z va de 0 a 22, jugador en z=10 mirando -z (hacia salida)
# ══════════════════════════════════════════
PW, PH, PL = 8, 4, 22

wall((0,  0,    PL/2), (PW, .3, PL),      color.rgb(210,190,150))  # piso
wall((0,  PH,   PL/2), (PW, .3, PL),      color.rgb(235,220,195))  # techo
wall((-PW/2, PH/2, PL/2), (.3, PH, PL),   color.rgb(220,195,155))  # pared izq
wall(( PW/2, PH/2, PL/2), (.3, PH, PL),   color.rgb(220,195,155))  # pared der
wall((0, PH/2, PL+.2), (PW, PH, .4),      color.rgb(200,175,135))  # fondo

# ventanas fondo
for wx in [-2.5, 0, 2.5]:
    wall((wx, PH/2+.3, PL+.1), (1.4, 2.6, .1), color.rgb(130,190,240))

# cuadros pared izq
for pz in [5, 11, 17]:
    wall((-PW/2+.2, PH/2, pz), (.05, 1.6, 2.4), color.rgb(170,140,100))
    wall((-PW/2+.22, PH/2, pz), (.03, 1.2, 1.9), color.rgb(245,235,215))

# basureros (cubo en vez de cilindro)
wall((-2.5, .6, 4), (.5, 1.2, .5), color.rgb(25,95,175))
wall(( 2.5, .6, 8), (.5, 1.2, .5), color.rgb(175,30,30))

# ══════════════════════════════════════════
# GRADAS  z: 0 → -10, bajan 3m
# ══════════════════════════════════════════
N, SD, SH = 14, 0.6, 0.22
for i in range(N):
    sz = -(i*SD + SD/2)
    sy = -(i*SH)
    wall((0, sy, sz), (PW+1, SH, SD), color.rgb(185,168,138))
    for s in [-1,1]:
        wall((s*(PW/2+.5), sy+SH, sz), (.15, SH*3, SD+.05),
             color.rgb(150,130,105))

GY  = -(N*SH)
GZ0 = -(N*SD)

# ══════════════════════════════════════════
# JARDÍN
# ══════════════════════════════════════════
GW, GL = 32, 50
wall((0, GY-.15, GZ0-GL/2), (GW, .3, GL),   color.rgb(55,130,42))  # pasto
wall((0, GY+.01, GZ0-GL/2), (2.8, .12, GL), color.rgb(165,155,138)) # camino

for row in range(7):
    for side in [-1,1]:
        cube_tree(side*9, GY, GZ0-5-row*6.5)

for bx,bz in [(-4,GZ0-9),(4,GZ0-9),(-4,GZ0-24),(4,GZ0-24),
               (-11,GZ0-16),(11,GZ0-16)]:
    wall((bx, GY+.7, bz), (1.4,1.4,1.4), color.rgb(42,118,36))

# bancas
for bx,bz in [(-5,GZ0-11),(5,GZ0-11),(-5,GZ0-30),(5,GZ0-30)]:
    wall((bx, GY+.45, bz), (2.0,.15,.55), color.rgb(112,72,36))
    for px in [-.8,.8]:
        wall((bx+px, GY+.22, bz), (.12,.45,.14), color.rgb(88,55,25))

# muros jardín
wall((-GW/2, GY+1.0, GZ0-GL/2), (.4,2.0,GL+2), color.rgb(178,163,138))
wall(( GW/2, GY+1.0, GZ0-GL/2), (.4,2.0,GL+2), color.rgb(178,163,138))

# ══════════════════════════════════════════
# EDIFICIO INFORMÁTICA
# ══════════════════════════════════════════
BZ = GZ0-GL-6
BY = GY

wall((0,   BY+8,  BZ-4),  (24,16, 9), color.rgb(212,150,58))  # cuerpo
wall((-14, BY+5,  BZ-2),  (8, 10, 7), color.rgb(205,143,55))  # ala izq
wall(( 14, BY+5,  BZ-2),  (8, 10, 7), color.rgb(205,143,55))  # ala der
wall((0,   BY+8.5,BZ+.3), (13,14,.4), color.rgb(75,140,210))  # vidrio
wall((0,   BY+16, BZ),    (18,.9,.7), color.rgb(248,188,52))  # letrero

# ventanas alas
for wx in [-14,14]:
    for wy in [3,6,9]:
        for wz in [-1,-4]:
            wall((wx,BY+wy,BZ+wz), (.2,1.4,1.8), color.rgb(105,162,215))

# entrada
wall((0, BY+2.0, BZ+.7),  (5.0,4.0,.4), color.rgb(65,50,25))
wall((0, BY+.15, BZ+3.0), (7.0,.3, 6.0),color.rgb(182,165,140))

# columnas entrada (cubos)
for cx in [-3.2, 3.2]:
    wall((cx, BY+2.5, BZ+1.2), (.45,5.0,.45), color.rgb(228,192,135))

wall((0, BY-.15, BZ+5), (GW,.3,10), color.rgb(168,158,140))

# ══════════════════════════════════════════
# JUGADOR — arranca en el pasillo mirando hacia la salida
# ══════════════════════════════════════════
player = FirstPersonController(
    position = Vec3(0, 2.2, 10),
    speed    = 6,
    mouse_sensitivity = Vec2(60,60),
)
player.gravity = 0.8

# HUD
Text('UMSA — Informática  |  WASD: mover  |  Mouse: mirar  |  Esc: salir',
     origin=(0,0), position=(0, .47), scale=1.1,
     color=color.yellow, background=True)

def update():
    if held_keys['escape']:
        application.quit()

app.run()
