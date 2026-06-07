
import pygame
import math
import sys

# ─── Configuración ────────────────────────────────────────────────────────────
ANCHO, ALTO = 700, 450
FPS = 12
TOTAL_FRAMES = 24

# Paleta de colores
FONDO        = (245, 244, 240)
LINEA_SUELO  = (180, 178, 170)
COLOR_NORMAL = (55, 138, 221)   # In-between (azul)
COLOR_CLAVE  = (24, 95, 165)    # Pose clave  (azul fuerte)
COLOR_FONDO_CLAVE = (230, 241, 251)
TEXTO        = (60, 60, 58)
TEXTO_INFO   = (80, 80, 78)
PANEL_BG     = (235, 233, 228)
NARANJA      = (239, 159, 39)
VERDE        = (99, 153, 34)
TEAL         = (15, 110, 86)


# ─── Poses clave (keyframes) ──────────────────────────────────────────────────
# Cada pose es un diccionario con los valores del personaje en ese frame.
# La animación de poses clave SOLO define estos momentos importantes.
POSES_CLAVE = {
    0:  {"cy_offset": 0,    "lean": 0,    "pierna": 0,   "brazo": 0,   "etiqueta": "Reposo"},
    6:  {"cy_offset": -80,  "lean": 12,   "pierna": 28,  "brazo": -30, "etiqueta": "Cima"},
    12: {"cy_offset": 0,    "lean": 0,    "pierna": 0,   "brazo": 0,   "etiqueta": "Aterrizaje"},
    18: {"cy_offset": -80,  "lean": -12,  "pierna": -28, "brazo": 30,  "etiqueta": "Cima 2"},
}
FRAMES_CLAVE = sorted(POSES_CLAVE.keys())


def ease_in_out(t):
    """Función de suavizado cúbico (ease in-out) para los in-betweens."""
    return t * t * (3 - 2 * t)


def interpolar(frame):
    """
    Calcula los valores del personaje en cualquier frame mediante interpolación
    entre las poses clave adyacentes. Esto es el 'tweening' del pose a pose.
    """
    # Encontrar la pose clave anterior y siguiente
    frame_mod = frame % TOTAL_FRAMES
    anterior = max(f for f in FRAMES_CLAVE if f <= frame_mod)
    siguiente_list = [f for f in FRAMES_CLAVE if f > frame_mod]

    if not siguiente_list:
        # Interpolar entre la última clave y la primera (loop)
        siguiente = FRAMES_CLAVE[0] + TOTAL_FRAMES
        pose_sig  = POSES_CLAVE[FRAMES_CLAVE[0]]
    else:
        siguiente = siguiente_list[0]
        pose_sig  = POSES_CLAVE[siguiente]

    pose_ant = POSES_CLAVE[anterior]
    rango    = siguiente - anterior
    t_raw    = (frame_mod - anterior) / rango if rango > 0 else 0
    t        = ease_in_out(t_raw)  # ← suavizado

    # Interpolación lineal de cada propiedad
    return {
        "cy_offset": pose_ant["cy_offset"] + (pose_sig["cy_offset"] - pose_ant["cy_offset"]) * t,
        "lean":      pose_ant["lean"]      + (pose_sig["lean"]      - pose_ant["lean"])      * t,
        "pierna":    pose_ant["pierna"]    + (pose_sig["pierna"]    - pose_ant["pierna"])    * t,
        "brazo":     pose_ant["brazo"]     + (pose_sig["brazo"]     - pose_ant["brazo"])     * t,
    }


def es_frame_clave(frame):
    return frame % TOTAL_FRAMES in FRAMES_CLAVE


def dibujar_figura(surface, frame, color=None):
    """
    Dibuja el personaje usando los valores interpolados (o la pose clave directa).
    Diferencia clave: los valores vienen de la interpolación, no de fórmulas libres.
    """
    vals = interpolar(frame)
    color = color or (COLOR_CLAVE if es_frame_clave(frame) else COLOR_NORMAL)

    cy_base = ALTO - 130
    cx      = ANCHO // 2
    cy      = cy_base + vals["cy_offset"]
    lean    = vals["lean"]
    pierna  = vals["pierna"]
    brazo   = vals["brazo"]

    r     = 18
    torso = 45
    ext   = 35

    # Cabeza
    pygame.draw.circle(surface, color, (int(cx), int(cy)), r, 3)
    pygame.draw.circle(surface, color, (int(cx - 5 + lean/5), int(cy - 3)), 2, 2)
    pygame.draw.circle(surface, color, (int(cx + 5 + lean/5), int(cy - 3)), 2, 2)

    # Torso
    hombro_x = cx
    hombro_y = int(cy + r)
    cadera_x = int(cx + lean)
    cadera_y = int(cy + r + torso)
    pygame.draw.line(surface, color, (hombro_x, hombro_y), (cadera_x, cadera_y), 3)

    # Piernas
    pygame.draw.line(surface, color, (cadera_x, cadera_y), (int(cadera_x - pierna), int(cadera_y + ext)), 3)
    pygame.draw.line(surface, color, (cadera_x, cadera_y), (int(cadera_x + pierna), int(cadera_y + ext)), 3)
    pie_off = int(pierna * 0.3)
    pygame.draw.line(surface, color, (int(cadera_x - pierna), int(cadera_y + ext)), (int(cadera_x - pierna + pie_off), int(cadera_y + ext + 8)), 3)
    pygame.draw.line(surface, color, (int(cadera_x + pierna), int(cadera_y + ext)), (int(cadera_x + pierna - pie_off), int(cadera_y + ext + 8)), 3)

    # Brazos
    pygame.draw.line(surface, color, (hombro_x, hombro_y + 8), (int(hombro_x - 20 + brazo), int(hombro_y + ext - 5)), 3)
    pygame.draw.line(surface, color, (hombro_x, hombro_y + 8), (int(hombro_x + 20 - brazo), int(hombro_y + ext - 5)), 3)


def dibujar_panel_info(surface, font_grande, font_chico, frame, reproduciendo, mostrar_claves):
    """Panel lateral con información de pose a pose."""
    pygame.draw.rect(surface, PANEL_BG, (0, 0, 200, ALTO))
    pygame.draw.line(surface, LINEA_SUELO, (200, 0), (200, ALTO), 1)

    titulo = font_grande.render("POSE A POSE", True, COLOR_CLAVE)
    surface.blit(titulo, (16, 20))

    lineas = ["Poses clave →", "interpolación", "automática", "(tweening)"]
    for i, linea in enumerate(lineas):
        txt = font_chico.render(linea, True, TEXTO_INFO)
        surface.blit(txt, (16, 50 + i * 18))

    pygame.draw.line(surface, LINEA_SUELO, (16, 130), (184, 130), 1)

    frame_mod = frame % TOTAL_FRAMES
    es_clave  = es_frame_clave(frame)

    if es_clave:
        etiqueta = POSES_CLAVE[frame_mod]["etiqueta"]
        t1 = font_grande.render(f"POSE CLAVE", True, COLOR_CLAVE)
        t2 = font_chico.render(f'"{etiqueta}"', True, TEAL)
        surface.blit(t1, (16, 142))
        surface.blit(t2, (16, 162))
    else:
        t1 = font_grande.render(f"Frame {frame_mod + 1}", True, TEXTO)
        t2 = font_chico.render("In-between (tween)", True, COLOR_NORMAL)
        surface.blit(t1, (16, 142))
        surface.blit(t2, (16, 162))

    # Barra de progreso con marcadores de poses clave
    barra_x, barra_y, barra_w = 16, 185, 168
    pygame.draw.rect(surface, (210, 208, 200), (barra_x, barra_y, barra_w, 8), border_radius=4)
    progreso = int((frame_mod / TOTAL_FRAMES) * barra_w)
    c = COLOR_CLAVE if es_clave else COLOR_NORMAL
    pygame.draw.rect(surface, c, (barra_x, barra_y, progreso, 8), border_radius=4)

    # Marcadores de poses clave en la barra
    for fk in FRAMES_CLAVE:
        mx = barra_x + int((fk / TOTAL_FRAMES) * barra_w)
        pygame.draw.rect(surface, COLOR_CLAVE, (mx - 1, barra_y - 2, 3, 12), border_radius=1)

    estado = "▐▐ Pausado" if not reproduciendo else "▶ Reproduciendo"
    st = font_chico.render(estado, True, VERDE if reproduciendo else TEXTO_INFO)
    surface.blit(st, (16, 202))

    pygame.draw.line(surface, LINEA_SUELO, (16, 225), (184, 225), 1)

    # Poses clave listadas
    pk_txt = font_chico.render("Poses clave:", True, TEXTO)
    surface.blit(pk_txt, (16, 234))
    for i, (fk, pose) in enumerate(POSES_CLAVE.items()):
        color_txt = COLOR_CLAVE if frame_mod == fk else TEXTO_INFO
        p = font_chico.render(f"  F{fk+1}: {pose['etiqueta']}", True, color_txt)
        surface.blit(p, (16, 252 + i * 18))

    pygame.draw.line(surface, LINEA_SUELO, (16, 330), (184, 330), 1)

    # Controles
    controles = ["ESPACIO  ▶/▐▐", "← →      frame", "K         ver claves", "R         reiniciar", "ESC       salir"]
    for i, ctrl in enumerate(controles):
        txt = font_chico.render(ctrl, True, TEXTO_INFO)
        surface.blit(txt, (16, 342 + i * 18))


def dibujar_escena(surface, font_chico, frame, mostrar_claves):
    """Dibuja el suelo, sombra y anotaciones en la escena principal."""
    frame_mod = frame % TOTAL_FRAMES

    # Fondo especial si es pose clave
    if es_frame_clave(frame):
        zona = pygame.Surface((ANCHO - 205, ALTO), pygame.SRCALPHA)
        zona.fill((24, 95, 165, 18))
        surface.blit(zona, (205, 0))

    # Suelo
    pygame.draw.line(surface, LINEA_SUELO, (210, ALTO - 60), (ANCHO - 10, ALTO - 60), 1)

    # Sombra
    vals = interpolar(frame)
    salto_norm = abs(vals["cy_offset"]) / 80 if 80 > 0 else 0
    sombra_w = int(25 + (1 - salto_norm) * 15)
    sombra_alpha = int(60 + (1 - salto_norm) * 80)
    ss = pygame.Surface((sombra_w * 2, 10), pygame.SRCALPHA)
    pygame.draw.ellipse(ss, (80, 80, 78, sombra_alpha), (0, 0, sombra_w * 2, 10))
    surface.blit(ss, (ANCHO // 2 - sombra_w, ALTO - 68))

    # Etiqueta de frame y tipo
    tipo = "POSE CLAVE" if es_frame_clave(frame) else "in-between"
    color_etq = COLOR_CLAVE if es_frame_clave(frame) else TEXTO_INFO
    label = font_chico.render(f"Frame {frame_mod + 1}  [{tipo}]", True, color_etq)
    surface.blit(label, (ANCHO - 200, 20))

    # Mostrar poses clave como siluetas fantasma
    if mostrar_claves:
        ghost = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        for fk in FRAMES_CLAVE:
            if fk != frame_mod:
                dibujar_figura_ghost(ghost, fk)
        surface.blit(ghost, (0, 0))


def dibujar_figura_ghost(surface, frame):
    """Dibuja una silueta transparente de la pose clave (para mostrar todas las claves)."""
    vals = interpolar(frame)
    cy_base = ALTO - 130
    cx   = ANCHO // 2
    cy   = cy_base + vals["cy_offset"]
    lean  = vals["lean"]
    pna   = vals["pierna"]
    brzo  = vals["brazo"]
    r = 18; torso = 45; ext = 35
    color = (24, 95, 165, 55)

    pygame.draw.circle(surface, color, (int(cx), int(cy)), r, 2)
    pygame.draw.line(surface, color, (int(cx), int(cy + r)), (int(cx + lean), int(cy + r + torso)), 2)
    cadera_x = int(cx + lean); cadera_y = int(cy + r + torso)
    pygame.draw.line(surface, color, (cadera_x, cadera_y), (int(cadera_x - pna), int(cadera_y + ext)), 2)
    pygame.draw.line(surface, color, (cadera_x, cadera_y), (int(cadera_x + pna), int(cadera_y + ext)), 2)
    pygame.draw.line(surface, color, (int(cx), int(cy + r + 8)), (int(cx - 20 + brzo), int(cy + r + ext - 5)), 2)
    pygame.draw.line(surface, color, (int(cx), int(cy + r + 8)), (int(cx + 20 - brzo), int(cy + r + ext - 5)), 2)


def main():
    pygame.init()
    screen = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("Animación Pose a Pose — PyCharm Demo")
    clock = pygame.time.Clock()

    font_grande = pygame.font.SysFont("Arial", 16, bold=True)
    font_chico  = pygame.font.SysFont("Arial", 12)

    frame         = 0
    reproduciendo = False
    tiempo_acum   = 0
    mostrar_claves = False

    while True:
        dt = clock.tick(60)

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
                elif event.key == pygame.K_k:
                    mostrar_claves = not mostrar_claves

        if reproduciendo:
            tiempo_acum += dt
            if tiempo_acum >= 1000 / FPS:
                frame = (frame + 1) % TOTAL_FRAMES
                tiempo_acum = 0

        screen.fill(FONDO)
        dibujar_escena(screen, font_chico, frame, mostrar_claves)
        dibujar_figura(screen, frame)
        dibujar_panel_info(screen, font_grande, font_chico, frame, reproduciendo, mostrar_claves)
        pygame.display.flip()


if __name__ == "__main__":
    main()
