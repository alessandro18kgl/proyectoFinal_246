import pygame
import math
import sys

ANCHO, ALTO = 820, 540
FPS  = 60

FONDO      = (245, 244, 240)
SUELO_C    = (180, 178, 170)
TEXTO      = (60,  60,  58)
TEXTO_INFO = (120, 118, 110)
PANEL_BG   = (235, 233, 228)

# Cada objeto: color, frames totales de caída, nombre, descripción, icono
OBJETOS = [
    {
        "nombre":  "PLUMA",
        "desc":    "80 frames — muy lento, liviano",
        "frames":  80,
        "color":   (209, 180, 120),
        "icono":   "pluma",
        "y_inicio": 60,
        "x":        320,
    },
    {
        "nombre":  "PELOTA",
        "desc":    "40 frames — timing natural",
        "frames":  40,
        "color":   (55,  138, 221),
        "icono":   "pelota",
        "y_inicio": 60,
        "x":        450,
    },
    {
        "nombre":  "MARTILLO",
        "desc":    "20 frames — rápido, pesado",
        "frames":  20,
        "color":   (80,  80,  78),
        "icono":   "martillo",
        "y_inicio": 60,
        "x":        580,
    },
    {
        "nombre":  "RAYO",
        "desc":    "5 frames — casi instantáneo",
        "frames":  5,
        "color":   (239, 220,  30),
        "icono":   "rayo",
        "y_inicio": 60,
        "x":        710,
    },
]

SUELO_Y    = ALTO - 90
RADIO      = 22


def ease_in(t):
    """Gravedad simulada: acelera al caer."""
    return t * t


def dibujar_pluma(surface, x, y, color, angulo):
    """Dibuja una pluma que rota suavemente."""
    cos_a = math.cos(angulo)
    sin_a = math.sin(angulo)
    largo = 28
    ancho = 8
    # Tallo
    pygame.draw.line(surface, color,
                     (int(x), int(y - largo)),
                     (int(x), int(y + largo)), 2)
    # Plumas (elipse rotada aproximada con líneas)
    for i in range(-4, 5):
        off = i * 5
        bx = x + cos_a * off - sin_a * ancho
        by = y + sin_a * off + cos_a * ancho
        ex = x + cos_a * off + sin_a * ancho
        ey = y + sin_a * off - cos_a * ancho
        alpha = max(60, 255 - abs(i) * 25)
        col = (*color, alpha)
        s = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        pygame.draw.line(s, col, (int(bx), int(by)), (int(ex), int(ey)), 2)
        surface.blit(s, (0, 0))


def dibujar_pelota(surface, x, y, color, t_norm):
    """Pelota con deformación squash al aterrizar."""
    rx = RADIO
    ry = RADIO
    if t_norm > 0.92:
        squash = (t_norm - 0.92) / 0.08
        rx = int(RADIO * (1 + squash * 0.5))
        ry = int(RADIO * (1 - squash * 0.4))
    pygame.draw.ellipse(surface, color,
                        (int(x - rx), int(y - ry), rx*2, ry*2))
    pygame.draw.ellipse(surface, (255,255,255),
                        (int(x - rx//2), int(y - ry//2), rx, ry//2), 0)


def dibujar_martillo(surface, x, y, color, angulo):
    """Martillo con cabeza y mango."""
    # Mango
    mx = int(x + math.sin(angulo) * 30)
    my = int(y - math.cos(angulo) * 30)
    pygame.draw.line(surface, (139, 90, 43),
                     (int(x), int(y)), (mx, my), 5)
    # Cabeza
    hx = int(x - math.sin(angulo) * 10)
    hy = int(y + math.cos(angulo) * 10)
    pygame.draw.rect(surface, color,
                     (hx - 14, hy - 10, 28, 20),
                     border_radius=3)


def dibujar_rayo(surface, x, y, color, t_norm, y_inicio):
    """Rayo en zigzag desde arriba hasta la posición actual."""
    if t_norm <= 0:
        return
    puntos = []
    tramos = 6
    y_actual = y
    y_top    = y_inicio
    for i in range(tramos + 1):
        frac = i / tramos
        py = y_top + frac * (y_actual - y_top)
        offset = 0 if i == 0 or i == tramos else ((-1)**i) * 14
        puntos.append((int(x + offset), int(py)))
    if len(puntos) >= 2:
        # Halo
        halo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        pygame.draw.lines(halo, (*color, 60), False, puntos, 8)
        surface.blit(halo, (0,0))
        pygame.draw.lines(surface, color, False, puntos, 3)
    # Destello al llegar
    if t_norm >= 1.0:
        dest = pygame.Surface((60, 60), pygame.SRCALPHA)
        pygame.draw.circle(dest, (*color, 120), (30, 30), 28)
        surface.blit(dest, (int(x) - 30, int(y) - 30))


def dibujar_objeto(surface, obj, frame_actual, cayendo, font_c):
    """Dibuja el objeto según su estado."""
    x        = obj["x"]
    y_inicio = obj["y_inicio"]
    y_fin    = SUELO_Y - RADIO

    if not cayendo or frame_actual <= 0:
        t_norm = 0.0
    elif frame_actual >= obj["frames"]:
        t_norm = 1.0
    else:
        t_norm = frame_actual / obj["frames"]

    t_ease = ease_in(t_norm)
    y = y_inicio + t_ease * (y_fin - y_inicio)

    icono = obj["icono"]
    color = obj["color"]
    ang   = (frame_actual / max(obj["frames"], 1)) * math.pi * 1.5

    if icono == "pluma":
        dibujar_pluma(surface, x, y, color, ang)
    elif icono == "pelota":
        dibujar_pelota(surface, x, y, color, t_norm)
    elif icono == "martillo":
        dibujar_martillo(surface, x, y, color, ang * 0.4)
    elif icono == "rayo":
        dibujar_rayo(surface, x, y, color, t_norm, y_inicio)

    # Sombra en el suelo (crece al acercarse)
    sombra_w = int(10 + t_ease * 22)
    ss = pygame.Surface((sombra_w*2, 10), pygame.SRCALPHA)
    alpha_s = int(20 + t_ease * 80)
    pygame.draw.ellipse(ss, (60, 60, 58, alpha_s), (0, 0, sombra_w*2, 10))
    surface.blit(ss, (x - sombra_w, SUELO_Y - 6))

    # Etiqueta debajo
    n_txt = font_c.render(obj["nombre"], True, color)
    surface.blit(n_txt, (x - n_txt.get_width()//2, SUELO_Y + 10))

    # Frames restantes
    if cayendo and t_norm < 1.0:
        restantes = obj["frames"] - frame_actual
        r_txt = font_c.render(f"{restantes}f", True, TEXTO_INFO)
        surface.blit(r_txt, (x - r_txt.get_width()//2, int(y) - RADIO - 18))

    # Impacto
    if cayendo and t_norm >= 1.0:
        imp = font_c.render("¡IMPACTO!", True, color)
        surface.blit(imp, (x - imp.get_width()//2, SUELO_Y + 26))

    # Línea guía (trayectoria)
    guia = pygame.Surface((4, int(SUELO_Y - y_inicio)), pygame.SRCALPHA)
    for gy in range(0, int(SUELO_Y - y_inicio), 8):
        pygame.draw.line(guia, (*color, 30), (2, gy), (2, gy+4), 1)
    surface.blit(guia, (x - 1, y_inicio))


def dibujar_panel(surface, font_g, font_c, estados, reproduciendo):
    pygame.draw.rect(surface, PANEL_BG, (0, 0, 215, ALTO))
    pygame.draw.line(surface, SUELO_C, (215, 0), (215, ALTO), 1)

    surface.blit(font_g.render("SINCRONIZACIÓN", True, (55, 138, 221)), (12, 14))
    surface.blit(font_g.render("(Timing)",       True, TEXTO_INFO),     (12, 30))

    pygame.draw.line(surface, SUELO_C, (12, 52), (200, 52), 1)

    desc = [
        "Misma distancia de caída.",
        "Distinto número de frames.",
        "",
        "Más frames = más lento",
        "              = más liviano",
        "Menos frames = más rápido",
        "              = más pesado",
    ]
    for i, l in enumerate(desc):
        col = (55,138,221) if "frames" in l else TEXTO_INFO
        surface.blit(font_c.render(l, True, col), (12, 60 + i*17))

    pygame.draw.line(surface, SUELO_C, (12, 186), (200, 186), 1)

    surface.blit(font_g.render("Objetos:", True, TEXTO), (12, 194))
    for i, obj in enumerate(OBJETOS):
        cayendo, frame_a = estados[i]
        t_norm = min(frame_a / obj["frames"], 1.0) if cayendo else 0
        estado_txt = "esperando"
        if cayendo and t_norm < 1.0:
            estado_txt = f"cayendo... {obj['frames'] - frame_a}f"
        elif cayendo and t_norm >= 1.0:
            estado_txt = "impacto"

        col = obj["color"] if cayendo else TEXTO_INFO
        surface.blit(font_g.render(f"[{i+1}] {obj['nombre']}", True, col), (12, 212 + i*42))
        surface.blit(font_c.render(f"    {obj['frames']} frames  |  {estado_txt}", True, TEXTO_INFO),
                     (12, 228 + i*42))

    pygame.draw.line(surface, SUELO_C, (12, 386), (200, 386), 1)

    controles = [
        "ESPACIO  soltar todos",
        "1 2 3 4  soltar uno",
        "R         reiniciar",
        "ESC       salir",
    ]
    surface.blit(font_g.render("Controles:", True, TEXTO), (12, 394))
    for i, c in enumerate(controles):
        surface.blit(font_c.render(c, True, TEXTO_INFO), (12, 412 + i*20))

    surface.blit(font_c.render("Observa cuánto tarda", True, TEXTO_INFO), (12, 496))
    surface.blit(font_c.render("cada objeto en caer.", True, TEXTO_INFO), (12, 512))


def main():
    pygame.init()
    screen = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("Sincronización / Timing — Principio de Animación")
    clock = pygame.time.Clock()

    font_g = pygame.font.SysFont("Arial", 13, bold=True)
    font_c = pygame.font.SysFont("Arial", 11)

    # estado: (cayendo, frame_actual)
    estados = [(False, 0)] * len(OBJETOS)

    teclas_obj = {
        pygame.K_1: 0,
        pygame.K_2: 1,
        pygame.K_3: 2,
        pygame.K_4: 3,
    }

    while True:
        dt = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()
                elif event.key == pygame.K_r:
                    estados = [(False, 0)] * len(OBJETOS)
                elif event.key == pygame.K_SPACE:
                    estados = [(True, 0)] * len(OBJETOS)
                elif event.key in teclas_obj:
                    idx = teclas_obj[event.key]
                    estados[idx] = (True, 0)

        # Avanzar frames
        nuevos = []
        for i, (cayendo, fa) in enumerate(estados):
            if cayendo and fa < OBJETOS[i]["frames"]:
                nuevos.append((True, fa + 1))
            else:
                nuevos.append((cayendo, fa))
        estados = nuevos

        # ── Dibujo ───────────────────────────────────────────────────────
        screen.fill(FONDO)

        # Suelo
        pygame.draw.rect(screen, (225, 220, 210),
                         (215, SUELO_Y, ANCHO - 215, ALTO - SUELO_Y))
        pygame.draw.line(screen, SUELO_C, (215, SUELO_Y), (ANCHO - 10, SUELO_Y), 2)

        # Línea de inicio (techo)
        pygame.draw.line(screen, SUELO_C, (215, 55), (ANCHO - 10, 55), 1)
        lbl = font_c.render("← punto de inicio", True, TEXTO_INFO)
        screen.blit(lbl, (ANCHO - lbl.get_width() - 14, 38))

        for i, obj in enumerate(OBJETOS):
            cayendo, fa = estados[i]
            dibujar_objeto(screen, obj, fa, cayendo, font_c)

        dibujar_panel(screen, font_g, font_c, estados, True)

        # Instrucción central si nadie ha caído
        if all(not c for c, _ in estados):
            msg  = font_g.render("Presiona ESPACIO para soltar todos", True, TEXTO_INFO)
            msg2 = font_c.render("o 1 2 3 4 para soltar uno a la vez", True, TEXTO_INFO)
            screen.blit(msg,  (ANCHO//2 - msg.get_width()//2,  ALTO//2 - 20))
            screen.blit(msg2, (ANCHO//2 - msg2.get_width()//2, ALTO//2 + 4))

        pygame.display.flip()


if __name__ == "__main__":
    main()

