# main.py
import pygame
import sys
import random
import os
from settings import ANCHO, ALTO, COLOR_FONDO, COLOR_SUELO, ALTURA_SUELO
from core.player import Player
from core.obstaculo import Obstaculo
from core.item import Item
from core.utils import dibujar_texto

pygame.init()

# directorio y carga de sprites para los aspectos del jugador
SPRITE_DIR = os.path.join("assets", "players")
SPRITE_FILES = {
    "Azul": "player_azul.png",
    "Cian": "player_cian.png",
    "Verde": "player_verde.png",
    "Dorado": "player_dorado.png",
    "Rosado": "player_rosado.png",
    "Morado": "player_morado.png",
}

# Colores de fallback (en caso de que falte un sprite)
FALLBACK_COLORS = {
    "Azul": (95, 95, 220),
    "Cian": (0, 180, 255),
    "Verde": (0, 200, 100),
    "Dorado": (255, 215, 0),
    "Rosado": (255, 120, 120),
    "Morado": (180, 0, 255),
}

# Cargar sprites y guardar rutas para reintentos
SPRITES = {}
SPRITE_PATHS = {}
for name, fname in SPRITE_FILES.items():
    path = os.path.join(SPRITE_DIR, fname)
    SPRITE_PATHS[name] = path
    try:
        SPRITES[name] = pygame.image.load(path).convert_alpha()
    except Exception as e:
        SPRITES[name] = None
        # no crash, pero avisamos
        print(f"[WARN] no se pudo cargar sprite '{name}' desde '{path}': {e}")

# Diagnóstico rápido (se imprimirá al iniciar)
print("DEBUG: working dir:", os.path.abspath(os.getcwd()))
print("DEBUG: sprite dir exists?", os.path.isdir(SPRITE_DIR))
print("DEBUG: SPRITES loaded:", {k: bool(v) for k, v in SPRITES.items()})
print("DEBUG: SPRITE_PATHS:", SPRITE_PATHS)

# helper para iconos/sprites simples sobre el jugador
_ICON_FONT = pygame.font.SysFont(None, 18)


def dibujar_icono_poder(ventana, jugador_rect, texto, color, offset_x=0, inside=False):
    w, h = 28, 18
    if inside:
        x = jugador_rect.right - w - 6 + offset_x
        y = jugador_rect.top + 6
    else:
        x = jugador_rect.centerx - w // 2 + offset_x
        y = jugador_rect.top - 26
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    surf.fill((*color, 220))
    ventana.blit(surf, (x, y))
    label = _ICON_FONT.render(texto, True, (0, 0, 0))
    ventana.blit(label, (x + (w - label.get_width()) // 2, y + (h - label.get_height()) // 2))


def dibujar_game_over(ventana, fuente, tiempo_segundos, nivel, record_tiempo, record_nivel):
    # Overlay único
    overlay = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    ventana.blit(overlay, (0, 0))

    box_width, box_height = 800, 460
    box_x = (ANCHO - box_width) // 2
    box_y = (ALTO - box_height) // 2
    caja = pygame.Rect(box_x, box_y, box_width, box_height)

    pygame.draw.rect(ventana, (18, 18, 18), caja, border_radius=16)
    pygame.draw.rect(ventana, (220, 220, 220), caja, 3, border_radius=16)

    fuente_titulo = pygame.font.SysFont(None, 64)
    titulo_surf = fuente_titulo.render("GAME OVER", True, (255, 80, 80))
    ventana.blit(titulo_surf, (ANCHO // 2 - titulo_surf.get_width() // 2, box_y + 20))

    pygame.draw.line(ventana, (200, 200, 200),
                     (box_x + 48, box_y + 100), (box_x + box_width - 48, box_y + 100), 2)

    fuente_info = pygame.font.SysFont(None, 30)
    gap_y = 40
    start_x = box_x + 60
    start_y = box_y + 130

    ventana.blit(fuente_info.render(f"Tiempo sobrevivido: {tiempo_segundos}s", True, (230, 230, 230)),
                 (start_x, start_y))
    ventana.blit(fuente_info.render(f"Nivel alcanzado: {nivel}", True, (230, 230, 230)),
                 (start_x, start_y + gap_y))
    ventana.blit(fuente_info.render(f"Récord tiempo (s): {record_tiempo}", True, (170, 255, 170)),
                 (start_x, start_y + gap_y * 2))
    ventana.blit(fuente_info.render(f"Récord nivel: {record_nivel}", True, (170, 255, 170)),
                 (start_x, start_y + gap_y * 3))

    fuente_instr = pygame.font.SysFont(None, 26)
    instr_base_y = box_y + 140
    instrucciones = [
        ("Pulsa R para reintentar", (200, 200, 255)),
        ("Pulsa T para ver el tutorial", (255, 200, 200)),
        ("Pulsa ESC para salir", (200, 200, 200))
    ]
    instr_x_right = box_x + box_width - 60
    for i, (txt, col) in enumerate(instrucciones):
        surf = fuente_instr.render(txt, True, col)
        ventana.blit(surf, (instr_x_right - surf.get_width(), instr_base_y + i * 36))

    nota = "Presiona la tecla correspondiente para continuar"
    nota_surf = pygame.font.SysFont(None, 20).render(nota, True, (160, 160, 160))
    ventana.blit(nota_surf, (ANCHO // 2 - nota_surf.get_width() // 2, box_y + box_height - 40))


def elegir_color_jugador(ventana, fuente):
    """
    Muestra selección de aspecto; reintenta cargar el sprite si no se cargó antes.
    Devuelve (nombre, surface o None).
    """
    opciones = [
        ("Azul", FALLBACK_COLORS["Azul"]),
        ("Cian", FALLBACK_COLORS["Cian"]),
        ("Verde", FALLBACK_COLORS["Verde"]),
        ("Dorado", FALLBACK_COLORS["Dorado"]),
        ("Rosado", FALLBACK_COLORS["Rosado"]),
        ("Morado", FALLBACK_COLORS["Morado"]),
    ]
    seleccion = 0
    reloj = pygame.time.Clock()
    box_size = 100
    gap = 40

    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_RIGHT:
                    seleccion = (seleccion + 1) % len(opciones)
                elif e.key == pygame.K_LEFT:
                    seleccion = (seleccion - 1) % len(opciones)
                elif e.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    nombre = opciones[seleccion][0]
                    sprite = SPRITES.get(nombre)
                    # si sprite es None, intentamos recargar desde la ruta absoluta (reintento)
                    if not sprite:
                        ruta = SPRITE_PATHS.get(nombre)
                        try:
                            sprite = pygame.image.load(ruta).convert_alpha()
                            SPRITES[nombre] = sprite
                            print(f"[INFO] recarga exitosa sprite '{nombre}' desde '{ruta}'")
                        except Exception as ex:
                            print(f"[WARN] recarga fallida para '{nombre}': {ex}")
                            sprite = None
                    print("Selected:", nombre, "sprite loaded?", bool(sprite))
                    return nombre, sprite
                elif pygame.K_1 <= e.key <= pygame.K_6:
                    idx = e.key - pygame.K_1
                    if 0 <= idx < len(opciones):
                        nombre = opciones[idx][0]
                        sprite = SPRITES.get(nombre)
                        if not sprite:
                            ruta = SPRITE_PATHS.get(nombre)
                            try:
                                sprite = pygame.image.load(ruta).convert_alpha()
                                SPRITES[nombre] = sprite
                                print(f"[INFO] recarga exitosa sprite '{nombre}' desde '{ruta}'")
                            except Exception as ex:
                                print(f"[WARN] recarga fallida para '{nombre}': {ex}")
                                sprite = None
                        print("Selected:", nombre, "sprite loaded?", bool(sprite))
                        return nombre, sprite

        ventana.fill(COLOR_FONDO)
        dibujar_texto(ventana, "🎨 Elige el aspecto de tu jugador", fuente, (255, 255, 255), (ANCHO // 2 - 220, 60))
        dibujar_texto(ventana, "(Usa ← → o presiona 1–6 y Enter)", fuente, (200, 200, 200), (ANCHO // 2 - 220, 96))

        total_width = len(opciones) * box_size + (len(opciones) - 1) * gap
        start_x = (ANCHO - total_width) // 2
        y = ALTO // 2 - box_size // 2

        for i, (nombre, fallback_color) in enumerate(opciones):
            rect_x = start_x + i * (box_size + gap)
            rect = pygame.Rect(rect_x, y, box_size, box_size)

            sprite = SPRITES.get(nombre)
            if sprite:
                img = pygame.transform.smoothscale(sprite, (box_size, box_size))
                ventana.blit(img, rect.topleft)
            else:
                pygame.draw.rect(ventana, fallback_color, rect, border_radius=12)

            if i == seleccion:
                pygame.draw.rect(ventana, (255, 255, 255), rect, 4, border_radius=12)
                outer = rect.inflate(12, 12)
                pygame.draw.rect(ventana, (255, 255, 100), outer, 3, border_radius=16)

            dibujar_texto(ventana, f"{i + 1}. {nombre}", fuente, (220, 220, 220),
                          (rect.centerx - 60, rect.bottom + 12))

        pygame.display.flip()
        reloj.tick(30)


def mostrar_tutorial(ventana, fuente_tuto, fuente, record_tiempo, record_nivel):
    reloj = pygame.time.Clock()
    mostrar = True
    while mostrar:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
        keys = pygame.key.get_pressed()
        ventana.fill(COLOR_FONDO)

        dibujar_texto(ventana, "TUTORIAL - Skater Survival", fuente, (255, 255, 255), (40, 30))
        dibujar_texto(ventana, "Controles:", fuente_tuto, (230, 230, 230), (40, 80))
        dibujar_texto(ventana, "- Espacio: Saltar", fuente_tuto, (200, 200, 200), (60, 110))
        dibujar_texto(ventana, "- Flecha abajo: Agacharse", fuente_tuto, (200, 200, 200), (60, 140))
        dibujar_texto(ventana, "- R: Reiniciar cuando pierdas", fuente_tuto, (200, 200, 200), (60, 170))

        dibujar_texto(ventana, "Caja misteriosa puede dar:", fuente_tuto, (255, 255, 255), (40, 220))
        poderes_misterio = [
            ("Escudo", "Te protege de 1 golpe; al romperse te da 2s de invulnerabilidad (texto azul)"),
            ("Reducción", "Baja 1 nivel y reduce velocidad ligeramente (resplandor verde)"),
            ("Invulnerable", "Te hace invencible 10 segundos (texto dorado)"),
            ("Subir nivel", "Sube 1 nivel (resplandor rojo) — aumenta dificultad"),
            ("Desvalijado", "Elimina todos los poderes apilados (resplandor rojo y texto '¡Desvalijado!')"),
        ]
        y = 255
        for nombre, desc in poderes_misterio:
            dibujar_texto(ventana, f"- {nombre}: {desc}", fuente_tuto, (200, 200, 200), (60, y))
            y += 30

        x_right = ANCHO - 420 if ANCHO > 500 else ANCHO - 320
        dibujar_texto(ventana, "Poderes (visual):", fuente_tuto, (255, 255, 255), (x_right, 80))
        rects = [
            ("Escudo", (0, 180, 255)),
            ("Reducción", (0, 255, 0)),
            ("Invulnerable", (255, 215, 0)),
            ("Misteriosa", (180, 0, 255)),
            ("Desvalijado", (255, 0, 0))
        ]
        yy = 110
        for n, c in rects:
            pygame.draw.rect(ventana, c, (x_right, yy, 30, 30))
            dibujar_texto(ventana, n, fuente_tuto, (230, 230, 230), (x_right + 40, yy + 5))
            yy += 40

        dibujar_texto(ventana, f"Récord tiempo (s): {record_tiempo}", fuente_tuto, (255, 255, 255), (x_right, 320))
        dibujar_texto(ventana, f"Récord nivel: {record_nivel}", fuente_tuto, (255, 255, 255), (x_right, 350))

        dibujar_texto(ventana, "Pulsa ESPACIO para comenzar", fuente, (255, 200, 0), (40, ALTO - 80))

        pygame.display.flip()
        if keys[pygame.K_SPACE]:
            mostrar = False
        reloj.tick(30)


def generar_obstaculos(obstaculos, tiempo, tiempo_ultimo_spawn):
    if tiempo - tiempo_ultimo_spawn < 35:
        return tiempo_ultimo_spawn

    tipo = random.choice(["techo", "suelo"])
    if tipo == "techo":
        num_bloque = random.randint(1, 5)
        x_offset = 0
        for _ in range(num_bloque):
            nuevo = Obstaculo("techo", offset_x=x_offset)
            obstaculos.append(nuevo)
            x_offset += nuevo.ancho
        tiempo_ultimo_spawn = tiempo + 25
    else:
        obstaculos.append(Obstaculo("suelo"))
        tiempo_ultimo_spawn = tiempo

    return tiempo_ultimo_spawn


def generar_items(items, obstaculos, tiempo, tiempo_ultimo_item_spawn, nivel, jugador_rect):
    COOLDOWN_FRAMES = 140
    if tiempo - tiempo_ultimo_item_spawn < COOLDOWN_FRAMES:
        return tiempo_ultimo_item_spawn
    base_prob = 0.02
    prob = base_prob * (1.0 + 0.02 * max(0, nivel - 1))
    if random.random() >= prob:
        return tiempo_ultimo_item_spawn
    for _ in range(6):
        nuevo = Item()
        nuevo.rect.y = jugador_rect.centery - nuevo.rect.height // 2
        nuevo.rect.x = ANCHO + random.randint(20, 260)
        if not any(nuevo.rect.colliderect(o.rect) for o in obstaculos):
            items.append(nuevo)
            return tiempo
    return tiempo_ultimo_item_spawn


def aplicar_poder_inmediato(tipo, estado):
    ahora = pygame.time.get_ticks()
    if tipo == "escudo":
        estado["escudo"] = True
    elif tipo == "reduccion":
        if estado["nivel"] > 1:
            estado["nivel"] -= 1
            estado["velocidad"] /= 1.25
            estado["mostrar_reduccion"] = True
            estado["tiempo_reduccion"] = ahora + 1000
    elif tipo == "invulnerable":
        estado["invulnerable"] = True
        estado["tiempo_invulnerable"] = ahora + 10000
        estado["color_invul"] = (255, 215, 0)
    elif tipo == "subir":
        estado["nivel"] += 1
        estado["velocidad"] *= 1.25
        estado["mostrar_subida"] = True
        estado["tiempo_subida"] = ahora + 1000
    elif tipo == "desvalijado":
        estado["stack"].clear()
        estado["mostrar_desvalijado"] = True
        estado["tiempo_desvalijado"] = ahora + 1000


def main():
    ventana = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("Skater Survival")
    clock = pygame.time.Clock()

    record_tiempo = 0
    record_nivel = 0

    fuente_tuto = pygame.font.SysFont(None, 26)
    fuente = pygame.font.SysFont(None, 30)

    mostrar_tutorial(ventana, fuente_tuto, fuente, record_tiempo, record_nivel)

    # Elegir aspecto (nombre, sprite) — al elegir se reintenta cargar si hace falta
    nombre_aspecto, sprite_aspecto = elegir_color_jugador(ventana, fuente)

    # debug: mostrar si sprite se cargó
    print("DEBUG: selección final ->", nombre_aspecto, "sprite loaded?", bool(sprite_aspecto))

    jugador = Player()
    # usa helper del player para asignar sprite
    jugador.set_sprite(sprite_aspecto)
    jugador.set_color(FALLBACK_COLORS.get(nombre_aspecto, (95, 95, 220)))
    jugador.aspecto_nombre = nombre_aspecto

    obstaculos = []
    items = []

    tiempo = 0
    tiempo_ultimo_spawn = 0
    tiempo_ultimo_item_spawn = -9999

    estado = {
        "velocidad": 15.0,
        "nivel": 1,
        "escudo": False,
        "invulnerable": False,
        "tiempo_invulnerable": 0,
        "mostrar_reduccion": False,
        "tiempo_reduccion": 0,
        "mostrar_subida": False,
        "tiempo_subida": 0,
        "mostrar_desvalijado": False,
        "tiempo_desvalijado": 0,
        "stack": [],
        "revelando": False,
        "efecto_revelado": None,
        "tiempo_revelacion": 0,
        "slot_anim_frame": 0,
        "slot_anim_last": 0,
        "color_invul": (255, 215, 0),
        "contador_stack": 0,
        "tiempo_contador": 0
    }

    ultimo_incremento = pygame.time.get_ticks()
    frame_count = 0
    game_over = False

    tiempo_inicio_ms = pygame.time.get_ticks()

    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        keys = pygame.key.get_pressed()

        if game_over:
            segundos_surv = frame_count // 30
            dibujar_game_over(ventana, fuente, segundos_surv, estado["nivel"], record_tiempo, record_nivel)
            pygame.display.flip()

            if keys[pygame.K_r]:
                jugador = Player()
                jugador.set_sprite(sprite_aspecto)
                jugador.set_color(FALLBACK_COLORS.get(nombre_aspecto, (95, 95, 220)))
                jugador.aspecto_nombre = nombre_aspecto
                obstaculos = []
                items = []
                tiempo = 0
                tiempo_ultimo_spawn = 0
                tiempo_ultimo_item_spawn = -9999
                estado = {
                    "velocidad": 15.0,
                    "nivel": 1,
                    "escudo": False,
                    "invulnerable": False,
                    "tiempo_invulnerable": 0,
                    "mostrar_reduccion": False,
                    "tiempo_reduccion": 0,
                    "mostrar_subida": False,
                    "tiempo_subida": 0,
                    "mostrar_desvalijado": False,
                    "tiempo_desvalijado": 0,
                    "stack": [],
                    "revelando": False,
                    "efecto_revelado": None,
                    "tiempo_revelacion": 0,
                    "slot_anim_frame": 0,
                    "slot_anim_last": 0,
                    "color_invul": (255,215,0),
                    "contador_stack": 0,
                    "tiempo_contador": 0
                }
                ultimo_incremento = pygame.time.get_ticks()
                frame_count = 0
                game_over = False
                tiempo_inicio_ms = pygame.time.get_ticks()
                clock.tick(10)
                continue

            if keys[pygame.K_t]:
                mostrar_tutorial(ventana, fuente_tuto, fuente, record_tiempo, record_nivel)
                nombre_aspecto, sprite_aspecto = elegir_color_jugador(ventana, fuente)
                print("DEBUG: nueva selección ->", nombre_aspecto, "sprite loaded?", bool(sprite_aspecto))
                jugador = Player()
                jugador.set_sprite(sprite_aspecto)
                jugador.set_color(FALLBACK_COLORS.get(nombre_aspecto, (95, 95, 220)))
                jugador.aspecto_nombre = nombre_aspecto
                obstaculos = []
                items = []
                tiempo = 0
                tiempo_ultimo_spawn = 0
                tiempo_ultimo_item_spawn = -9999
                estado["stack"].clear()
                ultimo_incremento = pygame.time.get_ticks()
                frame_count = 0
                game_over = False
                tiempo_inicio_ms = pygame.time.get_ticks()
                clock.tick(10)
                continue

            if keys[pygame.K_ESCAPE]:
                pygame.quit()
                sys.exit()

            clock.tick(10)
            continue

        # juego normal (omitido aquí por brevedad - mantenemos tu lógica del original)
        frame_count += 1
        tiempo += 1
        jugador.manejar_eventos(keys)
        jugador.mover()

        # spawns y demás (igual que antes)
        tiempo_ultimo_spawn = generar_obstaculos(obstaculos, tiempo, tiempo_ultimo_spawn)
        tiempo_ultimo_item_spawn = generar_items(items, obstaculos, tiempo, tiempo_ultimo_item_spawn, estado["nivel"], jugador.rect)

        tiempo_actual = pygame.time.get_ticks()
        if tiempo_actual - ultimo_incremento >= 12000:
            estado["velocidad"] *= 1.25
            estado["nivel"] += 1
            ultimo_incremento = tiempo_actual

        if estado["revelando"]:
            if tiempo_actual - estado["slot_anim_last"] > 100:
                estado["slot_anim_frame"] = (estado["slot_anim_frame"] + 1) % 5
                estado["slot_anim_last"] = tiempo_actual
            if tiempo_actual >= estado["tiempo_revelacion"]:
                aplicar_poder_inmediato(estado["efecto_revelado"], estado)
                estado["revelando"] = False
                estado["efecto_revelado"] = None

        if estado["invulnerable"] and tiempo_actual > estado["tiempo_invulnerable"]:
            estado["invulnerable"] = False
            estado["color_invul"] = (255,215,0)

        for obstaculo in list(obstaculos):
            obstaculo.mover(estado["velocidad"])
            if obstaculo.rect.right < 0:
                obstaculos.remove(obstaculo)
                continue

            hitbox = obstaculo.rect.inflate(-8, -8)
            if jugador.rect.colliderect(hitbox):
                if estado["invulnerable"]:
                    continue
                if estado["escudo"]:
                    estado["escudo"] = False
                    estado["invulnerable"] = True
                    estado["tiempo_invulnerable"] = pygame.time.get_ticks() + 2000
                    estado["color_invul"] = (0,200,255)
                    continue
                if obstaculo.tipo == "techo" and not jugador.agachado:
                    game_over = True
                elif obstaculo.tipo == "suelo" and jugador.rect.bottom > obstaculo.rect.top:
                    game_over = True

        for item in list(items):
            item.mover(estado["velocidad"])
            if item.rect.right < 0:
                items.remove(item)
                continue

            if jugador.rect.colliderect(item.rect):
                tipo = item.tipo
                if tipo == "misterioso":
                    if estado["invulnerable"] or estado["escudo"] or estado["revelando"]:
                        estado["stack"].append(tipo)
                    else:
                        efecto = random.choices(["escudo","reduccion","invulnerable","subir","desvalijado"], weights=[25,20,15,10,5], k=1)[0]
                        estado["revelando"] = True
                        estado["efecto_revelado"] = efecto
                        estado["tiempo_revelacion"] = pygame.time.get_ticks() + 1000
                        estado["slot_anim_frame"] = 0
                        estado["slot_anim_last"] = pygame.time.get_ticks()
                else:
                    if estado["invulnerable"] or estado["escudo"] or estado["revelando"]:
                        estado["stack"].append(tipo)
                    else:
                        aplicar_poder_inmediato(tipo, estado)
                items.remove(item)

        if not estado["invulnerable"] and not estado["escudo"] and not estado["revelando"] and estado["stack"]:
            if estado["contador_stack"] == 0:
                estado["contador_stack"] = 3
                estado["tiempo_contador"] = tiempo_actual + 1000
            else:
                if tiempo_actual >= estado["tiempo_contador"]:
                    estado["contador_stack"] -= 1
                    estado["tiempo_contador"] = tiempo_actual + 1000
                    if estado["contador_stack"] <= 0:
                        siguiente = estado["stack"].pop(0)
                        if siguiente == "misterioso":
                            efecto = random.choices(["escudo","reduccion","invulnerable","subir","desvalijado"], weights=[25,20,15,10,5], k=1)[0]
                            estado["revelando"] = True
                            estado["efecto_revelado"] = efecto
                            estado["tiempo_revelacion"] = pygame.time.get_ticks() + 1000
                            estado["slot_anim_frame"] = 0
                            estado["slot_anim_last"] = pygame.time.get_ticks()
                        else:
                            aplicar_poder_inmediato(siguiente, estado)
                        estado["contador_stack"] = 0
                        estado["tiempo_contador"] = 0

        # DIBUJADO
        ventana.fill(COLOR_FONDO)
        pygame.draw.line(ventana, COLOR_SUELO, (0, ALTO - ALTURA_SUELO), (ANCHO, ALTO - ALTURA_SUELO), 4)
        pygame.draw.line(ventana, COLOR_SUELO, (0, 0), (ANCHO, 0), 4)

        for obstaculo in obstaculos:
            obstaculo.dibujar(ventana)
        for item in items:
            item.dibujar(ventana)

        jugador.dibujar(ventana)

        if estado["invulnerable"]:
            dibujar_icono_poder(ventana, jugador.rect, "INV", estado["color_invul"], inside=True)
        elif estado["escudo"]:
            dibujar_icono_poder(ventana, jugador.rect, "SH", (0,180,255), inside=True)

        if estado["stack"]:
            siguiente = estado["stack"][0]
            label_map = {"escudo":"SH","reduccion":"RD","invulnerable":"IN","misterioso":"?","subir":"UP","desvalijado":"DV"}
            col_map = {"escudo":(0,180,255),"reduccion":(0,255,0),"invulnerable":(255,215,0),"misterioso":(180,0,255),"subir":(255,255,255),"desvalijado":(255,0,0)}
            dibujar_icono_poder(ventana, jugador.rect, label_map.get(siguiente,"?"), col_map.get(siguiente,(200,200,200)),
                                offset_x=- (jugador.rect.width//2 - 30), inside=True)

        if estado["revelando"]:
            center_x = ANCHO // 2
            center_y = ALTO // 2 - 60
            opciones = ["Escudo", "Reducción", "Invulnerable", "Subir nivel", "Desvalijado"]
            col_opts = [(0,180,255),(0,255,0),(255,215,0),(255,255,255),(255,80,80)]
            frame = estado["slot_anim_frame"]
            slot_w, slot_h = 300, 90
            slot_rect = pygame.Rect(center_x - slot_w//2, center_y - slot_h//2, slot_w, slot_h)
            pygame.draw.rect(ventana, (40,40,40), slot_rect)
            pygame.draw.rect(ventana, (200,200,200), slot_rect, 2)
            texto = opciones[frame % len(opciones)]
            color_texto = col_opts[frame % len(col_opts)]
            font_big = pygame.font.SysFont(None, 36)
            surf = font_big.render(texto, True, color_texto)
            ventana.blit(surf, (center_x - surf.get_width()//2, center_y - surf.get_height()//2))

        if estado.get("mostrar_reduccion", False):
            if pygame.time.get_ticks() < estado["tiempo_reduccion"]:
                s = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
                s.fill((0,255,0,50))
                ventana.blit(s, (0,0))
                dibujar_texto(ventana, "Nivel abajo", fuente, (0,255,0), (ANCHO//2 - 80, ALTO//2 - 30))
            else:
                estado["mostrar_reduccion"] = False

        if estado.get("mostrar_subida", False):
            if pygame.time.get_ticks() < estado["tiempo_subida"]:
                s = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
                s.fill((255,0,0,60))
                ventana.blit(s, (0,0))
                dibujar_texto(ventana, "¡Nivel arriba!", fuente, (255,80,80), (ANCHO//2 - 90, ALTO//2 - 30))
            else:
                estado["mostrar_subida"] = False

        if estado.get("mostrar_desvalijado", False):
            if pygame.time.get_ticks() < estado["tiempo_desvalijado"]:
                s = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
                s.fill((255,0,0,80))
                ventana.blit(s, (0,0))
                dibujar_texto(ventana, "¡Desvalijado!", fuente, (255, 120, 120), (ANCHO//2 - 100, ALTO//2 - 10))
            else:
                estado["mostrar_desvalijado"] = False

        segundos_supervivencia = frame_count // 30
        dibujar_texto(ventana, f"Tiempo: {segundos_supervivencia}s", fuente, (255,255,255), (20,20))
        dibujar_texto(ventana, f"Nivel: {estado['nivel']}", fuente, (255,255,0), (20,50))

        record_tiempo = max(record_tiempo, segundos_supervivencia)
        record_nivel = max(record_nivel, estado["nivel"])
        dibujar_texto(ventana, f"Récord tiempo: {record_tiempo}s", fuente, (200,200,200), (20,80))
        dibujar_texto(ventana, f"Récord nivel: {record_nivel}", fuente, (200,200,200), (20,110))

        if estado["escudo"]:
            dibujar_texto(ventana, "ESCUDO", fuente, (0,200,255), (ANCHO - 220, 20))
        if estado["invulnerable"]:
            restante = max(0, (estado["tiempo_invulnerable"] - pygame.time.get_ticks()) // 1000)
            dibujar_texto(ventana, f"INVULNERABLE ({restante}s)", fuente, estado["color_invul"], (ANCHO - 300, 50))
        if estado["stack"]:
            dibujar_texto(ventana, f"Siguiente: {estado['stack'][0].capitalize()}", fuente, (180,0,255), (ANCHO - 280, 80))

        if estado["contador_stack"] > 0:
            dibujar_texto(ventana, f"Activando en {estado['contador_stack']}...", fuente, (255,255,255), (ANCHO//2 - 80, ALTO//2 + 60))

        pygame.display.flip()
        clock.tick(30)


if __name__ == "__main__":
    main()
