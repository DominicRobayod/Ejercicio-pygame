import pygame
from settings import GROUND_Y, NEGRO, AZUL, VERDE

class Dino:
    def __init__(self):
        self.ancho = 40
        self.alto = 60
        self.x = 50
        # alineado para que la base coincida con GROUND_Y
        self.y = GROUND_Y - self.alto
        self.vel_y = 0
        self.saltando = False
        self.escudo = False
        self.turbo = False

    def dibujar(self, ventana):
        pygame.draw.rect(ventana, NEGRO, (self.x, self.y, self.ancho, self.alto))

        if self.escudo:
            pygame.draw.rect(ventana, AZUL, (self.x - 5, self.y - 5, self.ancho + 10, self.alto + 10), 2)

        if self.turbo:
            pygame.draw.rect(ventana, VERDE, (self.x - 8, self.y - 8, self.ancho + 16, self.alto + 16), 2)

    def mover(self):
        if self.saltando:
            # gravedad
            self.vel_y += 1
            self.y += self.vel_y
            # piso
            if self.y >= GROUND_Y - self.alto:
                self.y = GROUND_Y - self.alto
                self.saltando = False
                self.vel_y = 0

    def colisiona(self, rect):
        dino_rect = pygame.Rect(self.x, self.y, self.ancho, self.alto)
        return dino_rect.colliderect(rect)
