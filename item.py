import pygame
import random
from settings import ALTO, AZUL, VERDE

class Item:
    def __init__(self):
        self.x = 800
        self.y = ALTO - 120
        self.ancho = 20
        self.alto = 20
        self.tipo = random.choice(["escudo", "turbo"])
        self.velocidad = 5

    def mover(self, turbo=False):
        self.x -= self.velocidad * (2 if turbo else 1)

    def dibujar(self, ventana):
        color = AZUL if self.tipo == "escudo" else VERDE
        pygame.draw.rect(ventana, color, (self.x, self.y, self.ancho, self.alto))

    def rect(self):
        return pygame.Rect(self.x, self.y, self.ancho, self.alto)
