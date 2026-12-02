import sys
from pathlib import Path

import pygame
from pygame.locals import QUIT, KEYDOWN, MOUSEBUTTONDOWN

pygame.init()

# Pasta onde este arquivo está (assim as imagens carregam de qualquer lugar)
BASE_DIR = Path(__file__).resolve().parent
ASSETS = BASE_DIR / "assets" / "assets"

screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Animações Bonitenhas")
clock = pygame.time.Clock()

# Os 16 frames do herói:
#   01-04 = andando para a DIREITA
#   05-08 = andando para a ESQUERDA
#   09-12 = andando para CIMA (de costas)
#   13-16 = andando para BAIXO (de frente)
hero_frames = [pygame.image.load(str(ASSETS / f"Hero_Walk_{i:02}.png")) for i in range(1, 17)]


# ---------------------------------------------------------------
# ANIMAÇÃO 1 — CONSTANTE (roda o tempo todo, sem depender de nada)
# Herói "de frente" andando parado no lugar (frames 13 a 16)
# ---------------------------------------------------------------
anim1_frames = hero_frames[12:16]
anim1_curr_frame = 0
anim1_time = 0


# ---------------------------------------------------------------
# ANIMAÇÃO 2 — ENQUANTO SEGURO UMA TECLA (movimento)
# Herói andando para a direita (→) ou esquerda (←) e se movendo
# ---------------------------------------------------------------
walk_right_frames = hero_frames[0:4]
walk_left_frames = hero_frames[4:8]
hero_x = 50
hero_y = 400
hero_speed = 200          # pixels por segundo
hero_curr_frame = 0
hero_anim_time = 0
hero_facing_right = True  # pra saber pra qual lado ele fica olhando quando para


# ---------------------------------------------------------------
# ANIMAÇÃO 3 — UM CLIQUE OU UM APERTO DE TECLA (dispara e roda 1 vez)
# Megaman da SPRITESHEET: 10 frames em 2 linhas de 5
# ---------------------------------------------------------------
megaman_spritesheet = pygame.image.load(str(BASE_DIR / "megaman_spritesheet.png"))
MM_FRAME_W = 60   # 300 px de largura / 5 colunas
MM_FRAME_H = 64   # 128 px de altura / 2 linhas
MM_TOTAL_FRAMES = 10
run_animation = False
mm_curr_frame = 0
mm_anim_time = 0


while True:
    # ===== EVENTOS: acontecem UMA VEZ no momento do clique/aperto =====
    for event in pygame.event.get():
        if event.type == QUIT:
            pygame.quit()
            sys.exit()

        # Animação 3: apertar ESPAÇO (uma vez) ou clicar com o mouse
        if event.type == KEYDOWN and event.key == pygame.K_SPACE:
            run_animation = True
            mm_curr_frame = 0
            mm_anim_time = 0
        if event.type == MOUSEBUTTONDOWN:
            run_animation = True
            mm_curr_frame = 0
            mm_anim_time = 0

    clock.tick(60)
    dt = clock.get_time()  # milissegundos desde o último frame

    # ===== ANIMAÇÃO 1: sempre soma o tempo e troca de frame =====
    anim1_time += dt
    if anim1_time > 150:  # 150 ms por frame
        anim1_curr_frame = (anim1_curr_frame + 1) % len(anim1_frames)
        anim1_time = 0

    # ===== ANIMAÇÃO 2: get_pressed() diz se a tecla ESTÁ pressionada AGORA =====
    keys = pygame.key.get_pressed()
    moving = False
    if keys[pygame.K_RIGHT]:
        hero_x += hero_speed * dt / 1000
        hero_facing_right = True
        moving = True
    elif keys[pygame.K_LEFT]:
        hero_x -= hero_speed * dt / 1000
        hero_facing_right = False
        moving = True

    # não deixa o herói sair da tela
    hero_x = max(0, min(hero_x, 800 - 128))

    if moving:
        hero_anim_time += dt
        if hero_anim_time > 120:
            hero_curr_frame = (hero_curr_frame + 1) % 4
            hero_anim_time = 0
    else:
        # soltou a tecla -> para no frame 0 (parado)
        hero_curr_frame = 0
        hero_anim_time = 0

    # ===== ANIMAÇÃO 3: só anda enquanto run_animation for True =====
    if run_animation:
        mm_anim_time += dt
        if mm_anim_time > 100:
            mm_curr_frame += 1
            if mm_curr_frame >= MM_TOTAL_FRAMES:  # chegou no fim -> desliga
                mm_curr_frame = 0
                run_animation = False
            mm_anim_time = 0

    # ===== DESENHO =====
    screen.fill((255, 255, 255))

    # 1) constante
    screen.blit(anim1_frames[anim1_curr_frame], (50, 50))

    # 2) herói controlado
    if hero_facing_right:
        screen.blit(walk_right_frames[hero_curr_frame], (int(hero_x), hero_y))
    else:
        screen.blit(walk_left_frames[hero_curr_frame], (int(hero_x), hero_y))

    # 3) aparece e roda apenas depois de um clique ou aperto de espaço
    if run_animation:
        coluna = mm_curr_frame % 5
        linha = mm_curr_frame // 5
        recorte = (coluna * MM_FRAME_W, linha * MM_FRAME_H, MM_FRAME_W, MM_FRAME_H)
        screen.blit(megaman_spritesheet, (400, 80), recorte)

    pygame.display.update()
