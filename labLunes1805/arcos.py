import pygame
import math
import sys

ANCHO, ALTO = 800, 520
FPS = 60

FONDO      = (245, 244, 240)
SUELO      = (180, 178, 170)
TEXTO      = (60, 60, 58)
TEXTO_INFO = (120, 118, 110)
PANEL_BG   = (235, 233, 228)

C_RECTO  = (180, 178, 170)   # gris
C_ARCO   = (55, 138, 221)    # azul
C_FIGURA8= (209, 90, 48)     # naranja/rojo
C_TRAY_RECTO  = (200, 198, 193)
C_TRAY_ARCO   = (180, 210, 245)
C_TRAY_FIG8   = (245, 200, 180)

ZONA_X  = 220
ZONA_W  = ANCHO - ZONA_X - 30
MAX_TRAIL = 40
R = 20


def ease_in_out(t):
    return t * t * (3 - 2 * t)


# ── Funciones de trayectoria ──────────────────────────────────────────────────

def trayectoria_recta(t):
    """Línea recta: antinatural, mecánico."""
    e = ease_in_out(t)
    x = ZONA_X + e * ZONA_W
    y = 260
    return x, y

def trayectoria_arco(t):
    """Parábola natural: lanzamiento con gravedad simulada."""
    e = ease_in_out(t)
    x = ZONA_X + e * ZONA_W
    # Parábola: sube y baja siguiendo una curva
    y = 260 - math.sin(e * math.pi) * 160
    return x, y

def trayectoria_figura8(t):
    """Figura en 8 / lemniscata: movimiento complejo orgánico (ej: brazo)."""
    e = t * math.pi * 2
    cx = ZONA_X + ZONA_W / 2
    cy = 260
    rx = ZONA_W * 0.38
    ry = 130
    # Lemniscata de Bernoulli adaptada
    denom = 1 + math.sin(e) ** 2
    x = cx + rx * math.cos(e) / denom
    y = cy + ry * math.sin(e) * math.cos(e) / denom
    return x, y


PELOTAS = [
    {"fn": trayectoria_recta,   "color": C_RECTO,   "tray_color": C_TRAY_RECTO,
     "nombre": "LÍNEA RECTA", "desc": "robótico, mecánico, antinatural"},
    {"fn": trayectoria_arco,    "color": C_ARCO,    "tray_color": C_TRAY_ARCO,
     "nombre": "ARCO SUAVE",  "desc": "parábola natural (lanzamiento)"},
    {"fn": trayectoria_figura8, "color": C_FIGURA8, "tray_color": C_TRAY_FIG8,
     "nombre": "ARCO COMPLEJO","desc": "figura 8, movimiento orgánico"},
]


def precalcular_trayectoria(fn, pasos=120):
    """Genera puntos de la trayectoria para dibujar la línea guía."""
    puntos = []
    for i in range(pasos + 1):
        t = i / pasos
        puntos.append(fn(t))
    return puntos


TRAYECTORIAS = [precalcular_trayectoria(p["fn"]) for p in PELOTAS]


def dibujar_trayectoria(surface, puntos, color, grosor=2):
    """Dibuja la línea guía punteada de la trayectoria."""
    for i in range(0, len(puntos) - 1, 3):
        pygame.draw.line(surface, color, puntos[i], puntos[i+1], grosor)


def dibujar_pelota(surface, pelota, t, trail, font_c):
    x, y = pelota["fn"](t)
    color = pelota["color"]

    # Estela
    for i, (tx, ty) in enumerate(trail):
        ratio = i / max(len(trail), 1)
        r_trail = int(R * 0.2 + ratio * R * 0.45)
        alpha = int(20 + ratio * 90)
        ts = pygame.Surface((r_trail*2+1, r_trail*2+1), pygame.SRCALPHA)
        pygame.draw.circle(ts, (*color, alpha), (r_trail, r_trail), r_trail)
        surface.blit(ts, (int(tx) - r_trail, int(ty) - r_trail))

    # Pelota
    pygame.draw.circle(surface, color, (int(x), int(y)), R)
    pygame.draw.circle(surface, FONDO, (int(x), int(y)), R, 2)
    pygame.draw.circle(surface, (255,255,255), (int(x)-6, int(y)-6), 5)


def dibujar_panel(surface, font_g, font_c, t, reproduciendo, vel_idx, vel_nombres, mostrar_tray):
    pygame.draw.rect(surface, PANEL_BG, (0, 0, 215, ALTO))
    pygame.draw.line(surface, SUELO, (215, 0), (215, ALTO), 1)

    surface.blit(font_g.render("ARCOS", True, C_ARCO), (14, 18))
    surface.blit(font_g.render("(Arcs)", True, TEXTO_INFO), (14, 36))

    pygame.draw.line(surface, SUELO, (14, 58), (197, 58), 1)

    desc = [
        "El movimiento natural",
        "sigue curvas, nunca",
        "líneas rectas puras.",
        "",
        "Incluso caminar,",
        "mover un brazo o",
        "lanzar un objeto",
        "trazan arcos.",
    ]
    for i, l in enumerate(desc):
        surface.blit(font_c.render(l, True, TEXTO_INFO), (14, 68 + i*16))

    pygame.draw.line(surface, SUELO, (14, 210), (197, 210), 1)

    # Progreso
    surface.blit(font_g.render("Progreso:", True, TEXTO), (14, 220))
    bw = 187
    pygame.draw.rect(surface, (210,208,200), (14, 238, bw, 10), border_radius=5)
    pygame.draw.rect(surface, C_ARCO, (14, 238, int(t * bw), 10), border_radius=5)
    surface.blit(font_c.render(f"{int(t*100)}%", True, TEXTO_INFO), (14, 252))

    estado = "▶ Reproduciendo" if reproduciendo else "▐▐ Pausado"
    surface.blit(font_c.render(estado, True, TEXTO), (14, 270))

    pygame.draw.line(surface, SUELO, (14, 290), (197, 290), 1)

    surface.blit(font_g.render(f"Velocidad: {vel_nombres[vel_idx]}", True, TEXTO), (14, 300))

    tray_txt = "ON " if mostrar_tray else "OFF"
    tray_col = C_ARCO if mostrar_tray else TEXTO_INFO
    surface.blit(font_c.render(f"[{tray_txt}] Trayectoria guía", True, tray_col), (14, 320))

    pygame.draw.line(surface, SUELO, (14, 342), (197, 342), 1)

    controles = [
        "ESPACIO  play / pausa",
        "R         reiniciar",
        "T         ver trayectoria",
        "↑ ↓       velocidad",
        "ESC       salir",
    ]
    for i, c in enumerate(controles):
        surface.blit(font_c.render(c, True, TEXTO_INFO), (14, 352 + i*20))

    pygame.draw.line(surface, SUELO, (14, 460), (197, 460), 1)

    leyenda = [
        (C_RECTO,   "Línea recta"),
        (C_ARCO,    "Arco suave"),
        (C_FIGURA8, "Arco complejo"),
    ]
    for i, (col, lbl) in enumerate(leyenda):
        pygame.draw.circle(surface, col, (22, 472 + i*16), 5)
        surface.blit(font_c.render(lbl, True, TEXTO_INFO), (32, 466 + i*16))


def main():
    pygame.init()
    screen = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("Arcos — Principio de Animación")
    clock = pygame.time.Clock()

    font_g = pygame.font.SysFont("Arial", 13, bold=True)
    font_c = pygame.font.SysFont("Arial", 11)

    vel_valores = [0.10, 0.22, 0.40]
    vel_nombres = ["Lenta", "Normal", "Rápida"]
    vel_idx     = 1

    t             = 0.0
    reproduciendo = True
    mostrar_tray  = True
    trails        = [[] for _ in PELOTAS]

    while True:
        dt = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()
                elif event.key == pygame.K_SPACE:
                    reproduciendo = not reproduciendo
                elif event.key == pygame.K_r:
                    t = 0.0
                    for tr in trails: tr.clear()
                elif event.key == pygame.K_t:
                    mostrar_tray = not mostrar_tray
                elif event.key == pygame.K_UP:
                    vel_idx = min(vel_idx + 1, len(vel_valores) - 1)
                elif event.key == pygame.K_DOWN:
                    vel_idx = max(vel_idx - 1, 0)

        if reproduciendo:
            t = (t + dt * vel_valores[vel_idx]) % 1.0

        # Actualizar trails
        for i, pelota in enumerate(PELOTAS):
            pos = pelota["fn"](t)
            trails[i].append(pos)
            if len(trails[i]) > MAX_TRAIL:
                trails[i].pop(0)

        # ── Dibujo ───────────────────────────────────────────────────────
        screen.fill(FONDO)

        # Trayectorias guía
        if mostrar_tray:
            for i, puntos in enumerate(TRAYECTORIAS):
                dibujar_trayectoria(screen, puntos, PELOTAS[i]["tray_color"], 2)

        # Etiquetas de cada trayectoria
        for i, pelota in enumerate(PELOTAS):
            x0, y0 = TRAYECTORIAS[i][0]
            lbl = font_g.render(pelota["nombre"], True, pelota["color"])
            desc = font_c.render(pelota["desc"], True, TEXTO_INFO)
            screen.blit(lbl,  (int(x0) + 5, int(y0) - 30))
            screen.blit(desc, (int(x0) + 5, int(y0) - 14))

        # Pelotas
        for i, pelota in enumerate(PELOTAS):
            dibujar_pelota(screen, pelota, t, trails[i], font_c)

        dibujar_panel(screen, font_g, font_c, t, reproduciendo, vel_idx, vel_nombres, mostrar_tray)

        pygame.display.flip()


if __name__ == "__main__":
    main()
