import pygame
import math
import sys

ANCHO, ALTO = 820, 520
FPS = 60

FONDO      = (245, 244, 240)
SUELO_C    = (180, 178, 170)
TEXTO      = (60, 60, 58)
TEXTO_INFO = (120, 118, 110)
PANEL_BG   = (235, 233, 228)

# Colores del personaje
C_CUERPO   = (55,  138, 221)   # azul
C_PELO     = (239, 159,  39)   # naranja
C_PIEL     = (245, 210, 170)   # piel
C_ROPA     = (99,  153,  34)   # verde (camisa)
C_BOLSO    = (168,  90, 180)   # morado
C_ZAPATO   = (80,   60,  50)   # café
C_MEJILLA  = (240, 160, 140)   # rosa

ZONA_X = 225


def ease_in_out(t):
    return t * t * (3 - 2 * t)


def dibujar_fondo_escena(surface, font_c):
    """Piso y ambiente."""
    # Piso
    pygame.draw.rect(surface, (225, 220, 210),
                     (ZONA_X, ALTO - 80, ANCHO - ZONA_X - 10, 80))
    pygame.draw.line(surface, SUELO_C,
                     (ZONA_X, ALTO - 80), (ANCHO - 10, ALTO - 80), 2)
    # Sombra lejana del horizonte
    for i in range(3):
        pygame.draw.line(surface, (210, 205, 195),
                         (ZONA_X, ALTO - 82 - i*2),
                         (ANCHO - 10, ALTO - 82 - i*2), 1)


def dibujar_personaje(surface, t, secundarias, font_c):
    """
    Dibuja el personaje completo.
    t           : tiempo normalizado [0, 1) en loop
    secundarias : dict de bool con qué secundarias están activas
    """
    ang = t * math.pi * 2

    # ── ACCIÓN PRINCIPAL: caminar ────────────────────────────────────────
    # Posición horizontal: va y viene
    ciclo_x = (math.sin(ang * 0.5) + 1) / 2   # 0→1→0
    cx = int(ZONA_X + 80 + ciclo_x * (ANCHO - ZONA_X - 200))
    cy_base = ALTO - 80   # nivel del suelo

    # Piernas (acción principal)
    swing_p = math.sin(ang) * 26
    cadera_y = cy_base - 2
    cadera_x = cx

    # Pie izquierdo
    pie_iz_x = int(cadera_x - swing_p)
    pie_iz_y = cy_base
    pygame.draw.line(surface, C_CUERPO,
                     (cadera_x, cadera_y - 40),
                     (pie_iz_x, pie_iz_y - 20), 5)
    pygame.draw.line(surface, C_CUERPO,
                     (pie_iz_x, pie_iz_y - 20),
                     (pie_iz_x, pie_iz_y), 5)
    pygame.draw.ellipse(surface, C_ZAPATO,
                        (pie_iz_x - 14, pie_iz_y - 8, 28, 14))

    # Pie derecho
    pie_de_x = int(cadera_x + swing_p)
    pie_de_y = cy_base
    pygame.draw.line(surface, C_CUERPO,
                     (cadera_x, cadera_y - 40),
                     (pie_de_x, pie_de_y - 20), 5)
    pygame.draw.line(surface, C_CUERPO,
                     (pie_de_x, pie_de_y - 20),
                     (pie_de_x, pie_de_y), 5)
    pygame.draw.ellipse(surface, C_ZAPATO,
                        (pie_de_x - 14, pie_de_y - 8, 28, 14))

    # Torso
    torso_y = cy_base - 42
    torso_top = cy_base - 110
    bob = math.sin(ang * 2) * 3   # rebote vertical suave al caminar
    torso_y   += bob
    torso_top += bob

    pygame.draw.line(surface, C_ROPA,
                     (cx, torso_y), (cx, torso_top), 14)

    # Brazos (opuestos a las piernas)
    swing_b = -math.sin(ang) * 28
    hombro_y = int(torso_top + 14 + bob)
    # Brazo izquierdo
    pygame.draw.line(surface, C_PIEL,
                     (cx, hombro_y),
                     (int(cx - 22 + swing_b), int(hombro_y + 38)), 4)
    # Brazo derecho
    pygame.draw.line(surface, C_PIEL,
                     (cx, hombro_y),
                     (int(cx + 22 - swing_b), int(hombro_y + 38)), 4)

    # Cabeza
    cabeza_cx = cx
    cabeza_cy = int(torso_top - 22 + bob)
    pygame.draw.circle(surface, C_PIEL, (cabeza_cx, cabeza_cy), 22)

    # ── SECUNDARIA 1: Expresión facial / parpadeo ────────────────────────
    ojo_iz = (cabeza_cx - 8, cabeza_cy - 4)
    ojo_de = (cabeza_cx + 8, cabeza_cy - 4)

    if secundarias[1]:
        # Parpadeo: cada ~2 segundos (ang ≈ múltiplo de 2π con fase)
        fase_parpadeo = (ang * 0.3) % (math.pi * 2)
        parpadeando = fase_parpadeo > math.pi * 1.85
        # Boca: sonríe al ritmo de la música imaginaria
        sonrisa = 0.5 + math.sin(ang * 0.7) * 0.3

        if parpadeando:
            pygame.draw.line(surface, TEXTO, ojo_iz,
                             (ojo_iz[0] + 8, ojo_iz[1]), 2)
            pygame.draw.line(surface, TEXTO, ojo_de,
                             (ojo_de[0] + 8, ojo_de[1]), 2)
        else:
            pygame.draw.circle(surface, TEXTO, ojo_iz, 4)
            pygame.draw.circle(surface, (255,255,255), (ojo_iz[0]-1, ojo_iz[1]-1), 1)
            pygame.draw.circle(surface, TEXTO, ojo_de, 4)
            pygame.draw.circle(surface, (255,255,255), (ojo_de[0]-1, ojo_de[1]-1), 1)

        # Sonrisa
        rect_boca = pygame.Rect(cabeza_cx - 9, cabeza_cy + 6, 18, 10)
        pygame.draw.arc(surface, TEXTO, rect_boca,
                        math.pi + 0.3 * (1 - sonrisa),
                        math.pi * 2 - 0.3 * (1 - sonrisa), 2)
        # Mejillas
        mj_alpha = int(80 + sonrisa * 100)
        mj = pygame.Surface((16, 10), pygame.SRCALPHA)
        pygame.draw.ellipse(mj, (*C_MEJILLA, mj_alpha), (0,0,16,10))
        surface.blit(mj, (cabeza_cx - 22, cabeza_cy + 4))
        surface.blit(mj, (cabeza_cx + 6,  cabeza_cy + 4))
    else:
        # Ojos neutros sin secundaria
        pygame.draw.circle(surface, TEXTO, ojo_iz, 4)
        pygame.draw.circle(surface, TEXTO, ojo_de, 4)
        pygame.draw.line(surface, TEXTO,
                         (cabeza_cx - 6, cabeza_cy + 8),
                         (cabeza_cx + 6, cabeza_cy + 8), 2)

    # ── SECUNDARIA 2: Pelo al viento ─────────────────────────────────────
    if secundarias[2]:
        retraso = 0.18
        ang_pelo = ang - retraso * math.pi * 2
        swing_pelo = math.sin(ang_pelo) * 12 + math.sin(ang_pelo * 1.7) * 5
        puntos_pelo = [
            (cabeza_cx - 10, cabeza_cy - 18),
            (cabeza_cx - 5  + int(swing_pelo * 0.4), cabeza_cy - 32),
            (cabeza_cx + 4  + int(swing_pelo * 0.8), cabeza_cy - 38),
            (cabeza_cx + 14 + int(swing_pelo),       cabeza_cy - 28),
            (cabeza_cx + 18 + int(swing_pelo * 1.1), cabeza_cy - 14),
        ]
        if len(puntos_pelo) >= 2:
            pygame.draw.lines(surface, C_PELO, False, puntos_pelo, 5)
        # mechón frontal
        pygame.draw.line(surface, C_PELO,
                         (cabeza_cx - 8, cabeza_cy - 20),
                         (cabeza_cx - 8 + int(swing_pelo * 0.3), cabeza_cy - 30), 4)
    else:
        # Pelo estático
        pygame.draw.arc(surface, C_PELO,
                        pygame.Rect(cabeza_cx - 22, cabeza_cy - 40, 44, 30),
                        0, math.pi, 6)

    # ── SECUNDARIA 3: Bolso colgando ─────────────────────────────────────
    if secundarias[3]:
        # El bolso cuelga del brazo izquierdo con retraso y péndulo
        retraso_bolso = 0.25
        ang_bolso = ang - retraso_bolso * math.pi * 2
        pendulo = math.sin(ang_bolso) * 18
        brazo_iz_x = int(cx - 22 + swing_b)
        brazo_iz_y = int(hombro_y + 38)
        bolso_x = brazo_iz_x + int(pendulo)
        bolso_y = brazo_iz_y + 20
        # Correa
        pygame.draw.line(surface, C_BOLSO,
                         (brazo_iz_x, brazo_iz_y),
                         (bolso_x, bolso_y - 8), 2)
        # Bolso
        pygame.draw.rect(surface, C_BOLSO,
                         (bolso_x - 14, bolso_y - 8, 28, 22),
                         border_radius=5)
        pygame.draw.rect(surface, (200, 120, 210),
                         (bolso_x - 14, bolso_y - 8, 28, 22),
                         2, border_radius=5)
        # Hebilla
        pygame.draw.rect(surface, (220, 190, 50),
                         (bolso_x - 5, bolso_y + 1, 10, 6),
                         border_radius=2)
    else:
        # Brazo sin bolso (ya dibujado arriba)
        pass

    # ── SECUNDARIA 4: Respiración (torso sube/baja) ──────────────────────
    if secundarias[4]:
        resp = math.sin(ang * 0.8) * 4   # ritmo distinto al de caminar
        # Línea extra en el torso para mostrar respiración
        pygame.draw.ellipse(surface, C_ROPA,
                            (cx - 8, int(torso_top + 5 + bob + resp), 16, 10))
        # Indicador visual sutil
        s = pygame.Surface((20, 8), pygame.SRCALPHA)
        alpha = int(80 + math.sin(ang * 0.8) * 60)
        pygame.draw.ellipse(s, (*C_ROPA, alpha), (0,0,20,8))
        surface.blit(s, (cx - 10, int(torso_top + bob + resp)))

    return cabeza_cx, cabeza_cy, bob


def dibujar_panel(surface, font_g, font_c, t, reproduciendo, secundarias):
    pygame.draw.rect(surface, PANEL_BG, (0, 0, 220, ALTO))
    pygame.draw.line(surface, SUELO_C, (220, 0), (220, ALTO), 1)

    surface.blit(font_g.render("ACCIÓN", True, C_CUERPO), (14, 14))
    surface.blit(font_g.render("SECUNDARIA", True, C_CUERPO), (14, 30))

    pygame.draw.line(surface, SUELO_C, (14, 52), (202, 52), 1)

    desc = [
        "Movimientos que apoyan",
        "la acción principal sin",
        "competir con ella.",
        "",
        "Principal: CAMINAR",
    ]
    for i, l in enumerate(desc):
        col = C_ROPA if l.startswith("Principal") else TEXTO_INFO
        surface.blit(font_c.render(l, True, col), (14, 60 + i*16))

    pygame.draw.line(surface, SUELO_C, (14, 148), (202, 148), 1)

    # Secundarias con toggle
    items = [
        (1, "Expresión / parpadeo", C_MEJILLA),
        (2, "Pelo al viento",       C_PELO),
        (3, "Bolso (péndulo)",      C_BOLSO),
        (4, "Respiración",          C_ROPA),
    ]
    surface.blit(font_g.render("Secundarias (1-4):", True, TEXTO), (14, 156))
    for idx, (num, nombre, color) in enumerate(items):
        activo = secundarias[num]
        estado = "ON " if activo else "OFF"
        col_est = color if activo else TEXTO_INFO
        txt = font_g.render(f"[{num}] {estado}  {nombre}", True, col_est)
        surface.blit(txt, (14, 176 + idx * 24))

    pygame.draw.line(surface, SUELO_C, (14, 278), (202, 278), 1)

    controles = [
        "1 2 3 4  activar/desactivar",
        "ESPACIO  play / pausa",
        "R         reiniciar",
        "ESC       salir",
    ]
    surface.blit(font_g.render("Controles:", True, TEXTO), (14, 288))
    for i, c in enumerate(controles):
        surface.blit(font_c.render(c, True, TEXTO_INFO), (14, 308 + i*20))

    pygame.draw.line(surface, SUELO_C, (14, 395), (202, 395), 1)

    consejo = [
        "Tip: desactiva todas",
        "y actívalas de una en",
        "una para ver el efecto",
        "de cada secundaria.",
    ]
    for i, l in enumerate(consejo):
        surface.blit(font_c.render(l, True, TEXTO_INFO), (14, 405 + i*17))

    # Progreso
    pygame.draw.line(surface, SUELO_C, (14, 477), (202, 477), 1)
    bw = 192
    pygame.draw.rect(surface, (210,208,200), (14, 488, bw, 8), border_radius=4)
    pygame.draw.rect(surface, C_CUERPO, (14, 488, int(t * bw), 8), border_radius=4)


def main():
    pygame.init()
    screen = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("Acción Secundaria — Principio de Animación")
    clock = pygame.time.Clock()

    font_g = pygame.font.SysFont("Arial", 13, bold=True)
    font_c = pygame.font.SysFont("Arial", 11)

    t             = 0.0
    reproduciendo = True
    secundarias   = {1: True, 2: True, 3: True, 4: True}

    teclas = {
        pygame.K_1: 1, pygame.K_2: 2,
        pygame.K_3: 3, pygame.K_4: 4,
    }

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
                elif event.key in teclas:
                    n = teclas[event.key]
                    secundarias[n] = not secundarias[n]

        if reproduciendo:
            t = (t + dt * 0.18) % 1.0

        screen.fill(FONDO)
        dibujar_fondo_escena(screen, font_c)
        dibujar_personaje(screen, t, secundarias, font_c)
        dibujar_panel(screen, font_g, font_c, t, reproduciendo, secundarias)

        pygame.display.flip()


if __name__ == "__main__":
    main()
