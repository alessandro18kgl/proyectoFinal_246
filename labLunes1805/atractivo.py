import pygame
import math
import sys

ANCHO, ALTO = 780, 540
FPS = 60

FONDO = (18, 14, 28)  # fondo oscuro dramático
FONDO2 = (28, 20, 42)
TEXTO = (220, 215, 230)
TEXTO_INFO = (140, 130, 155)
PANEL_BG = (28, 22, 44)
BORDE_PANEL = (60, 45, 80)

# Colores del villano
C_CAPA = (30, 20, 50)  # negro/morado muy oscuro
C_CAPA_BORDE = (80, 55, 110)
C_TRAJE = (45, 30, 70)
C_PIEL = (200, 185, 160)  # piel pálida
C_OJO = (180, 30, 30)  # ojos rojos
C_ESC = (160, 180, 50)  # esclera amarilla/verdosa
C_PELO = (15, 10, 25)  # negro profundo
C_ORO = (210, 170, 40)  # detalles dorados
C_RAYO = (120, 60, 200)  # destellos mágicos
C_SOMBRA = (10, 5, 20)

POSES = {
    1: {"nombre": "AMENAZA", "desc": "Se inclina hacia el espectador, dominante"},
    2: {"nombre": "BURLA", "desc": "Carcajada elegante, se siente superior"},
    3: {"nombre": "PODER", "desc": "Reposo regio, controla sin moverse"},
}

pose_actual = 3


def ease_in_out(t):
    return t * t * (3 - 2 * t)


def dibujar_fondo(surface, t):
    """Fondo dramático con viñeta y partículas mágicas."""
    surface.fill(FONDO)

    # Gradiente radial simulado (viñeta)
    cx, cy = ANCHO // 2, ALTO // 2
    for r in range(300, 0, -20):
        alpha = int((1 - r / 300) * 60)
        s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        pygame.draw.ellipse(s, (*FONDO2, alpha), (0, 0, r * 2, r * 2))
        surface.blit(s, (cx - r, cy - r))

    # Partículas mágicas flotando
    for i in range(12):
        fase = t * 1.2 + i * 0.52
        px = int(180 + i * 52 + math.sin(fase + i) * 25)
        py = int(ALTO - 80 - abs(math.sin(fase * 0.7 + i * 0.3)) * 200)
        alpha = int(60 + math.sin(fase) * 50)
        r_p = 2 + int(math.sin(fase * 1.3) * 1.5)
        ps = pygame.Surface((r_p * 4, r_p * 4), pygame.SRCALPHA)
        pygame.draw.circle(ps, (*C_RAYO, max(0, alpha)), (r_p * 2, r_p * 2), r_p)
        surface.blit(ps, (px - r_p * 2, py - r_p * 2))

    # Suelo con reflejo
    pygame.draw.rect(surface, (22, 16, 34), (0, ALTO - 80, ANCHO, 80))
    pygame.draw.line(surface, BORDE_PANEL, (0, ALTO - 80), (ANCHO, ALTO - 80), 1)


def dibujar_sombra_villano(surface, cx, cy_base, escala_x):
    """Sombra dramática alargada en el suelo."""
    puntos = [
        (cx - int(40 * escala_x), cy_base),
        (cx + int(40 * escala_x), cy_base),
        (cx + int(90 * escala_x), cy_base + 15),
        (cx - int(90 * escala_x), cy_base + 15),
    ]
    s = pygame.Surface((ANCHO, 40), pygame.SRCALPHA)
    pygame.draw.polygon(s, (*C_SOMBRA, 120), [(p[0], p[1] - cy_base + 5) for p in puntos])
    surface.blit(s, (0, cy_base - 5))


def dibujar_villano(surface, t, pose, font_c):
    """
    Villano con atractivo oscuro:
    - Formas angulares y afiladas
    - Silueta dramática con capa
    - Movimientos elegantes y amenazantes
    - Paleta de colores intencionada
    """
    ang = t * math.pi * 2
    cx = 430
    base = ALTO - 80

    # Parámetros según la pose
    if pose == 1:  # AMENAZA
        lean = math.sin(ang * 0.8) * 8 + 15  # inclinado hacia adelante
        cabeza_rot = -0.25 + math.sin(ang * 0.6) * 0.1
        brazo_iz = math.sin(ang * 0.9) * 20 + 35  # brazo extendido amenazante
        brazo_de = -15 + math.sin(ang * 1.1) * 10
        capa_swing = math.sin(ang * 0.7) * 20
        bob = math.sin(ang * 1.5) * 3
        ojo_abierto = 0.6
        boca_modo = "fria"
        rayo_activo = True

    elif pose == 2:  # BURLA
        lean = math.sin(ang * 0.5) * 12
        cabeza_rot = math.sin(ang * 0.6) * 0.2
        brazo_iz = math.sin(ang * 0.8) * 35 - 20
        brazo_de = math.sin(ang * 0.8 + 1.0) * 30 + 20
        capa_swing = math.sin(ang * 0.6) * 35
        bob = math.sin(ang * 2.0) * 6  # rebota de risa
        ojo_abierto = 0.3  # ojos entrecerrados
        boca_modo = "risa"
        rayo_activo = False

    else:  # PODER / REPOSO
        lean = math.sin(ang * 0.3) * 5
        cabeza_rot = math.sin(ang * 0.4) * 0.08
        brazo_iz = -30 + math.sin(ang * 0.5) * 8
        brazo_de = 30 - math.sin(ang * 0.5) * 8
        capa_swing = math.sin(ang * 0.4) * 10
        bob = math.sin(ang * 0.8) * 2
        ojo_abierto = 1.0
        boca_modo = "desden"
        rayo_activo = False

    # ── Capa (detrás del cuerpo) ──────────────────────────────────────────
    # La capa es la silueta más icónica — forma de diamante invertido
    capa_puntos = [
        (cx + int(lean * 0.3), base - 95 + bob),  # hombro izq
        (cx + int(lean * 0.3) + 35, base - 92 + bob),  # hombro der
        (cx + 80 + int(capa_swing), base - 20),  # esquina der
        (cx, base + 5),  # punta centro
        (cx - 80 - int(capa_swing), base - 20),  # esquina izq
    ]
    # Relleno oscuro
    pygame.draw.polygon(surface, C_CAPA, capa_puntos)
    # Borde sutil con color
    pygame.draw.polygon(surface, C_CAPA_BORDE, capa_puntos, 2)

    # Detalles interiores de la capa (pliegues)
    for i in range(1, 4):
        frac = i / 4
        px_l = int(cx - (80 + capa_swing) * frac + lean * 0.3)
        px_r = int(cx + (80 + capa_swing) * frac + lean * 0.3)
        py = int(base - 90 + bob + frac * 90)
        pygame.draw.line(surface, C_CAPA_BORDE,
                         (int(cx + lean * 0.3), int(base - 94 + bob)),
                         (px_l, py), 1)
        pygame.draw.line(surface, C_CAPA_BORDE,
                         (int(cx + lean * 0.3) + 35, int(base - 92 + bob)),
                         (px_r, py), 1)

    # ── Piernas (pantalón oscuro, botas afiladas) ─────────────────────────
    pier_iz = math.sin(ang * 0.9) * 12
    pier_de = math.sin(ang * 0.9 + 0.5) * 10
    for lado, swing_p, grosor in [(-1, pier_iz, 5), (1, pier_de, 4)]:
        px = int(cx + lean * 0.2 + lado * 14 + swing_p)
        pygame.draw.line(surface, C_TRAJE,
                         (int(cx + lean * 0.2 + lado * 10), base - 40 + bob),
                         (px, base - 5), grosor)
        # Bota con punta angular (villano)
        bota_pts = [
            (px - 8, base - 5),
            (px + 8, base - 5),
            (px + 18, base),  # punta afilada
            (px - 10, base),
        ]
        pygame.draw.polygon(surface, C_SOMBRA, bota_pts)
        pygame.draw.polygon(surface, C_CAPA_BORDE, bota_pts, 1)

    # ── Torso (traje anguloso con cuello alto) ────────────────────────────
    torso_top = base - 100 + bob
    torso_bot = base - 40 + bob
    torso_pts = [
        (cx + int(lean * 0.3) - 18, torso_top + 10),
        (cx + int(lean * 0.3) + 20, torso_top + 10),
        (cx + int(lean * 0.2) + 16, torso_bot),
        (cx + int(lean * 0.2) - 14, torso_bot),
    ]
    pygame.draw.polygon(surface, C_TRAJE, torso_pts)
    # Detalle dorado: botones centrales
    for i in range(3):
        by = int(torso_top + 18 + i * 18)
        bx = int(cx + lean * 0.25)
        pygame.draw.circle(surface, C_ORO, (bx, by), 3)

    # Cuello alto
    cuello_cx = int(cx + lean * 0.35)
    pygame.draw.rect(surface, C_TRAJE,
                     (cuello_cx - 8, int(torso_top - 5), 16, 16))

    # ── Brazos ────────────────────────────────────────────────────────────
    hom_y = int(torso_top + 12)
    # Brazo izquierdo
    hom_iz_x = int(cx + lean * 0.3) - 18
    mano_iz_x = int(hom_iz_x - 20 + brazo_iz * 0.5)
    mano_iz_y = int(hom_y + 40 + abs(brazo_iz) * 0.2)
    pygame.draw.line(surface, C_TRAJE, (hom_iz_x, hom_y), (mano_iz_x, mano_iz_y), 6)
    # Mano con dedos largos y huesudos
    for d in range(4):
        dx = mano_iz_x - 8 + d * 5
        pygame.draw.line(surface, C_PIEL,
                         (mano_iz_x - 6 + d * 4, mano_iz_y),
                         (dx - 2 + int(brazo_iz * 0.05), mano_iz_y + 12 + (d % 2) * 3), 2)

    # Brazo derecho
    hom_de_x = int(cx + lean * 0.3) + 20
    mano_de_x = int(hom_de_x + 15 + brazo_de * 0.5)
    mano_de_y = int(hom_y + 35)
    pygame.draw.line(surface, C_TRAJE, (hom_de_x, hom_y), (mano_de_x, mano_de_y), 5)
    for d in range(4):
        pygame.draw.line(surface, C_PIEL,
                         (mano_de_x - 6 + d * 4, mano_de_y),
                         (mano_de_x - 4 + d * 4, mano_de_y + 10 + (d % 2) * 3), 2)

    # Rayo mágico (pose amenaza)
    if rayo_activo:
        intensidad = 0.5 + math.sin(ang * 3) * 0.5
        for r_i in range(5):
            rp_x = int(mano_iz_x - 5 + r_i * 8 + math.sin(ang * 4 + r_i) * 4)
            rp_y = int(mano_iz_y + 14 + r_i * 10)
            alpha_r = int(200 * intensidad * (1 - r_i / 5))
            rs = pygame.Surface((10, 10), pygame.SRCALPHA)
            pygame.draw.circle(rs, (*C_RAYO, alpha_r), (5, 5), 4)
            surface.blit(rs, (rp_x - 5, rp_y - 5))

    # ── Cabeza (forma angular, mentón puntiagudo) ──────────────────────────
    cabeza_cx = int(cx + lean * 0.45 + cabeza_rot * 15)
    cabeza_cy = int(torso_top - 28 + bob)

    # Forma angular de la cabeza (no círculo — rombo suavizado)
    cab_puntos = [
        (cabeza_cx, cabeza_cy - 28),  # coronilla
        (cabeza_cx + 20, cabeza_cy - 8),  # sien derecha
        (cabeza_cx + 16, cabeza_cy + 14),  # mejilla derecha
        (cabeza_cx, cabeza_cy + 26),  # mentón puntiagudo
        (cabeza_cx - 16, cabeza_cy + 14),  # mejilla izquierda
        (cabeza_cx - 18, cabeza_cy - 8),  # sien izquierda
    ]
    pygame.draw.polygon(surface, C_PIEL, cab_puntos)
    pygame.draw.polygon(surface, (160, 145, 120), cab_puntos, 1)

    # Pelo negro con pico de viuda (icónico de villanos)
    pelo_pts = [
        (cabeza_cx - 20, cabeza_cy - 8),
        (cabeza_cx - 10, cabeza_cy - 30),
        (cabeza_cx, cabeza_cy - 20),  # pico central
        (cabeza_cx + 10, cabeza_cy - 32),
        (cabeza_cx + 20, cabeza_cy - 10),
    ]
    pygame.draw.polygon(surface, C_PELO, pelo_pts)

    # Ojos: almendrados, rojos, con pupila vertical (reptil/maligno)
    r_ojo_x = int(7 + ojo_abierto * 2)
    r_ojo_y = int(4 * ojo_abierto)
    for lado, ox_off in [(-1, -9), (1, 7)]:
        ox = cabeza_cx + ox_off + int(cabeza_rot * 8)
        oy = cabeza_cy - 4
        # Esclera
        pygame.draw.ellipse(surface, C_ESC,
                            (ox - r_ojo_x, oy - r_ojo_y, r_ojo_x * 2, r_ojo_y * 2))
        # Iris rojo
        pygame.draw.ellipse(surface, C_OJO,
                            (ox - r_ojo_x + 2, oy - r_ojo_y + 1,
                             r_ojo_x * 2 - 4, r_ojo_y * 2 - 2))
        # Pupila vertical (ranura)
        if r_ojo_y > 1:
            pygame.draw.ellipse(surface, (5, 0, 5),
                                (ox - 2, oy - r_ojo_y + 1, 4, r_ojo_y * 2 - 2))
        # Reflejo malévolo
        pygame.draw.circle(surface, (255, 220, 180), (ox - 2, oy - 1), 1)

    # Cejas: muy arqueadas hacia adentro (expresión malévola clásica)
    for lado, ox_off in [(-1, -9), (1, 7)]:
        ox = cabeza_cx + ox_off + int(cabeza_rot * 8)
        oy = cabeza_cy - 4
        ang_ceja = 0.5 * lado * (1 + abs(math.sin(ang * 0.4)) * 0.3)
        pygame.draw.line(surface, C_PELO,
                         (ox - 8, oy - r_ojo_y - 3 + int(ang_ceja * 5)),
                         (ox + 8, oy - r_ojo_y - 3 - int(ang_ceja * 5)), 3)

    # Nariz afilada y larga
    pygame.draw.polygon(surface, (170, 150, 125), [
        (cabeza_cx + int(cabeza_rot * 5), cabeza_cy + 2),
        (cabeza_cx + int(cabeza_rot * 5) + 4, cabeza_cy + 12),
        (cabeza_cx + int(cabeza_rot * 5) - 1, cabeza_cy + 11),
    ])

    # Boca según la pose
    boca_y = cabeza_cy + 16
    boca_x = cabeza_cx + int(cabeza_rot * 6)
    if boca_modo == "fria":
        # Sonrisa fría de un lado
        pygame.draw.arc(surface, (120, 60, 50),
                        pygame.Rect(boca_x - 10, boca_y - 3, 20, 10),
                        math.pi * 1.2, math.pi * 1.85, 2)
    elif boca_modo == "risa":
        apertura = int(4 + math.sin(ang * 2) * 3)
        pygame.draw.ellipse(surface, (80, 30, 30),
                            (boca_x - 12, boca_y - 2, 24, 8 + apertura))
        pygame.draw.ellipse(surface, (220, 200, 180),
                            (boca_x - 10, boca_y - 1, 20, 5))
    else:  # desden
        pygame.draw.line(surface, (120, 60, 50),
                         (boca_x - 9, boca_y + 2),
                         (boca_x + 9, boca_y - 1), 2)

    # Cicatriz (detalle de carácter — no es cruel, es diseño)
    pygame.draw.line(surface, (150, 110, 100),
                     (cabeza_cx + 12 + int(cabeza_rot * 5), cabeza_cy + 4),
                     (cabeza_cx + 16 + int(cabeza_rot * 5), cabeza_cy + 12), 1)

    # ── Cuello y detalle de cuello alto ──────────────────────────────────
    pygame.draw.rect(surface, C_PIEL,
                     (cuello_cx - 6, int(torso_top + 2), 12, 14))

    # Sombra del villano
    dibujar_sombra_villano(surface, cx, base, 1.2 + math.sin(ang * 0.5) * 0.1)

    return cabeza_cx, cabeza_cy


def dibujar_panel(surface, font_g, font_c, t, reproduciendo, pose):
    pygame.draw.rect(surface, PANEL_BG, (0, 0, 215, ALTO))
    pygame.draw.line(surface, BORDE_PANEL, (215, 0), (215, ALTO), 1)

    surface.blit(font_g.render("ATRACTIVO", True, C_ORO), (12, 14))
    surface.blit(font_g.render("(Appeal)", True, TEXTO_INFO), (12, 30))

    pygame.draw.line(surface, BORDE_PANEL, (12, 52), (200, 52), 1)

    desc = [
        "Atractivo ≠ bonito.",
        "El villano también tiene",
        "atractivo: presencia,",
        "carisma y diseño claro.",
        "",
        "Claves del villano:",
    ]
    for i, l in enumerate(desc):
        col = C_ORO if "Claves" in l else TEXTO_INFO
        surface.blit(font_c.render(l, True, col), (12, 60 + i * 17))

    claves = [
        "✓ Formas angulares",
        "✓ Silueta inconfundible",
        "✓ Paleta oscura intencional",
        "✓ Movimiento elegante",
        "✓ Pico de viuda (icónico)",
        "✓ Ojos con pupila reptil",
        "✓ Dedos largos y huesudos",
    ]
    for i, c in enumerate(claves):
        surface.blit(font_c.render(c, True, C_RAYO), (12, 164 + i * 17))

    pygame.draw.line(surface, BORDE_PANEL, (12, 288), (200, 288), 1)

    nv = POSES[pose]
    surface.blit(font_g.render("Pose actual:", True, TEXTO), (12, 296))
    surface.blit(font_g.render(nv["nombre"], True, C_ORO), (12, 312))
    surface.blit(font_c.render(nv["desc"], True, TEXTO_INFO), (12, 330))

    pygame.draw.line(surface, BORDE_PANEL, (12, 352), (200, 352), 1)

    controles = [
        "1   amenaza",
        "2   burla / risa",
        "3   poder / reposo",
        "ESPACIO  play / pausa",
        "R         reiniciar",
        "ESC       salir",
    ]
    surface.blit(font_g.render("Controles:", True, TEXTO), (12, 360))
    for i, c in enumerate(controles):
        surface.blit(font_c.render(c, True, TEXTO_INFO), (12, 378 + i * 20))

    pygame.draw.line(surface, BORDE_PANEL, (12, 500), (200, 500), 1)
    bw = 190
    pygame.draw.rect(surface, (40, 30, 60), (12, 510, bw, 8), border_radius=4)
    prog = int((t % 1.0) * bw)
    pygame.draw.rect(surface, C_ORO, (12, 510, prog, 8), border_radius=4)


def main():
    pygame.init()
    screen = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("Atractivo (Appeal) — El Villano — Principio de Animación")
    clock = pygame.time.Clock()

    font_g = pygame.font.SysFont("Arial", 13, bold=True)
    font_c = pygame.font.SysFont("Arial", 11)

    t = 0.0
    reproduciendo = True
    pose = 3

    teclas_pose = {pygame.K_1: 1, pygame.K_2: 2, pygame.K_3: 3}

    while True:
        dt = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit();
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit();
                    sys.exit()
                elif event.key == pygame.K_SPACE:
                    reproduciendo = not reproduciendo
                elif event.key == pygame.K_r:
                    t = 0.0
                elif event.key in teclas_pose:
                    pose = teclas_pose[event.key]

        if reproduciendo:
            t += dt * 0.5

        dibujar_fondo(screen, t)
        dibujar_villano(screen, t, pose, font_c)
        dibujar_panel(screen, font_g, font_c, t, reproduciendo, pose)

        pygame.display.flip()


if __name__ == "__main__":
    main()