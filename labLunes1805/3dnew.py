import pygame as pg
import numpy as np

def main():
    pg.init()
    screen = pg.display.set_mode((800, 600))
    pg.display.set_caption("UMSA - Campus")
    running = True
    clock = pg.time.Clock()

    hres     = 320
    halfvres = 200
    mod      = hres / 90

    posx, posy, rot = 0.0, 0.0, 0.0
    frame = np.zeros((hres, halfvres * 2, 3))

    # Cielo / fondo panorámico
    sky = pg.image.load('patioU_img.jpg')
    sky = pg.surfarray.array3d(pg.transform.scale(sky, (360, halfvres)))

    # Piso = mapa del campus (NO se repite)
    floor_surf = pg.image.load('mapaU_img.jpg')
    floor = pg.surfarray.array3d(floor_surf)   # shape (512, 512, 3)
    FW = floor.shape[0]   # 512
    FH = floor.shape[1]   # 512

    # Tamaño del mapa en unidades de mundo
    # MAP_SIZE=10 → el mapa completo ocupa 10x10 unidades
    MAP_SIZE = 10.0

    # Color fuera del mapa (gris oscuro / asfalto)
    OUTSIDE = np.array([0.18, 0.18, 0.18])

    while running:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                running = False

        for i in range(hres):
            rot_i = rot + np.deg2rad(i / mod - 30)
            sin_i  = np.sin(rot_i)
            cos_i  = np.cos(rot_i)
            cos2_i = np.cos(np.deg2rad(i / mod - 30))

            # Cielo
            sky_col = int(np.rad2deg(rot_i) % 359)
            frame[i][:halfvres] = sky[sky_col][:] / 255.0

            # Piso
            for j in range(halfvres):
                n = (halfvres / (halfvres - j)) / cos2_i
                wx = posx + cos_i * n
                wy = posy + sin_i * n

                # Mapear coordenadas mundo → píxeles del mapa
                # Centro del mapa = (0,0), rango = [-MAP_SIZE/2, MAP_SIZE/2]
                px = int((wx / MAP_SIZE + 0.5) * FW)
                py = int((wy / MAP_SIZE + 0.5) * FH)

                shade = 0.25 + 0.75 * (1 - j / halfvres)

                if 0 <= px < FW and 0 <= py < FH:
                    frame[i][halfvres * 2 - j - 1] = shade * floor[px][py] / 255.0
                else:
                    frame[i][halfvres * 2 - j - 1] = OUTSIDE * shade

        surf = pg.surfarray.make_surface(frame * 255)
        surf = pg.transform.scale(surf, (800, 600))
        screen.blit(surf, (0, 0))

        # Mini indicador de posición
        font = pg.font.SysFont('arial', 18)
        txt = font.render(f'Pos: ({posx:.1f}, {posy:.1f})  Rot: {np.rad2deg(rot):.0f}°   WASD/flechas: mover  Q: salir', True, (255,230,80))
        screen.blit(txt, (10, 10))

        pg.display.update()
        clock.tick(60)
        posx, posy, rot = movement(posx, posy, rot, pg.key.get_pressed())

        if pg.key.get_pressed()[ord('q')]:
            running = False

def movement(posx, posy, rot, keys):
    speed = 0.05
    if keys[pg.K_LEFT]  or keys[ord('a')]: rot  -= 0.04
    if keys[pg.K_RIGHT] or keys[ord('d')]: rot  += 0.04
    if keys[pg.K_UP]    or keys[ord('w')]:
        posx += np.cos(rot) * speed
        posy += np.sin(rot) * speed
    if keys[pg.K_DOWN]  or keys[ord('s')]:
        posx -= np.cos(rot) * speed
        posy -= np.sin(rot) * speed
    return posx, posy, rot

if __name__ == '__main__':
    main()
    pg.quit()