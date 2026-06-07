import pygame
import math
import sys

ANCHO, ALTO = 750, 480
FPS = 60

FONDO       = (245, 244, 240)
SUELO_COLOR = (180, 178, 170)
CUERPO      = (55, 138, 221)
PELO        = (239, 159, 39)
ROPA        = (99, 153, 34)
COLA        = (209, 90, 48)
TEXTO       = (60, 60, 58)
TEXTO_INFO  = (120, 118, 110)
PANEL_BG    = (235, 233, 228)
RESALTADO   = (24, 95, 165)


def ease_in_out(t):
    return t * t * (3 - 2 * t)


def movimiento_base(t):
    """Movimiento principal del cuerpo: camina de izquierda a derecha."""
    ciclo = t % 1.0
    x = 230 + ciclo * 290
    y = ALTO - 130 - abs(math.sin(ciclo * math.pi * 2)) * 18
    return x, y, ciclo


def dibujar_personaje(surface, t, mostrar_follow, mostrar_overlap):
    x, y, ciclo = movimiento_base(t)
    ang = ciclo * math.pi * 2

    # ── Sombra ──────────────────────────────────────────────────────────
    ss = pygame.Surface((50, 12), pygame.SRCALPHA)
    pygame.draw.ellipse(ss, (80, 80, 78, 70), (0, 0, 50, 12))
    surface.blit(ss, (int(x) - 25, ALTO - 68))

    # ── Piernas (overlapping: desfase entre pierna izq y der) ───────────
    desfase_pierna = 0.25  # pierna derecha va un cuarto de ciclo detrás
    for i, desfase in enumerate([0, desfase_pierna]):
        ang_p = (ciclo + desfase) * math.pi * 2
        swing = math.sin(ang_p) * 22
        color_p = CUERPO if not mostrar_overlap else (
            (55, 138, 221) if i == 0 else (209, 90, 48)
        )
        pygame.draw.line(surface, color_p,
                         (int(x), int(y) + 45),
                         (int(x + swing), int(y) + 80), 4)
        pygame.draw.line(surface, color_p,
                         (int(x + swing), int(y) + 80),
                         (int(x + swing * 0.6), int(y) + 105), 3)

    # ── Torso ───────────────────────────────────────────────────────────
    pygame.draw.line(surface, CUERPO, (int(x), int(y) + 18), (int(x), int(y) + 48), 4)

    # ── Brazos (overlapping: opuesto a las piernas) ─────────────────────
    swing_brazo = -math.sin(ang) * 25
    color_b = CUERPO if not mostrar_overlap else ROPA
    pygame.draw.line(surface, color_b,
                     (int(x), int(y) + 22),
                     (int(x - 18 + swing_brazo), int(y) + 50), 3)
    pygame.draw.line(surface, color_b,
                     (int(x), int(y) + 22),
                     (int(x + 18 - swing_brazo), int(y) + 50), 3)

    # ── Cabeza ───────────────────────────────────────────────────────────
    pygame.draw.circle(surface, CUERPO, (int(x), int(y)), 18, 3)

    # ── PELO (follow through): sigue al cuerpo con retraso) ─────────────
    if mostrar_follow:
        retraso = 0.12
        ang_pelo = (ciclo - retraso) * math.pi * 2
        swing_pelo = math.sin(ang_pelo) * 14
        x_pelo, y_pelo, _ = movimiento_base(max(0, t - retraso))
        puntos_pelo = [
            (int(x) - 5, int(y) - 16),
            (int(x) + swing_pelo * 0.5, int(y) - 28),
            (int(x) + swing_pelo, int(y) - 22),
            (int(x) + swing_pelo * 1.2, int(y) - 10),
        ]
        if len(puntos_pelo) >= 2:
            pygame.draw.lines(surface, PELO, False, puntos_pelo, 4)
        # Mechones adicionales
        pygame.draw.line(surface, PELO,
                         (int(x) - 8, int(y) - 14),
                         (int(x) - 8 + int(swing_pelo * 0.8), int(y) - 26), 3)

    # ── ROPA/CAPA (follow through con más retraso) ──────────────────────
    if mostrar_follow:
        retraso_ropa = 0.2
        ang_ropa = (ciclo - retraso_ropa) * math.pi * 2
        swing_ropa = math.sin(ang_ropa) * 20
        puntos_capa = [
            (int(x) - 4, int(y) + 28),
            (int(x) - 4 + int(swing_ropa * 0.4), int(y) + 48),
            (int(x) - 4 + int(swing_ropa * 0.7), int(y) + 65),
            (int(x) - 4 + int(swing_ropa), int(y) + 80),
        ]
        if len(puntos_capa) >= 2:
            pygame.draw.lines(surface, ROPA, False, puntos_capa, 5)

    # ── COLA (follow through con máximo retraso) ─────────────────────────
    if mostrar_follow:
        retraso_cola = 0.35
        ang_cola = (ciclo - retraso_cola) * math.pi * 2
        swing_cola = math.sin(ang_cola) * 28
        puntos_cola = [
            (int(x) - 2, int(y) + 46),
            (int(x) - 10 + int(swing_cola * 0.3), int(y) + 60),
            (int(x) - 18 + int(swing_cola * 0.7), int(y) + 72),
            (int(x) - 22 + int(swing_cola), int(y) + 88),
        ]
        if len(puntos_cola) >= 2:
            pygame.draw.lines(surface, COLA, False, puntos_cola, 4)


def dibujar_panel(surface, font_g, font_c, follow, overlap, t):
    pygame.draw.rect(surface, PANEL_BG, (0, 0, 210, ALTO))
    pygame.draw.line(surface, SUELO_COLOR, (210, 0), (210, ALTO), 1)

    titulo = font_g.render("OVERLAPPING", True, RESALTADO)
    surface.blit(titulo, (14, 18))
    titulo2 = font_g.render("& FOLLOW THROUGH", True, RESALTADO)
    surface.blit(titulo2, (14, 36))

    pygame.draw.line(surface, SUELO_COLOR, (14, 60), (196, 60), 1)

    # Toggles visuales
    def toggle_btn(label, estado, color, y_pos, descripcion):
        est_txt = "ON " if estado else "OFF"
        col_est = color if estado else TEXTO_INFO
        t1 = font_g.render(f"[{est_txt}] {label}", True, col_est)
        surface.blit(t1, (14, y_pos))
        t2 = font_c.render(descripcion, True, TEXTO_INFO)
        surface.blit(t2, (14, y_pos + 18))

    toggle_btn("FOLLOW THROUGH", follow, PELO,
               72, "Pelo, ropa, cola siguen")
    toggle_btn("OVERLAPPING", overlap, COLA,
               118, "Partes a ritmos distintos")

    pygame.draw.line(surface, SUELO_COLOR, (14, 148), (196, 148), 1)

    # Leyenda de colores (solo si están activos)
    leyenda_y = 158
    if follow or overlap:
        font_c.render("Leyenda:", True, TEXTO)
        surface.blit(font_c.render("Leyenda de colores:", True, TEXTO), (14, leyenda_y))
        leyenda_y += 16
        items = []
        if overlap:
            items += [("Pierna izq", CUERPO), ("Pierna der", COLA), ("Brazos", ROPA)]
        if follow:
            items += [("Pelo", PELO), ("Ropa/capa", ROPA), ("Cola", COLA)]
        for nombre, color in items:
            pygame.draw.rect(surface, color, (14, leyenda_y + 3, 10, 10), border_radius=2)
            surface.blit(font_c.render(nombre, True, TEXTO_INFO), (30, leyenda_y))
            leyenda_y += 17

    pygame.draw.line(surface, SUELO_COLOR, (14, 310), (196, 310), 1)

    controles = [
        "F   follow through",
        "O   overlapping",
        "R   reiniciar",
        "ESC salir",
    ]
    for i, ctrl in enumerate(controles):
        surface.blit(font_c.render(ctrl, True, TEXTO_INFO), (14, 320 + i * 20))

    # Descripción conceptual
    pygame.draw.line(surface, SUELO_COLOR, (14, 408), (196, 408), 1)
    notas = ["Follow through:", "el cuerpo para,", "las partes siguen."]
    for i, n in enumerate(notas):
        surface.blit(font_c.render(n, True, PELO if i == 0 else TEXTO_INFO), (14, 418 + i * 16))


def main():
    pygame.init()
    screen = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("Acciones Complementarias y Superpuestas")
    clock = pygame.time.Clock()

    font_g = pygame.font.SysFont("Arial", 13, bold=True)
    font_c = pygame.font.SysFont("Arial", 11)

    t = 0.0
    follow  = True
    overlap = True
    velocidad = 0.4  # ciclos por segundo

    while True:
        dt = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()
                elif event.key == pygame.K_f:
                    follow = not follow
                elif event.key == pygame.K_o:
                    overlap = not overlap
                elif event.key == pygame.K_r:
                    t = 0.0

        t += dt * velocidad

        screen.fill(FONDO)

        # Suelo
        pygame.draw.line(screen, SUELO_COLOR, (215, ALTO - 60), (ANCHO - 10, ALTO - 60), 1)

        dibujar_personaje(screen, t, follow, overlap)
        dibujar_panel(screen, font_g, font_c, follow, overlap, t)

        # Etiquetas flotantes en escena
        if follow:
            lbl = font_c.render("← pelo (retraso 0.12)", True, PELO)
            screen.blit(lbl, (230, 60))
            lbl2 = font_c.render("← ropa (retraso 0.20)", True, ROPA)
            screen.blit(lbl2, (230, 78))
            lbl3 = font_c.render("← cola (retraso 0.35)", True, COLA)
            screen.blit(lbl3, (230, 96))

        pygame.display.flip()


if __name__ == "__main__":
    main()
