import pygame, sys, random, time
from settings import *
from dino import Dino
from obstaculo import Obstaculo
# from item import Item   # si tienes items, mantenlos

pygame.init()
ventana = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Dino - Triángulos visibles")
clock = pygame.time.Clock()
fuente = pygame.font.SysFont("Arial", 24)

def main():
    dino = Dino()
    obstaculos = []
    tiempo_inicio = time.time()
    juego_activo = True

    # primer gap aleatorio
    next_gap = random.randint(240, 340)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN and juego_activo:
                if event.key == pygame.K_SPACE and not dino.saltando:
                    dino.saltando = True
                    dino.vel_y = -14

        if juego_activo:
            ventana.fill(BLANCO)

            # --- dibujar linea de suelo (útil para verificar alineación) ---
            pygame.draw.line(ventana, (150,150,150), (0, GROUND_Y), (ANCHO, GROUND_Y), 2)

            # Spawn controlado por separación horizontal
            if not obstaculos:
                obstaculos.append(Obstaculo())        # primer obstáculo
                next_gap = random.randint(240, 340)
            else:
                # cuando el último obstáculo haya avanzado lo suficiente, generamos otro
                if obstaculos[-1].x < ANCHO - next_gap:
                    obstaculos.append(Obstaculo())
                    next_gap = random.randint(240, 340)

            # Mover y dibujar obstáculos
            for obs in obstaculos[:]:
                obs.mover(dino.turbo)
                obs.dibujar(ventana)
                # eliminar si ya salió de pantalla
                if obs.x < -100:
                    obstaculos.remove(obs)
                elif dino.colisiona(obs.rect()):
                    if dino.escudo:
                        dino.escudo = False
                        obstaculos.remove(obs)
                    else:
                        juego_activo = False

            # Mover y dibujar dino
            dino.mover()
            dino.dibujar(ventana)

            # Tiempo supervivencia
            tiempo = int(time.time() - tiempo_inicio)
            texto = fuente.render(f"Tiempo: {tiempo}s", True, NEGRO)
            ventana.blit(texto, (10, 10))

        else:
            ventana.fill(BLANCO)
            texto = fuente.render("GAME OVER - Presiona R para reiniciar", True, ROJO)
            ventana.blit(texto, (ANCHO//2 - 180, ALTO//2))
            pygame.display.flip()

            keys = pygame.key.get_pressed()
            if keys[pygame.K_r]:
                main()

        pygame.display.flip()
        clock.tick(FPS)

if __name__ == "__main__":
    main()
