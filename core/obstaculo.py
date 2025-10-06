# core/obstaculo.py
import pygame
import random
from settings import ANCHO, ALTO, ALTURA_SUELO, COLOR_OBSTACULO

class Obstaculo:
    """
    Obstáculo rectangular; puede ser 'suelo' (desde el suelo hacia arriba)
    o 'techo' (desde la parte superior hacia abajo, dejando un hueco).
    """
    def __init__(self, tipo, offset_x=0):
        self.tipo = tipo
        self.color = COLOR_OBSTACULO
        self.velocidad = 8

        if self.tipo == "suelo":
            # Ancho/alto razonables para obstáculo de suelo
            self.ancho = random.randint(70, 100)
            # altura del obstáculo (debe ser pasable saltando)
            self.alto = random.randint(90, 130)
            self.x = ANCHO + offset_x
            self.y = ALTO - ALTURA_SUELO - self.alto

        elif self.tipo == "techo":
            # Hueco exacto: el obstáculo parte desde el techo y baja hasta casi el suelo,
            # dejando un hueco para el jugador agachado.
            hueco = 60  # espacio libre desde el suelo hacia arriba (ajustable)
            self.ancho = random.randint(70, 100)
            self.alto = ALTO - ALTURA_SUELO - hueco
            self.x = ANCHO + offset_x
            self.y = 0

        else:
            # fallback
            self.ancho = 80
            self.alto = 100
            self.x = ANCHO + offset_x
            self.y = ALTO - ALTURA_SUELO - self.alto

        self.rect = pygame.Rect(self.x, self.y, self.ancho, self.alto)

    def mover(self, velocidad_juego=8):
        self.rect.x -= int(velocidad_juego)

    def dibujar(self, ventana):
        pygame.draw.rect(ventana, self.color, self.rect)
