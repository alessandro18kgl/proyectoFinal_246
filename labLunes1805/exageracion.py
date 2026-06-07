import pygame
import math
import sys

ANCHO, ALTO = 820, 520
FPS = 60

FONDO      = (245, 244, 240)
SUELO_C    = (180, 178, 170)
TEXTO      = (60,  60,  58)
TEXTO_INFO = (120, 118, 110)
PANEL_BG   = (235, 233, 228)

C_CUERPO  = (55,  138, 221)
C_PIEL    = (245, 210, 170)
C_ROPA    = (99,  153,  34)
C_ZAPATO  = (80,   60,  50)
C_OJO     = (30,   30,  28)
C_BOCA    = (200,  80,  60)
C_MEJILLA = (240, 160, 140)
C_PELO    = (60,   40,  30)

NIVELES = [
    {
        "nombre": "REALISTA",
        "desc":   "Movimiento contenido y sutil",
        "color":  (120, 118, 110),
        # Factores de exageración (1.0 = normal)
        "salto":      30,    # altura del salto
        "squash":     0.05,  # deformación al aterrizar
        "stretch":    0.08,  # estiramiento en el aire
        "brazo":      20,    # amplitud de braceo
        "cabeza":     3,     # rebote de cabeza
        "ojo":        1.0,   # tamaño de ojos
        "boca":       0.4,   # apertura de boca
        "pelo":       5,     # vuelo del pelo
        "mejilla":    40,    # intensidad mejilla
    },
    {
        "nombre": "CARICATURA",
        "desc":   "Exagerado al estilo Disney clásico",
        "color":  (55, 138, 221),
        "salto":      90,
        "squash":     0.30,
        "stretch":    0.35,
        "brazo":      55,
        "cabeza":     10,
        "ojo":        1.6,
        "boca":       1.0,
        "pelo":       20,
        "mejilla":    120,
    },
    {
        "nombre": "EXTREMO",
        "desc":   "Llevado al límite cómico",
        "color":  (209, 90, 48),
        "salto":      190,
        "squash":     0.60,
        "stretch":    0.75,
        "brazo":      100,
        "cabeza":     22,
        "ojo":        2.5,
        "boca":       1.8,
        "pelo":       45,
        "mejilla":    200,
    },
]

SUELO_Y = ALTO - 90
CX      = 510   # centro horizontal del personaje


def ease_in_out(t):
    return t * t * (3 - 2 * t)


def dibujar_personaje(surface, t, nivel_idx, font_c):
    nv  = NIVELES[nivel_idx]
    ang = t * math.pi * 2

    # ── Salto ────────────────────────────────────────────────────────────
    altura_salto = nv["salto"]
    salto_raw    = abs(math.sin(ang))          # 0 en suelo, 1 en cima
    en_suelo     = salto_raw < 0.08

    cy_base = SUELO_Y
    cy      = cy_base - salto_raw * altura_salto

    # ── Squash & Stretch (directamente ligado a exageración) ─────────────
    if en_suelo:
        # SQUASH al aterrizar
        escala_x = 1.0 + nv["squash"]
        escala_y = 1.0 - nv["squash"] * 0.8
    elif salto_raw > 0.85:
        # STRETCH en el punto más alto
        escala_x = 1.0 - nv["stretch"] * 0.6
        escala_y = 1.0 + nv["stretch"]
    else:
        escala_x = 1.0
        escala_y = 1.0

    # Dimensiones base
    r_cabeza  = int(22 * escala_x)
    r_cabeza_y= int(22 * escala_y)
    torso_h   = int(50 * escala_y)
    torso_w   = int(14 * escala_x)

    cx = CX
    cabeza_y = int(cy - torso_h - r_cabeza_y + nv["cabeza"] * math.sin(ang * 2) * 0.3)

    # ── Sombra ───────────────────────────────────────────────────────────
    sombra_w = int((1 - salto_raw * 0.6) * 35)
    ss = pygame.Surface((sombra_w*2, 12), pygame.SRCALPHA)
    alpha_s = int(40 + (1 - salto_raw) * 80)
    pygame.draw.ellipse(ss, (60,60,58,alpha_s), (0,0,sombra_w*2,12))
    surface.blit(ss, (cx - sombra_w, SUELO_Y - 5))

    # ── Piernas ──────────────────────────────────────────────────────────
    swing_p = math.sin(ang) * (18 + nivel_idx * 22)
    pie_y   = int(cy)

    for signo, sw in [(-1, -swing_p), (1, swing_p)]:
        rodilla_x = int(cx + sw * 0.5)
        rodilla_y = int(cy - torso_h * 0.1)
        pie_x     = int(cx + sw)
        pygame.draw.line(surface, C_CUERPO, (cx, int(cy - torso_h * 0.05)),
                         (rodilla_x, rodilla_y), int(4 * escala_x))
        pygame.draw.line(surface, C_CUERPO, (rodilla_x, rodilla_y),
                         (pie_x, pie_y), int(4 * escala_x))
        # Zapato exagerado
        zapato_w = int((16 + nivel_idx * 10) * escala_x)
        zapato_h = int(10 * escala_y)
        pygame.draw.ellipse(surface, C_ZAPATO,
                            (pie_x - zapato_w//2, pie_y - zapato_h//2,
                             zapato_w, zapato_h))

    # ── Torso ─────────────────────────────────────────────────────────────
    torso_rect = pygame.Rect(cx - torso_w, int(cy - torso_h),
                             torso_w*2, torso_h)
    pygame.draw.ellipse(surface, C_ROPA, torso_rect)

    # ── Brazos ────────────────────────────────────────────────────────────
    swing_b = -math.sin(ang) * nv["brazo"]
    hombro_y = int(cy - torso_h + 8)
    for signo, sw in [(-1, -swing_b), (1, swing_b)]:
        codo_x = int(cx + signo * (torso_w + 4))
        codo_y = int(hombro_y + 18)
        mano_x = int(codo_x + sw * 0.6)
        mano_y = int(codo_y + 18)
        pygame.draw.line(surface, C_PIEL, (codo_x - signo*4, hombro_y),
                         (codo_x, codo_y), 4)
        pygame.draw.line(surface, C_PIEL, (codo_x, codo_y),
                         (mano_x, mano_y), 4)
        pygame.draw.circle(surface, C_PIEL, (mano_x, mano_y), 5)

    # ── Cabeza ────────────────────────────────────────────────────────────
    pygame.draw.ellipse(surface, C_PIEL,
                        (cx - r_cabeza, cabeza_y - r_cabeza_y,
                         r_cabeza*2, r_cabeza_y*2))

    # Pelo
    pelo_swing = math.sin(ang - 0.3) * nv["pelo"]
    pelo_pts = [
        (cx - r_cabeza + 4, cabeza_y - r_cabeza_y + 4),
        (cx - r_cabeza//2 + int(pelo_swing*0.3), cabeza_y - r_cabeza_y - 8 - int(abs(pelo_swing)*0.5)),
        (cx + int(pelo_swing*0.6),               cabeza_y - r_cabeza_y - 12 - int(abs(pelo_swing)*0.8)),
        (cx + r_cabeza//2 + int(pelo_swing),      cabeza_y - r_cabeza_y - 4),
    ]
    if len(pelo_pts) >= 2:
        pygame.draw.lines(surface, C_PELO, False, pelo_pts, max(3, 3 + nivel_idx*2))

    # Ojos
    r_ojo = max(2, int(4 * nv["ojo"]))
    ojo_off_x = int(r_cabeza * 0.35)
    ojo_y     = cabeza_y - int(r_cabeza_y * 0.15)
    for signo in [-1, 1]:
        ox = cx + signo * ojo_off_x
        pygame.draw.circle(surface, (255,255,255), (ox, ojo_y), r_ojo + 2)
        pygame.draw.circle(surface, C_OJO, (ox, ojo_y), r_ojo)
        # Brillo
        pygame.draw.circle(surface, (255,255,255), (ox - r_ojo//2, ojo_y - r_ojo//2), max(1, r_ojo//3))

    # Cejas (exageradas)
    ceja_h = int(2 + nivel_idx * 3)
    for signo in [-1, 1]:
        ox = cx + signo * ojo_off_x
        angulo_ceja = -0.4 * signo * (0.5 + nivel_idx * 0.5)
        pygame.draw.line(surface, C_PELO,
                         (ox - r_ojo, ojo_y - r_ojo - 3),
                         (ox + r_ojo, ojo_y - r_ojo - 3 + int(angulo_ceja * 10)),
                         ceja_h)

    # Boca
    apertura = nv["boca"]
    boca_w   = int((10 + nivel_idx * 8) * escala_x)
    boca_y   = cabeza_y + int(r_cabeza_y * 0.35)
    if en_suelo and nivel_idx > 0:
        apertura *= 1.5
    boca_rect = pygame.Rect(cx - boca_w, boca_y, boca_w*2, int(14 * apertura * escala_y))
    pygame.draw.ellipse(surface, C_BOCA, boca_rect)
    # Dientes (solo en caricatura y extremo)
    if nivel_idx >= 1:
        diente_rect = pygame.Rect(cx - boca_w + 2, boca_y + 1,
                                  boca_w*2 - 4, int(6 * escala_y))
        pygame.draw.ellipse(surface, (240,240,235), diente_rect)

    # Mejillas
    if nivel_idx >= 1 or salto_raw > 0.7:
        alpha_m = int(nv["mejilla"] * salto_raw)
        mj = pygame.Surface((30, 18), pygame.SRCALPHA)
        pygame.draw.ellipse(mj, (*C_MEJILLA, alpha_m), (0,0,30,18))
        for signo in [-1, 1]:
            mx = cx + signo * int(r_cabeza * 0.65) - 15
            surface.blit(mj, (mx, boca_y - 8))

    # Líneas de velocidad (solo extremo)
    if nivel_idx == 2 and salto_raw > 0.3:
        for i in range(5):
            lx = cx - 60 - i * 15
            ly = cabeza_y - 10 + i * 8
            alpha_l = 160 - i * 30
            ls = pygame.Surface((40, 4), pygame.SRCALPHA)
            pygame.draw.rect(ls, (*NIVELES[2]["color"], alpha_l), (0,0,40,4), border_radius=2)
            surface.blit(ls, (lx, ly))

    # Etiqueta de squash/stretch activo
    if en_suelo and nivel_idx > 0:
        lbl = font_c.render("SQUASH", True, NIVELES[nivel_idx]["color"])
        surface.blit(lbl, (cx - lbl.get_width()//2, int(cy - torso_h - r_cabeza_y - 28)))
    elif salto_raw > 0.85 and nivel_idx > 0:
        lbl = font_c.render("STRETCH", True, NIVELES[nivel_idx]["color"])
        surface.blit(lbl, (cx - lbl.get_width()//2, cabeza_y - r_cabeza_y - 28))


def dibujar_panel(surface, font_g, font_c, nivel_idx, t, reproduciendo):
    pygame.draw.rect(surface, PANEL_BG, (0, 0, 215, ALTO))
    pygame.draw.line(surface, SUELO_C, (215, 0), (215, ALTO), 1)

    nv = NIVELES[nivel_idx]
    surface.blit(font_g.render("EXAGERACIÓN", True, nv["color"]), (12, 14))
    surface.blit(font_g.render("(Exaggeration)", True, TEXTO_INFO), (12, 30))

    pygame.draw.line(surface, SUELO_C, (12, 52), (200, 52), 1)

    desc = [
        "Amplifica el movimiento",
        "más allá de lo realista",
        "para que las emociones",
        "sean más claras y",
        "expresivas.",
    ]
    for i, l in enumerate(desc):
        surface.blit(font_c.render(l, True, TEXTO_INFO), (12, 60 + i*17))

    pygame.draw.line(surface, SUELO_C, (12, 152), (200, 152), 1)

    surface.blit(font_g.render("Nivel actual:", True, TEXTO), (12, 160))
    surface.blit(font_g.render(nv["nombre"], True, nv["color"]), (12, 176))
    surface.blit(font_c.render(nv["desc"],   True, TEXTO_INFO),  (12, 194))

    # Indicador de nivel
    for i, n in enumerate(NIVELES):
        activo = i == nivel_idx
        col = n["color"] if activo else SUELO_C
        pygame.draw.rect(surface, col, (12 + i*66, 215, 58, 16), border_radius=4)
        lbl = font_c.render(n["nombre"][:5], True, FONDO if activo else TEXTO_INFO)
        surface.blit(lbl, (12 + i*66 + 4, 218))

    pygame.draw.line(surface, SUELO_C, (12, 244), (200, 244), 1)

    # Valores actuales
    surface.blit(font_g.render("Parámetros:", True, TEXTO), (12, 252))
    params = [
        ("Altura salto", nv["salto"],   190),
        ("Squash",       nv["squash"],  0.6),
        ("Stretch",      nv["stretch"], 0.75),
        ("Braceo",       nv["brazo"],   100),
        ("Pelo",         nv["pelo"],    45),
    ]
    for i, (nombre, val, maximo) in enumerate(params):
        y_p = 270 + i * 22
        surface.blit(font_c.render(nombre, True, TEXTO_INFO), (12, y_p))
        bw = 100
        pygame.draw.rect(surface, (210,208,200), (100, y_p+2, bw, 10), border_radius=4)
        fill = int((val / maximo) * bw)
        pygame.draw.rect(surface, nv["color"], (100, y_p+2, fill, 10), border_radius=4)

    pygame.draw.line(surface, SUELO_C, (12, 386), (200, 386), 1)

    controles = [
        "← →      nivel de exageración",
        "ESPACIO  play / pausa",
        "R         reiniciar",
        "ESC       salir",
    ]
    surface.blit(font_g.render("Controles:", True, TEXTO), (12, 394))
    for i, c in enumerate(controles):
        surface.blit(font_c.render(c, True, TEXTO_INFO), (12, 412 + i*20))

    # Progreso
    pygame.draw.line(surface, SUELO_C, (12, 497), (200, 497), 1)
    bw = 190
    pygame.draw.rect(surface, (210,208,200), (12, 506, bw, 8), border_radius=4)
    prog = int(((t % 1.0)) * bw)
    pygame.draw.rect(surface, nv["color"], (12, 506, prog, 8), border_radius=4)


def dibujar_comparacion(surface, font_c, nivel_idx):
    """Muestra los 3 niveles en miniatura en la parte inferior."""
    mini_y = ALTO - 30
    for i, nv in enumerate(NIVELES):
        mx = 290 + i * 200
        activo = i == nivel_idx
        col = nv["color"] if activo else SUELO_C
        grosor = 2 if activo else 1
        pygame.draw.rect(surface, col,
                         (mx - 50, mini_y - 16, 100, 20),
                         grosor, border_radius=4)
        lbl = font_c.render(nv["nombre"], True, col)
        surface.blit(lbl, (mx - lbl.get_width()//2, mini_y - 12))
        if activo:
            pygame.draw.polygon(surface, col,
                                [(mx - 6, mini_y - 18),
                                 (mx + 6, mini_y - 18),
                                 (mx,     mini_y - 24)])


def main():
    pygame.init()
    screen = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("Exageración — Principio de Animación")
    clock = pygame.time.Clock()

    font_g = pygame.font.SysFont("Arial", 13, bold=True)
    font_c = pygame.font.SysFont("Arial", 11)

    t             = 0.0
    reproduciendo = True
    nivel_idx     = 1   # empieza en caricatura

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
                elif event.key == pygame.K_RIGHT:
                    nivel_idx = min(nivel_idx + 1, len(NIVELES) - 1)
                elif event.key == pygame.K_LEFT:
                    nivel_idx = max(nivel_idx - 1, 0)

        if reproduciendo:
            t += dt * 0.55

        screen.fill(FONDO)

        # Suelo
        pygame.draw.rect(screen, (225, 220, 210),
                         (215, SUELO_Y, ANCHO-215, ALTO-SUELO_Y))
        pygame.draw.line(screen, SUELO_C, (215, SUELO_Y), (ANCHO-10, SUELO_Y), 2)

        dibujar_personaje(screen, t, nivel_idx, font_c)
        dibujar_panel(screen, font_g, font_c, nivel_idx, t, reproduciendo)
        dibujar_comparacion(screen, font_c, nivel_idx)

        pygame.display.flip()


if __name__ == "__main__":
    main()
