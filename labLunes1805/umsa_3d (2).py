from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController

app = Ursina(title='UMSA 3D', borderless=False)
window.color = color.rgb(90, 160, 245)

AmbientLight(color=color.rgb(200, 205, 215))
DirectionalLight(direction=(0.5, -1, 0.5))

def w(pos, sc, col):
    return Entity(model='cube', position=pos, scale=sc, color=col, collider='box')

# ── PISO GLOBAL ──────────────────────────────────────────────
w((0, -0.3, -60), (300, 0.4, 300), color.rgb(70,70,70))

# ══════════════════════════════════════════════════════════════
# PASILLO  (z: 0 → 24)
# Jugador arranca en z=1 mirando hacia +Z (dentro del pasillo)
# ══════════════════════════════════════════════════════════════
PW, PH, PL = 8, 4.5, 24

w((0,  0,    PL/2), (PW, .3, PL),      color.rgb(208,188,148))  # piso
w((0,  PH,   PL/2), (PW, .3, PL),      color.rgb(232,218,192))  # techo
w((-PW/2, PH/2, PL/2), (.3, PH, PL),   color.rgb(218,193,153))  # pared L
w(( PW/2, PH/2, PL/2), (.3, PH, PL),   color.rgb(218,193,153))  # pared R
# Pared de entrada (detrás del jugador, z≈0)
w((0, PH/2, -.2), (PW, PH, .4),        color.rgb(198,173,133))
# Pared del fondo (z≈24) con hueco de salida
w(( 2.5, PH/2, PL+.2), (3, PH, .4),   color.rgb(198,173,133))
w((-2.5, PH/2, PL+.2), (3, PH, .4),   color.rgb(198,173,133))
w((0, PH-.8, PL+.2),   (PW, 1.0, .4), color.rgb(198,173,133))

# Ventanas en pared de entrada
for wx in [-2.5, 0, 2.5]:
    w((wx, PH/2+.2, -.15), (1.3, 2.5, .08), color.rgb(128,188,235))

# Cuadros pared izquierda
for pz in [5, 12, 19]:
    w((-PW/2+.18, PH/2, pz), (.05, 1.5, 2.2), color.rgb(165,138,98))
    w((-PW/2+.20, PH/2, pz), (.03, 1.2, 1.8), color.rgb(245,235,215))

# Basureros
w((-2.8, .7, 5),  (.5,1.4,.5), color.rgb(25,92,172))
w(( 2.8, .7, 14), (.5,1.4,.5), color.rgb(172,28,28))

# Luminarias en techo
for pz in [6, 12, 18]:
    w((0, PH-.05, pz), (3, .12, .6), color.rgb(255,255,230))

# ══════════════════════════════════════════════════════════════
# GRADAS  (z: 24 → 38, bajan 3m)
# ══════════════════════════════════════════════════════════════
N, SD, SH = 16, 0.55, 0.20
for i in range(N):
    sz = PL + i*SD + SD/2
    sy = -(i*SH)
    w((0, sy, sz), (PW+1, SH, SD), color.rgb(182,165,135))
    for s in [-1, 1]:
        w((s*(PW/2+.55), sy+SH*1.5, sz), (.14, SH*2.5, SD+.05),
          color.rgb(148,128,102))

GY  = -(N*SH)
GZ0 = PL + N*SD

# ══════════════════════════════════════════════════════════════
# JARDÍN
# ══════════════════════════════════════════════════════════════
GW, GL = 34, 52
GCTR = GZ0 + GL/2

w((0, GY-.15, GCTR), (GW, .3, GL), color.rgb(52,128,40))   # pasto
w((0, GY+.01, GCTR), (2.8,.12, GL), color.rgb(162,152,135)) # camino

# Árboles
for row in range(8):
    for side in [-1, 1]:
        tx = side * 10
        tz = GZ0 + 5 + row*6.2
        w((tx, GY+.9, tz),  (.42,1.8,.42), color.rgb(95,62,28))   # tronco
        w((tx, GY+2.4, tz), (2.1,1.8,2.1), color.rgb(32,125,42))  # copa

# Arbustos
for bx, bz in [(-4,GZ0+10),(4,GZ0+10),(-4,GZ0+26),(4,GZ0+26),
                (-12,GZ0+18),(12,GZ0+18),(-12,GZ0+36),(12,GZ0+36)]:
    w((bx, GY+.65, bz), (1.5,1.3,1.5), color.rgb(38,112,34))

# Bancas
for bx, bz in [(-5,GZ0+12),(5,GZ0+12),(-5,GZ0+32),(5,GZ0+32)]:
    w((bx, GY+.44, bz),     (2.0,.15,.55), color.rgb(108,70,34))
    w((bx-.82, GY+.22, bz), (.12,.44,.14), color.rgb(85,52,22))
    w((bx+.82, GY+.22, bz), (.12,.44,.14), color.rgb(85,52,22))

# Muros perimetrales jardín
w((-GW/2, GY+1.0, GCTR), (.4,2.0,GL+2), color.rgb(175,160,135))
w(( GW/2, GY+1.0, GCTR), (.4,2.0,GL+2), color.rgb(175,160,135))

# ══════════════════════════════════════════════════════════════
# EDIFICIO INFORMÁTICA (al fondo del jardín)
# ══════════════════════════════════════════════════════════════
BZ = GZ0 + GL + 6
BY = GY

w((0,   BY+8,   BZ+4),  (24,16, 9), color.rgb(212,148,56))  # cuerpo
w((-14, BY+5,   BZ+2),  (8, 10, 7), color.rgb(205,142,53))  # ala izq
w(( 14, BY+5,   BZ+2),  (8, 10, 7), color.rgb(205,142,53))  # ala der
w((0,   BY+8.5, BZ-.2), (13,14,.4), color.rgb(72,138,208))  # vidrio
w((0,   BY+16,  BZ),    (18,.9,.7), color.rgb(248,185,50))  # letrero

# Ventanas alas
for wx in [-14, 14]:
    for wy in [3, 6, 9]:
        for wz in [1, 4]:
            w((wx, BY+wy, BZ+wz), (.2,1.4,1.8), color.rgb(102,160,212))

# Entrada y columnas
w((0,  BY+2.0, BZ-.8),  (5.0,4.0,.4), color.rgb(62,48,22))
w((0,  BY+.15, BZ-3.0), (7.0,.3, 6.0),color.rgb(180,162,138))
for cx in [-3.2, 3.2]:
    w((cx, BY+2.5, BZ-1.2), (.45,5.0,.45), color.rgb(225,190,132))

w((0, BY-.15, BZ-5), (GW,.3,10), color.rgb(165,155,138))

# ══════════════════════════════════════════════════════════════
# JUGADOR — z=1 dentro del pasillo, mirando hacia +Z (adentro)
# ══════════════════════════════════════════════════════════════
player = FirstPersonController(
    position        = Vec3(0, 1.8, 1.5),
    rotation_y      = 0,          # mira hacia +Z = dentro del pasillo
    speed           = 6,
    mouse_sensitivity = Vec2(60, 60),
)
player.gravity = 0.8
player.cursor.visible = False

Text('UMSA — Informática  |  WASD: mover  |  Mouse: mirar  |  Esc: salir',
     origin=(0,0), position=(0,.47), scale=1.1,
     color=color.yellow, background=True)

def update():
    if held_keys['escape']:
        application.quit()

app.run()
