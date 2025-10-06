# core/player.py
import pygame
from settings import ALTO, ALTURA_SUELO, COLOR_JUGADOR

class Player:
    """
    Jugador representado por un rectángulo; soporta salto y agachado.
    Ahora soporta sprite: asigna una Surface a self.sprite desde main.py
    y será dibujada escalada a self.rect. Si no hay sprite, se usa self.color.
    """

    def __init__(self):
        self.tamano_original = 95  # tamaño base del cuadrado (alto cuando está de pie)
        self.tamano = self.tamano_original

        # Posición inicial: a la izquierda y encima del suelo
        self.rect = pygame.Rect(100, ALTO - ALTURA_SUELO - self.tamano, self.tamano, self.tamano)
        self.color = COLOR_JUGADOR

        # Física
        self.velocidad_y = 0.0
        self.gravedad = 1.2
        self.en_suelo = True

        # Estados
        self.agachado = False

        # Soporte de sprite (se asigna desde main.py)
        self.sprite = None
        self.sprite_offset = (0, 0)  # por si quieres ajustar el blit del sprite

    def manejar_eventos(self, keys):
        """
        keys es pygame.key.get_pressed()
        Control:
         - Espacio/W/Up: saltar (si está en suelo y no agachado).
         - Flecha abajo / S: agacharse (mientras se mantenga y esté en suelo).
        """
        # Saltar: espacio / W / Up
        if (keys[pygame.K_SPACE] or keys[pygame.K_w] or keys[pygame.K_UP]) and self.en_suelo and not self.agachado:
            # impulso (igual que antes, negativo para subir)
            self.velocidad_y = -22
            self.en_suelo = False

        # Agacharse: flecha abajo o S (solo en suelo)
        if (keys[pygame.K_DOWN] or keys[pygame.K_s]) and self.en_suelo:
            if not self.agachado:
                # reducir altura a la mitad y ajustar rect para mantener el bottom
                altura_reducida = self.tamano_original // 2
                bottom = self.rect.bottom
                self.rect.height = altura_reducida
                self.rect.bottom = bottom
                self.agachado = True
        else:
            # levantarse si estaba agachado
            if self.agachado:
                bottom = self.rect.bottom
                self.rect.height = self.tamano_original
                self.rect.bottom = bottom
                self.agachado = False

    def mover(self):
        """Aplica la gravedad y limita al suelo."""
        # mover verticalmente por la velocidad actual
        self.rect.y += int(self.velocidad_y)

        # si está en el aire, aplicar gravedad
        if not self.en_suelo:
            self.velocidad_y += self.gravedad
            # limitar velocidad de caída
            if self.velocidad_y > 40:
                self.velocidad_y = 40

        # colisión simple con el suelo
        ground_y = ALTO - ALTURA_SUELO
        if self.rect.bottom >= ground_y:
            self.rect.bottom = ground_y
            self.en_suelo = True
            self.velocidad_y = 0

        # evitar salirse a la izquierda
        if self.rect.left < 0:
            self.rect.left = 0

    def dibujar(self, ventana):
        """
        Dibuja el jugador. Si self.sprite (Surface) está disponible, se escala y dibuja.
        Si no, se dibuja un rect con self.color como fallback.
        También dibuja una sombra simple debajo.
        """
        # sombra simple (debajo del jugador)
        try:
            sombra_w = max(1, self.rect.width)
            sombra_h = max(6, self.rect.height // 8)
            sombra_surf = pygame.Surface((sombra_w, sombra_h), pygame.SRCALPHA)
            sombra_surf.fill((0, 0, 0, 100))
            sombra_pos = (self.rect.left, self.rect.bottom - sombra_h // 2)
            ventana.blit(sombra_surf, sombra_pos)
        except Exception:
            pass

        sprite = getattr(self, "sprite", None)
        color = getattr(self, "color", (95, 95, 220))

        if sprite:
            try:
                # escalado suave del sprite al tamaño del rect
                img = pygame.transform.smoothscale(sprite, (self.rect.width, self.rect.height))
                sx, sy = self.sprite_offset
                ventana.blit(img, (self.rect.left + sx, self.rect.top + sy))
            except Exception:
                # fallback si ocurre un problema con el sprite
                pygame.draw.rect(ventana, color, self.rect)
        else:
            # fallback: rect con color
            pygame.draw.rect(ventana, color, self.rect)

        # contorno cuando está agachado para mayor claridad
        if self.agachado:
            try:
                pygame.draw.rect(ventana, (255, 255, 255), self.rect, 1)
            except Exception:
                pass

    # helpers
    def set_sprite(self, surf):
        """Asignar sprite dinámicamente (surface o None)."""
        self.sprite = surf

    def set_color(self, rgb):
        self.color = rgb
