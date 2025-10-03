import pygame
import random
from settings import ANCHO, GROUND_Y, ROJO

class Obstaculo:
    def __init__(self, x=None):
        # tamaño variable ayuda a la variedad
        self.tamano = random.choice([30, 35, 40])
        # si no se pasa x, lo colocamos justo fuera de pantalla (visible al entrar)
        self.x = x if x is not None else ANCHO + random.randint(0, 120)
        # la base del triángulo estará en GROUND_Y
        self.y = GROUND_Y
        self.velocidad = random.choice([5, 6])

    def mover(self, turbo=False):
        self.x -= self.velocidad * (2 if turbo else 1)

    def dibujar(self, ventana):
        # triángulo con base en (x, y)
        puntos = [
            (self.x, self.y),
            (self.x + self.tamano, self.y),
            (self.x + self.tamano // 2, self.y - self.tamano)
        ]
        pygame.draw.polygon(ventana, ROJO, puntos)

    def rect(self):
        # rectángulo de colisión que cubre el triángulo
        return pygame.Rect(self.x, self.y - self.tamano, self.tamano, self.tamano)
