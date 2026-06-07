import pygame
pygame.init()
#Ancho de la animación mediano
#ancho, alto = 500, 300
#Ancho de la animación alargado
ancho, alto = 900, 300
pantalla = pygame.display.set_mode((ancho, alto))
pygame.display.set_caption("Perrito caminando")

# Colores y fuentes
blanco = (255, 255, 255)
negro = (0, 0, 0)
fuente = pygame.font.SysFont('arial', 48)

# Cargar sprite
sprite = pygame.image.load("robot241_sprite.png").convert_alpha()

# Cargar sonido
ladrido = pygame.mixer.Sound("robot241.wav")

# Animación
def get_frame(sprite_sheet, frame, frame_width, frame_height):
    image = pygame.Surface((frame_width, frame_height), pygame.SRCALPHA)
    image.blit(sprite_sheet, (0, 0), (frame * frame_width, 0, frame_width, frame_height))
    return image

# Crear lista de frames
#Para usar solamente las primeras 4 imágenes
#frames = [get_frame(sprite, i, 160, 220) for i in range(4)]
#Para usar el total de imágenes
frames = [get_frame(sprite, i, 160, 220) for i in range(11)]

# Variables de animación
x = 0                # Siempre parte desde el borde izquierdo
y = 30
velocidad = 2
direccion = 1        # 1 = derecha, -1 = izquierda
frame_actual = 0
reloj = pygame.time.Clock()
contador = 0

# Texto
texto1 = fuente.render("Guzman Luna Alessandro Kael", True, negro)
texto2 = fuente.render("COD:241", True, (50, 50, 50))
texto3 = fuente.render("INF-246", True, (100, 100, 100))

run = True
ladrido.play()
while run:
    pantalla.fill(blanco)

    # Dibujar textos
    pantalla.blit(texto1, (ancho // 2 - texto1.get_width() // 2, 250))
    pantalla.blit(texto2, (ancho // 2 - texto2.get_width() // 2, 10))
    pantalla.blit(texto3, (ancho // 2 - texto3.get_width() // 2, 60))

    # Animar sprite
    imagen = frames[frame_actual]
    if direccion == -1:
        imagen = pygame.transform.flip(imagen, True, False)

    pantalla.blit(imagen, (x, y))

    # Actualizar posición
    x += velocidad * direccion

    # Cambiar dirección y reproducir el ladrido
    if x + 40 >= ancho or x <= 0:
        direccion *= -1
        ladrido.play()

    # Controlar el cambio de frame
    contador += 1
    if contador >= 10:
        frame_actual = (frame_actual + 1) % len(frames)
        contador = 0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False

    pygame.display.flip()
    reloj.tick(60)

pygame.quit()