import pygame
import math
import sys

ANCHO, ALTO = 780, 500
FPS = 60

FONDO      = (245, 244, 240)
SUELO      = (180, 178, 170)
TEXTO      = (60, 60, 58)
TEXTO_INFO = (120, 118, 110)
PANEL_BG   = (235, 233, 228)

# Colores de cada pelota
C_LINEAL   = (180, 178, 170)   # gris  — movimiento lineal
C_EASEIN   = (239, 159, 39)    # naranja — solo ease in
C_EASEINOUT= (55, 138, 221)    # azul  — ease in + ease out (natural)
C_FONDO_LINEAL    = (220, 218, 213)
C_FONDO_EASEIN    = (254, 243, 224)
C_FONDO_EASEINOUT = (230, 241, 251)

ZONA_X     = 220   # inicio zona de animación
ZONA_W     = ANCHO - ZONA_X - 20
CARRIL_Y   = [140, 260, 380]   # y de cada carril
R_PELOTA   = 22


# ── Funciones de easing ───────────────────────────────────────────────────────

def lineal(t):
    """Sin aceleración ni desaceleración. Velocidad constante."""
    return t

def ease_in(t):
    """SLOW IN: arranca lento, termina rápido. (cuadrática)"""
    return t * t

def ease_in_out(t):
    """SLOW IN + SLOW OUT: arranca lento, frena suave. (cúbica de Hermite)"""
    return t * t * (3 - 2 * t)


# ── Historial de posiciones para la estela ───────────────────────────────────

MAX_TRAIL = 18

class Pelota:
    def __init__(self, y, color, fn_ease, etiqueta, descripcion):
        self.y          = y
        self.color      = color
        self.fn_ease    = fn_ease
        self.etiqueta   = etiqueta
        self.descripcion= descripcion
        self.trail      = []   # historial de posiciones x

    def x(self, t_norm):
        """Posición x según el tiempo normalizado [0,1] y la función de easing."""
        e = self.fn_ease(t_norm)
        return ZONA_X + e * ZONA_W

    def update(self, t_norm):
        self.trail.append(self.x(t_norm))
        if len(self.trail) > MAX_TRAIL:
            self.trail.pop(0)


def velocidad_instantanea(fn, t, dt=0.01):
    """Derivada numérica: qué tan rápido va en este momento."""
    if t + dt > 1.0:
        return (fn(t) - fn(t - dt)) / dt
    return (fn(t + dt) - fn(t)) / dt


def dibujar_carril(surface, pelota, t_norm, font_g, font_c, idx):
    """Dibuja un carril completo: fondo, riel, estela, pelota, etiquetas."""
    cy = pelota.y

    # Fondo del carril
    colores_fondo = [C_FONDO_LINEAL, C_FONDO_EASEIN, C_FONDO_EASEINOUT]
    pygame.draw.rect(surface, colores_fondo[idx],
                     (ZONA_X - 10, cy - 50, ZONA_W + 20, 100), border_radius=8)

    # Riel (línea guía)
    pygame.draw.line(surface, SUELO,
                     (ZONA_X, cy), (ZONA_X + ZONA_W, cy), 1)

    # Marcadores inicio / fin
    for mx in [ZONA_X, ZONA_X + ZONA_W]:
        pygame.draw.line(surface, SUELO, (mx, cy - 12), (mx, cy + 12), 2)

    # Etiquetas inicio/fin
    lbl_inicio = font_c.render("REPOSO", True, TEXTO_INFO)
    lbl_fin    = font_c.render("DESTINO", True, TEXTO_INFO)
    surface.blit(lbl_inicio, (ZONA_X - 5, cy + 16))
    surface.blit(lbl_fin,    (ZONA_X + ZONA_W - 30, cy + 16))

    # Estela (historial de posiciones)
    for i, hx in enumerate(pelota.trail):
        alpha_ratio = i / MAX_TRAIL
        r = int(R_PELOTA * 0.3 + alpha_ratio * R_PELOTA * 0.5)
        alpha = int(30 + alpha_ratio * 80)
        # Espaciado de puntos de estela = velocidad visual
        trail_surf = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        col = (*pelota.color, alpha)
        pygame.draw.circle(trail_surf, col, (r, r), r)
        surface.blit(trail_surf, (int(hx) - r, cy - r))

    # Pelota principal
    px = int(pelota.x(t_norm))
    pygame.draw.circle(surface, pelota.color, (px, cy), R_PELOTA)
    pygame.draw.circle(surface, FONDO, (px, cy), R_PELOTA, 2)
    # Brillo
    pygame.draw.circle(surface, (255, 255, 255), (px - 7, cy - 7), 5)

    # Velocidad instantánea → barra visual
    vel = velocidad_instantanea(pelota.fn_ease, t_norm)
    vel_norm = min(vel / 2.5, 1.0)  # normalizar a [0,1]
    barra_max = 80
    barra_h   = int(vel_norm * barra_max)
    barra_x   = px - 6
    barra_top = cy - R_PELOTA - 10 - barra_h
    if barra_h > 0:
        pygame.draw.rect(surface, pelota.color,
                         (barra_x, barra_top, 12, barra_h), border_radius=3)

    # Etiqueta de velocidad
    vel_txt = font_c.render(f"vel: {vel:.2f}", True, pelota.color)
    surface.blit(vel_txt, (px - 20, cy - R_PELOTA - barra_max - 28))

    # Nombre del carril
    nombre = font_g.render(pelota.etiqueta, True, pelota.color)
    surface.blit(nombre, (ZONA_X - 10, cy - 46))
    desc = font_c.render(pelota.descripcion, True, TEXTO_INFO)
    surface.blit(desc, (ZONA_X + 120, cy - 44))


def dibujar_panel(surface, font_g, font_c, t_norm, reproduciendo, velocidad_idx, vel_nombres):
    pygame.draw.rect(surface, PANEL_BG, (0, 0, 215, ALTO))
    pygame.draw.line(surface, SUELO, (215, 0), (215, ALTO), 1)

    titulo = font_g.render("SLOW IN /", True, C_EASEINOUT)
    surface.blit(titulo, (14, 18))
    titulo2 = font_g.render("SLOW OUT", True, C_EASEINOUT)
    surface.blit(titulo2, (14, 36))

    pygame.draw.line(surface, SUELO, (14, 62), (197, 62), 1)

    explicacion = [
        "Las pelotas recorren",
        "la misma distancia en",
        "el mismo tiempo, pero",
        "con velocidades muy",
        "distintas en cada",
        "momento.",
    ]
    for i, l in enumerate(explicacion):
        surface.blit(font_c.render(l, True, TEXTO_INFO), (14, 72 + i * 16))

    pygame.draw.line(surface, SUELO, (14, 172), (197, 172), 1)

    # Barra de progreso
    surface.blit(font_g.render("Progreso:", True, TEXTO), (14, 182))
    barra_w = 187
    pygame.draw.rect(surface, (210, 208, 200), (14, 200, barra_w, 10), border_radius=5)
    prog = int(t_norm * barra_w)
    pygame.draw.rect(surface, C_EASEINOUT, (14, 200, prog, 10), border_radius=5)
    pct = font_c.render(f"{int(t_norm*100)}%", True, TEXTO_INFO)
    surface.blit(pct, (14, 214))

    # Estado
    estado = "▶ Reproduciendo" if reproduciendo else "▐▐ Pausado"
    surface.blit(font_c.render(estado, True, TEXTO), (14, 234))

    pygame.draw.line(surface, SUELO, (14, 254), (197, 254), 1)

    # Velocidad
    surface.blit(font_g.render(f"Velocidad: {vel_nombres[velocidad_idx]}", True, TEXTO), (14, 264))

    pygame.draw.line(surface, SUELO, (14, 290), (197, 290), 1)

    controles = [
        "ESPACIO  play / pausa",
        "R         reiniciar",
        "↑ ↓       velocidad",
        "ESC       salir",
    ]
    for i, c in enumerate(controles):
        surface.blit(font_c.render(c, True, TEXTO_INFO), (14, 300 + i * 20))

    pygame.draw.line(surface, SUELO, (14, 388), (197, 388), 1)

    notas = [
        ("■", C_LINEAL,    "Lineal (robótico)"),
        ("■", C_EASEIN,    "Solo Slow In"),
        ("■", C_EASEINOUT, "Slow In + Out"),
    ]
    for i, (sym, col, desc) in enumerate(notas):
        pygame.draw.rect(surface, col, (14, 400 + i * 22 + 4, 10, 10), border_radius=2)
        surface.blit(font_c.render(desc, True, TEXTO_INFO), (30, 400 + i * 22))


def main():
    pygame.init()
    screen = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("Slow In / Slow Out — Acelerar y Desacelerar")
    clock = pygame.time.Clock()

    font_g = pygame.font.SysFont("Arial", 13, bold=True)
    font_c = pygame.font.SysFont("Arial", 11)

    pelotas = [
        Pelota(CARRIL_Y[0], C_LINEAL,    lineal,      "LINEAL",         "velocidad constante, sin aceleración"),
        Pelota(CARRIL_Y[1], C_EASEIN,    ease_in,     "SLOW IN",        "arranca lento, llega rápido"),
        Pelota(CARRIL_Y[2], C_EASEINOUT, ease_in_out, "SLOW IN + OUT",  "arranca lento, frena suave (natural)"),
    ]

    vel_valores = [0.15, 0.30, 0.55]
    vel_nombres = ["Lenta", "Normal", "Rápida"]
    vel_idx     = 1

    t_norm      = 0.0
    reproduciendo = True
    direccion   = 1   # 1 = ida, -1 = vuelta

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
                    t_norm = 0.0; direccion = 1
                    for p in pelotas: p.trail.clear()
                elif event.key == pygame.K_UP:
                    vel_idx = min(vel_idx + 1, len(vel_valores) - 1)
                elif event.key == pygame.K_DOWN:
                    vel_idx = max(vel_idx - 1, 0)

        if reproduciendo:
            t_norm += dt * vel_valores[vel_idx] * direccion
            if t_norm >= 1.0:
                t_norm = 1.0; direccion = -1   # llega al destino → regresa
            elif t_norm <= 0.0:
                t_norm = 0.0; direccion = 1    # regresa al origen → va de nuevo

        t_clip = max(0.0, min(1.0, t_norm))
        for p in pelotas:
            p.update(t_clip)

        # ── Dibujo ───────────────────────────────────────────────────────
        screen.fill(FONDO)

        # Título de la escena
        tit = font_g.render("Las barras sobre cada pelota muestran su velocidad instantánea", True, TEXTO_INFO)
        screen.blit(tit, (ZONA_X - 5, 18))

        for i, p in enumerate(pelotas):
            dibujar_carril(screen, p, t_clip, font_g, font_c, i)

        dibujar_panel(screen, font_g, font_c, t_clip, reproduciendo, vel_idx, vel_nombres)

        pygame.display.flip()


if __name__ == "__main__":
    main()
