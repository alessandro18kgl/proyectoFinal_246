import pygame
import math
import sys

ANCHO, ALTO = 860, 520
FPS = 60

FONDO      = (245, 244, 240)
SUELO_C    = (180, 178, 170)
TEXTO      = (60,  60,  58)
TEXTO_INFO = (120, 118, 110)
PANEL_BG   = (235, 233, 228)

C_MAL   = (200,  80,  60)   # rojo  — sin dibujo sólido
C_BIEN  = (55,  138, 221)   # azul  — con dibujo sólido
C_PIEL  = (245, 210, 170)
C_ROPA  = (99,  153,  34)
C_ZAPATO= (80,   60,  50)
C_PELO  = (60,   40,  30)
C_LINEA = (239, 159,  39)   # naranja — línea de acción

SUELO_Y = ALTO - 80
CX_MAL  = 240   # centro personaje malo
CX_BIEN = 600   # centro personaje bueno


def ease_in_out(t):
    return t * t * (3 - 2 * t)


# ─────────────────────────────────────────────────────────────────────────────
#  PERSONAJE SIN DIBUJO SÓLIDO (simétrico, plano, twins)
# ─────────────────────────────────────────────────────────────────────────────
def dibujar_mal(surface, t, font_c):
    """
    Figura SIMÉTRICA y PLANA. Ambos lados hacen exactamente lo mismo.
    Sin línea de acción, sin volumen, sin perspectiva.
    """
    ang  = t * math.pi * 2
    bob  = math.sin(ang * 2) * 4   # rebote vertical
    cx   = CX_MAL
    base = SUELO_Y

    # Piernas: AMBAS hacen el mismo swing (twins — MAL)
    swing = math.sin(ang) * 18
    for signo in [-1, 1]:
        px = cx + signo * swing   # ← mismo valor, solo cambia signo
        pygame.draw.line(surface, C_MAL, (cx, base - 45 + bob),
                         (int(px), base), 5)
        pygame.draw.ellipse(surface, C_ZAPATO,
                            (int(px) - 12, base - 7, 24, 12))

    # Torso: perfectamente recto, sin inclinación
    pygame.draw.rect(surface, C_ROPA,
                     (cx - 14, base - 95 + bob, 28, 50),
                     border_radius=4)

    # Brazos: AMBOS hacen lo mismo (twins — MAL)
    swing_b = math.sin(ang) * 18
    for signo in [-1, 1]:
        bx = cx + signo * swing_b   # ← mismo valor otra vez
        pygame.draw.line(surface, C_PIEL,
                         (cx + signo*14, base - 90 + bob),
                         (int(bx + signo*10), base - 55 + bob), 4)

    # Cabeza: perfectamente centrada, sin rotación
    cabeza_y = base - 115 + bob
    pygame.draw.circle(surface, C_PIEL, (cx, cabeza_y), 22)

    # Ojos perfectamente simétricos (twins — MAL)
    for signo in [-1, 1]:
        pygame.draw.circle(surface, (30,30,28), (cx + signo*8, cabeza_y - 3), 4)

    # Boca: línea recta horizontal (sin expresión)
    pygame.draw.line(surface, (150,80,60),
                     (cx - 7, cabeza_y + 8), (cx + 7, cabeza_y + 8), 2)

    # Pelo perfectamente simétrico
    pygame.draw.arc(surface, C_PELO,
                    pygame.Rect(cx - 22, cabeza_y - 38, 44, 24),
                    0, math.pi, 5)

    # Etiqueta de problema
    problemas = ["✗ Simétrico (twins)", "✗ Sin línea de acción", "✗ Plano, sin volumen"]
    for i, p in enumerate(problemas):
        txt = font_c.render(p, True, C_MAL)
        surface.blit(txt, (CX_MAL - 90, SUELO_Y + 14 + i*16))


# ─────────────────────────────────────────────────────────────────────────────
#  PERSONAJE CON DIBUJO SÓLIDO (asimétrico, volumen, línea de acción)
# ─────────────────────────────────────────────────────────────────────────────
def dibujar_bien(surface, t, font_c, mostrar_linea_accion):
    """
    Figura con VOLUMEN, ASIMETRÍA y LÍNEA DE ACCIÓN clara.
    Cada parte del cuerpo tiene su propio ritmo y posición.
    """
    ang  = t * math.pi * 2
    bob  = math.sin(ang * 2) * 5
    cx   = CX_BIEN
    base = SUELO_Y

    # Línea de acción (curva en S — columna vertebral del movimiento)
    lean       = math.sin(ang * 0.7) * 18   # inclinación del torso
    cadera_off = -lean * 0.4                # cadera opuesta al torso

    if mostrar_linea_accion:
        # Dibujar la curva S de la línea de acción
        puntos_s = []
        for i in range(20):
            frac = i / 19
            lx = cx + math.sin(frac * math.pi + ang * 0.5) * lean * 0.8
            ly = base - 20 - frac * 115 + bob
            puntos_s.append((int(lx), int(ly)))
        if len(puntos_s) >= 2:
            # Halo naranja
            halo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
            pygame.draw.lines(halo, (*C_LINEA, 60), False, puntos_s, 6)
            surface.blit(halo, (0,0))
            pygame.draw.lines(surface, C_LINEA, False, puntos_s, 2)
        lbl = font_c.render("línea de acción", True, C_LINEA)
        surface.blit(lbl, (cx + 30, base - 110 + bob))

    # Piernas: ASIMÉTRICAS (una adelante, otra atrás — diferente)
    swing_iz = math.sin(ang) * 28          # pierna izquierda
    swing_de = math.sin(ang + 0.6) * 22   # pierna derecha, fase diferente

    # Pierna izquierda (más adelante)
    rodilla_iz = (int(cx + cadera_off - swing_iz * 0.4), base - 25 + bob)
    pie_iz     = (int(cx + cadera_off - swing_iz), base)
    pygame.draw.line(surface, C_BIEN, (int(cx + cadera_off), base - 45 + bob),
                     rodilla_iz, 5)
    pygame.draw.line(surface, C_BIEN, rodilla_iz, pie_iz, 5)
    # Zapato izquierdo con perspectiva (más grande = más cerca)
    pygame.draw.ellipse(surface, C_ZAPATO,
                        (pie_iz[0] - 16, base - 8, 30, 13))

    # Pierna derecha (más atrás, más pequeña = perspectiva)
    rodilla_de = (int(cx + cadera_off + swing_de * 0.4), base - 20 + bob)
    pie_de     = (int(cx + cadera_off + swing_de), base - 3)
    pygame.draw.line(surface, C_BIEN, (int(cx + cadera_off), base - 45 + bob),
                     rodilla_de, 4)
    pygame.draw.line(surface, C_BIEN, rodilla_de, pie_de, 4)
    # Zapato derecho más pequeño (perspectiva)
    pygame.draw.ellipse(surface, C_ZAPATO,
                        (pie_de[0] - 11, base - 9, 22, 10))

    # Torso: inclinado con lean (no recto)
    torso_top_x = int(cx + lean * 0.5)
    torso_top_y = int(base - 95 + bob)
    torso_bot_x = int(cx + cadera_off)
    torso_bot_y = int(base - 45 + bob)
    # Cuerpo como trapecio para dar volumen
    puntos_torso = [
        (torso_bot_x - 16, torso_bot_y),
        (torso_bot_x + 12, torso_bot_y),
        (torso_top_x + 10, torso_top_y),
        (torso_top_x - 14, torso_top_y),
    ]
    pygame.draw.polygon(surface, C_ROPA, puntos_torso)
    pygame.draw.polygon(surface, C_BIEN, puntos_torso, 2)

    # Brazos: ASIMÉTRICOS (distinto ángulo y longitud visual)
    swing_b_iz = math.sin(ang + 0.4) * 40   # brazo izquierdo
    swing_b_de = math.sin(ang - 0.2) * 30   # brazo derecho, fase diferente

    # Brazo izquierdo (adelante, más visible)
    hom_iz = (torso_top_x - 14, torso_top_y + 8)
    mano_iz = (int(hom_iz[0] - 15 + swing_b_iz * 0.5),
               int(hom_iz[1] + 32 + abs(swing_b_iz) * 0.2))
    pygame.draw.line(surface, C_PIEL, hom_iz, mano_iz, 5)
    pygame.draw.circle(surface, C_PIEL, mano_iz, 6)

    # Brazo derecho (atrás, más corto por perspectiva)
    hom_de = (torso_top_x + 10, torso_top_y + 8)
    mano_de = (int(hom_de[0] + 12 + swing_b_de * 0.4),
               int(hom_de[1] + 26))
    pygame.draw.line(surface, C_PIEL, hom_de, mano_de, 3)
    pygame.draw.circle(surface, C_PIEL, mano_de, 4)

    # Cabeza: rotada y con perspectiva (no centrada)
    rot_cabeza = lean * 0.25
    cabeza_cx  = int(torso_top_x + rot_cabeza * 2)
    cabeza_cy  = int(torso_top_y - 24 + bob)
    # Elipse en lugar de círculo → volumen
    r_cx = 20
    r_cy = 22
    pygame.draw.ellipse(surface, C_PIEL,
                        (cabeza_cx - r_cx, cabeza_cy - r_cy, r_cx*2, r_cy*2))

    # Ojos: ASIMÉTRICOS (uno más visible que el otro — perspectiva)
    ojo_iz = (cabeza_cx - int(8 + rot_cabeza), cabeza_cy - 3)
    ojo_de = (cabeza_cx + int(5 - rot_cabeza * 0.5), cabeza_cy - 3)
    # Ojo izquierdo más grande (más cerca)
    pygame.draw.circle(surface, (255,255,255), ojo_iz, 5)
    pygame.draw.circle(surface, (30,30,28), ojo_iz, 4)
    pygame.draw.circle(surface, (255,255,255), (ojo_iz[0]-1, ojo_iz[1]-1), 1)
    # Ojo derecho más pequeño (más lejos)
    pygame.draw.circle(surface, (255,255,255), ojo_de, 4)
    pygame.draw.circle(surface, (30,30,28), ojo_de, 3)

    # Ceja asimétrica (expresión)
    pygame.draw.line(surface, C_PELO,
                     (ojo_iz[0]-5, ojo_iz[1]-7),
                     (ojo_iz[0]+5, ojo_iz[1]-9), 2)
    pygame.draw.line(surface, C_PELO,
                     (ojo_de[0]-4, ojo_de[1]-6),
                     (ojo_de[0]+4, ojo_de[1]-5), 2)

    # Boca: curva asimétrica (más expresiva)
    boca_rect = pygame.Rect(cabeza_cx - 9, cabeza_cy + 7, 18, 10)
    pygame.draw.arc(surface, (180,70,50), boca_rect, math.pi * 1.1, math.pi * 1.9, 2)

    # Pelo: asimétrico, con movimiento
    pelo_swing = math.sin(ang - 0.2) * 10
    pelo_pts = [
        (cabeza_cx - r_cx + 3, cabeza_cy - r_cy + 5),
        (cabeza_cx - r_cx//2 + int(pelo_swing*0.3), cabeza_cy - r_cy - 10),
        (cabeza_cx + int(pelo_swing*0.7), cabeza_cy - r_cy - 14),
        (cabeza_cx + r_cx - 2 + int(pelo_swing), cabeza_cy - r_cy + 2),
    ]
    if len(pelo_pts) >= 2:
        pygame.draw.lines(surface, C_PELO, False, pelo_pts, 4)

    # Etiquetas de virtudes
    virtudes = ["✓ Asimétrico", "✓ Línea de acción", "✓ Volumen y perspectiva"]
    for i, v in enumerate(virtudes):
        txt = font_c.render(v, True, C_BIEN)
        surface.blit(txt, (CX_BIEN - 80, SUELO_Y + 14 + i*16))


def dibujar_divisor(surface):
    """Línea divisoria central con etiquetas."""
    mid = ANCHO // 2
    pygame.draw.line(surface, SUELO_C, (mid, 0), (mid, ALTO), 1)


def dibujar_encabezados(surface, font_g, font_c):
    """Títulos de cada columna."""
    # Columna mala
    pygame.draw.rect(surface, (255, 235, 230),
                     (215, 8, 200, 36), border_radius=6)
    pygame.draw.rect(surface, C_MAL,
                     (215, 8, 200, 36), 1, border_radius=6)
    t1 = font_g.render("SIN dibujo sólido", True, C_MAL)
    surface.blit(t1, (215 + 100 - t1.get_width()//2, 18))

    # Columna buena
    pygame.draw.rect(surface, (228, 241, 255),
                     (440, 8, 210, 36), border_radius=6)
    pygame.draw.rect(surface, C_BIEN,
                     (440, 8, 210, 36), 1, border_radius=6)
    t2 = font_g.render("CON dibujo sólido", True, C_BIEN)
    surface.blit(t2, (440 + 105 - t2.get_width()//2, 18))


def dibujar_panel(surface, font_g, font_c, t, reproduciendo, mostrar_linea):
    pygame.draw.rect(surface, PANEL_BG, (0, 0, 215, ALTO))
    pygame.draw.line(surface, SUELO_C, (215, 0), (215, ALTO), 1)

    surface.blit(font_g.render("DIBUJO SÓLIDO", True, C_BIEN), (12, 14))
    surface.blit(font_g.render("(Solid Drawing)", True, TEXTO_INFO), (12, 30))

    pygame.draw.line(surface, SUELO_C, (12, 52), (200, 52), 1)

    desc = [
        "El personaje debe tener",
        "volumen, peso y equilibrio.",
        "Se evitan las poses",
        '"twins" (simétricas)',
        "que se ven rígidas.",
        "",
        "Claves:",
    ]
    for i, l in enumerate(desc):
        col = TEXTO if l == "Claves:" else TEXTO_INFO
        surface.blit(font_c.render(l, True, col), (12, 60 + i*17))

    claves = [
        (C_BIEN,  "✓ Línea de acción"),
        (C_BIEN,  "✓ Asimetría"),
        (C_BIEN,  "✓ Perspectiva"),
        (C_BIEN,  "✓ Escorzo"),
        (C_MAL,   "✗ Poses twins"),
        (C_MAL,   "✗ Simetría total"),
    ]
    for i, (col, txt) in enumerate(claves):
        surface.blit(font_c.render(txt, True, col), (12, 180 + i*18))

    pygame.draw.line(surface, SUELO_C, (12, 295), (200, 295), 1)

    # Toggle línea de acción
    col_t = C_LINEA if mostrar_linea else TEXTO_INFO
    estado_t = "ON " if mostrar_linea else "OFF"
    surface.blit(font_g.render(f"[L] Línea acción: {estado_t}", True, col_t), (12, 304))

    pygame.draw.line(surface, SUELO_C, (12, 328), (200, 328), 1)

    controles = [
        "ESPACIO  play / pausa",
        "L         línea de acción",
        "R         reiniciar",
        "ESC       salir",
    ]
    surface.blit(font_g.render("Controles:", True, TEXTO), (12, 336))
    for i, c in enumerate(controles):
        surface.blit(font_c.render(c, True, TEXTO_INFO), (12, 354 + i*20))

    pygame.draw.line(surface, SUELO_C, (12, 440), (200, 440), 1)

    nota = [
        "Observa cómo el",
        "personaje derecho",
        "parece tener más",
        "peso y vida.",
    ]
    for i, n in enumerate(nota):
        surface.blit(font_c.render(n, True, TEXTO_INFO), (12, 450 + i*16))

    # Barra progreso
    bw = 190
    pygame.draw.rect(surface, (210,208,200), (12, ALTO-14, bw, 8), border_radius=4)
    prog = int((t % 1.0) * bw)
    pygame.draw.rect(surface, C_BIEN, (12, ALTO-14, prog, 8), border_radius=4)


def main():
    pygame.init()
    screen = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("Dibujo Sólido — Principio de Animación")
    clock = pygame.time.Clock()

    font_g = pygame.font.SysFont("Arial", 13, bold=True)
    font_c = pygame.font.SysFont("Arial", 11)

    t               = 0.0
    reproduciendo   = True
    mostrar_linea   = True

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
                elif event.key == pygame.K_l:
                    mostrar_linea = not mostrar_linea

        if reproduciendo:
            t += dt * 0.45

        screen.fill(FONDO)

        # Suelo
        pygame.draw.rect(screen, (225, 220, 210),
                         (215, SUELO_Y, ANCHO-215, ALTO-SUELO_Y))
        pygame.draw.line(screen, SUELO_C, (215, SUELO_Y), (ANCHO-10, SUELO_Y), 2)

        dibujar_divisor(screen)
        dibujar_encabezados(screen, font_g, font_c)
        dibujar_mal(screen, t, font_c)
        dibujar_bien(screen, t, font_c, mostrar_linea)
        dibujar_panel(screen, font_g, font_c, t, reproduciendo, mostrar_linea)

        pygame.display.flip()


if __name__ == "__main__":
    main()
