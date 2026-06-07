import pygame
import math
import sys

# ─── Configuración ────────────────────────────────────────────────────────────
ANCHO, ALTO = 700, 450
FPS = 12          # Frames por segundo (velocidad de la animación)
TOTAL_FRAMES = 24 # Cuántos frames tiene la animación completa

# Paleta de colores
FONDO       = (245, 244, 240)
LINEA_SUELO = (180, 178, 170)
FIGURA      = (55, 138, 221)   # Azul para el personaje
FIGURA_PREV = (55, 138, 221, 60)  # Huella (onion skin)
TEXTO       = (60, 60, 58)
TEXTO_INFO  = (80, 80, 78)
PANEL_BG    = (235, 233, 228)
NARANJA     = (239, 159, 39)
VERDE       = (99, 153, 34)


def dibujar_figura(surface, frame, escala=1.0, ox=0, oy=0, alpha=255):
    """
    Dibuja el personaje (figura de palo) para el frame dado.
    Animación directa: cada valor se calcula libremente cuadro a cuadro.
    """
    t = (frame / TOTAL_FRAMES) * math.pi * 2

    # Posición vertical del cuerpo (salto senoidal)
    cy_base = ALTO - 130
    salto = abs(math.sin(t)) * 100
    cy = cy_base - salto

    # Centro horizontal
    cx = ANCHO // 2

    # Inclinación del torso
    lean = math.sin(t) * 15

    # Oscilación de piernas y brazos (movimiento libre, no controlado)
    pierna = math.sin(t) * 30
    brazo  = -math.sin(t + 0.3) * 35  # Ligeramente desfasado (orgánico)

    # Escuadra de referencia para escalado
    r = int(18 * escala)       # Radio de la cabeza
    torso = int(45 * escala)   # Longitud del torso
    ext   = int(35 * escala)   # Extensión de extremidades

    # ── Cabeza ──────────────────────────────────────────────
    pygame.draw.circle(surface, FIGURA, (int(cx + ox), int(cy + oy)), r, 3)
    # Ojos (detalle de animación directa: se mueven libremente)
    ojo_off = int(lean / 5)
    pygame.draw.circle(surface, FIGURA, (int(cx - 5 + ox + ojo_off), int(cy - 3 + oy)), 2, 2)
    pygame.draw.circle(surface, FIGURA, (int(cx + 5 + ox + ojo_off), int(cy - 3 + oy)), 2, 2)

    # ── Torso ───────────────────────────────────────────────
    hombro_x = cx + ox
    hombro_y = int(cy + r + oy)
    cadera_x = int(cx + lean + ox)
    cadera_y = int(cy + r + torso + oy)
    pygame.draw.line(surface, FIGURA, (hombro_x, hombro_y), (cadera_x, cadera_y), 3)

    # ── Piernas (animación directa: ángulo libre) ────────────
    pygame.draw.line(surface, FIGURA,
                     (cadera_x, cadera_y),
                     (int(cadera_x - pierna + ox - ox), int(cadera_y + ext + oy - oy)),
                     3)
    pygame.draw.line(surface, FIGURA,
                     (cadera_x, cadera_y),
                     (int(cadera_x + pierna), int(cadera_y + ext)),
                     3)
    # Pies
    pie_off = int(pierna * 0.3)
    pygame.draw.line(surface, FIGURA,
                     (int(cadera_x - pierna), int(cadera_y + ext)),
                     (int(cadera_x - pierna + pie_off), int(cadera_y + ext + 8)),
                     3)
    pygame.draw.line(surface, FIGURA,
                     (int(cadera_x + pierna), int(cadera_y + ext)),
                     (int(cadera_x + pierna - pie_off), int(cadera_y + ext + 8)),
                     3)

    # ── Brazos (ligeramente desfasados del cuerpo) ───────────
    pygame.draw.line(surface, FIGURA,
                     (hombro_x, hombro_y + 8),
                     (int(hombro_x - 20 + brazo), int(hombro_y + ext - 5)),
                     3)
    pygame.draw.line(surface, FIGURA,
                     (hombro_x, hombro_y + 8),
                     (int(hombro_x + 20 - brazo), int(hombro_y + ext - 5)),
                     3)


def dibujar_panel_info(surface, font_grande, font_chico, frame, reproduciendo):
    """Panel lateral con información de la animación directa."""
    # Fondo del panel
    pygame.draw.rect(surface, PANEL_BG, (0, 0, 200, ALTO))
    pygame.draw.line(surface, LINEA_SUELO, (200, 0), (200, ALTO), 1)

    # Título
    titulo = font_grande.render("DIRECTA", True, FIGURA)
    surface.blit(titulo, (16, 20))

    # Descripción
    lineas = [
        "Frame por frame,",
        "sin poses previas.",
        "Movimiento libre",
        "y orgánico.",
    ]
    for i, linea in enumerate(lineas):
        txt = font_chico.render(linea, True, TEXTO_INFO)
        surface.blit(txt, (16, 55 + i * 18))

    # Separador
    pygame.draw.line(surface, LINEA_SUELO, (16, 135), (184, 135), 1)

    # Frame actual
    f_txt = font_grande.render(f"Frame {frame + 1}/{TOTAL_FRAMES}", True, TEXTO)
    surface.blit(f_txt, (16, 148))

    # Barra de progreso
    barra_w = 168
    pygame.draw.rect(surface, (210, 208, 200), (16, 175, barra_w, 8), border_radius=4)
    progreso = int((frame / TOTAL_FRAMES) * barra_w)
    pygame.draw.rect(surface, FIGURA, (16, 175, progreso, 8), border_radius=4)

    # Estado
    estado = "▐▐ Pausado" if not reproduciendo else "▶ Reproduciendo"
    estado_txt = font_chico.render(estado, True, VERDE if reproduciendo else TEXTO_INFO)
    surface.blit(estado_txt, (16, 195))

    # Controles
    pygame.draw.line(surface, LINEA_SUELO, (16, 220), (184, 220), 1)
    controles = [
        "ESPACIO  ▶/▐▐",
        "← →      frame",
        "R         reiniciar",
        "ESC       salir",
    ]
    for i, ctrl in enumerate(controles):
        txt = font_chico.render(ctrl, True, TEXTO_INFO)
        surface.blit(txt, (16, 232 + i * 20))

    # Etiqueta "Todos los frames son dibujados"
    pygame.draw.line(surface, LINEA_SUELO, (16, 325), (184, 325), 1)
    nota = ["Todos los frames", "se dibujan uno a", "uno (sin claves)."]
    for i, n in enumerate(nota):
        txt = font_chico.render(n, True, NARANJA)
        surface.blit(txt, (16, 338 + i * 18))


def dibujar_escena(surface, font_chico, frame):
    """Dibuja el suelo y la etiqueta de frame en la zona de animación."""
    # Suelo
    pygame.draw.line(surface, LINEA_SUELO, (210, ALTO - 60), (ANCHO - 10, ALTO - 60), 1)

    # Sombra del personaje (elipse aplastada)
    t = (frame / TOTAL_FRAMES) * math.pi * 2
    salto_norm = abs(math.sin(t))
    sombra_w = int(25 + (1 - salto_norm) * 15)
    sombra_alpha = int(80 + (1 - salto_norm) * 60)
    sombra_surface = pygame.Surface((sombra_w * 2, 10), pygame.SRCALPHA)
    pygame.draw.ellipse(sombra_surface, (80, 80, 78, sombra_alpha), (0, 0, sombra_w * 2, 10))
    surface.blit(sombra_surface, (ANCHO // 2 - sombra_w, ALTO - 68))

    # Etiqueta de frame en pantalla
    label = font_chico.render(f"Frame {frame + 1}", True, TEXTO_INFO)
    surface.blit(label, (ANCHO - 90, 20))

    # Huella (onion skin): frame anterior en transparente
    if frame > 0:
        onion = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        # Dibujamos en offscreen con color tenue
        prev_surf = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        prev_surf.fill((0, 0, 0, 0))
        dibujar_figura(prev_surf, frame - 1)
        onion.blit(prev_surf, (0, 0))
        surface.blit(onion, (0, 0))


def main():
    pygame.init()
    screen = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("Animación Directa — PyCharm Demo")
    clock = pygame.time.Clock()

    font_grande = pygame.font.SysFont("Arial", 16, bold=True)
    font_chico  = pygame.font.SysFont("Arial", 12)

    frame       = 0
    reproduciendo = False
    tiempo_acum = 0

    while True:
        dt = clock.tick(60)  # Control a 60 FPS para suavidad de UI

        # ── Eventos ─────────────────────────────────────────
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()
                elif event.key == pygame.K_SPACE:
                    reproduciendo = not reproduciendo
                elif event.key == pygame.K_r:
                    frame = 0; reproduciendo = False; tiempo_acum = 0
                elif event.key == pygame.K_RIGHT:
                    frame = (frame + 1) % TOTAL_FRAMES
                elif event.key == pygame.K_LEFT:
                    frame = (frame - 1) % TOTAL_FRAMES

        # ── Avance automático ────────────────────────────────
        if reproduciendo:
            tiempo_acum += dt
            if tiempo_acum >= 1000 / FPS:
                frame = (frame + 1) % TOTAL_FRAMES
                tiempo_acum = 0

        # ── Dibujo ───────────────────────────────────────────
        screen.fill(FONDO)

        # Zona de escena
        dibujar_escena(screen, font_chico, frame)

        # Personaje (figura principal)
        dibujar_figura(screen, frame)

        # Panel lateral
        dibujar_panel_info(screen, font_grande, font_chico, frame, reproduciendo)

        pygame.display.flip()


if __name__ == "__main__":
    main()
