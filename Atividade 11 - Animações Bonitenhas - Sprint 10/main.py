import sys
from pathlib import Path

import pygame
from pygame.locals import QUIT, KEYDOWN, MOUSEBUTTONDOWN

pygame.init()  # liga o Pygame

BASE_DIR = Path(__file__).resolve().parent  # pasta deste arquivo (as imagens carregam de qualquer lugar)
ASSETS = BASE_DIR / "assets" / "assets"

screen = pygame.display.set_mode((800, 600))  # cria a janela
pygame.display.set_caption("Animações Bonitenhas")
clock = pygame.time.Clock()  # controla o tempo entre os frames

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
anim1_frames = hero_frames[12:16]  # pega só os frames de frente
anim1_curr_frame = 0  # qual frame está aparecendo
anim1_time = 0  # tempo acumulado desde a última troca


# ---------------------------------------------------------------
# ANIMAÇÃO 2 — ENQUANTO SEGURO UMA TECLA (movimento) + PULO
# Herói andando para a direita (→) ou esquerda (←); pula com ↑
# ---------------------------------------------------------------
walk_right_frames = hero_frames[0:4]
walk_left_frames = hero_frames[4:8]
hero_x = 50
CHAO_Y = 400  # altura do chão (onde o herói pisa)
hero_y = CHAO_Y
hero_speed = 200  # pixels por segundo
hero_curr_frame = 0
hero_anim_time = 0
hero_facing_right = True  # pra saber pra qual lado ele fica olhando quando para

pulando = False  # True enquanto está no ar
velocidade_y = 0  # velocidade vertical (negativa = subindo)
FORCA_PULO = 600  # velocidade inicial do pulo, em pixels por segundo
GRAVIDADE = 1500  # quanto a velocidade aumenta para baixo a cada segundo


# ---------------------------------------------------------------
# ANIMAÇÃO 3 — UM CLIQUE OU UM APERTO DE TECLA (dispara e roda 1 vez)
# Megaman da SPRITESHEET: 10 frames em 2 linhas de 5
# ---------------------------------------------------------------
megaman_spritesheet = pygame.image.load(str(BASE_DIR / "megaman_spritesheet.png"))
MM_FRAME_W = 60  # 300 px de largura / 5 colunas
MM_FRAME_H = 64  # 128 px de altura / 2 linhas
MM_TOTAL_FRAMES = 10
run_animation = False  # True enquanto a animação 3 está rodando
mm_curr_frame = 0
mm_anim_time = 0


while True:
    for event in pygame.event.get():  # eventos acontecem UMA VEZ, no momento do clique/aperto
        if event.type == QUIT:
            pygame.quit()
            sys.exit()

        if event.type == KEYDOWN and event.key == pygame.K_SPACE:  # animação 3 pelo ESPAÇO
            run_animation = True
            mm_curr_frame = 0
            mm_anim_time = 0
        if event.type == MOUSEBUTTONDOWN:  # animação 3 pelo clique do mouse
            run_animation = True
            mm_curr_frame = 0
            mm_anim_time = 0

        if event.type == KEYDOWN and event.key == pygame.K_UP and not pulando:  # pulo: só se estiver no chão
            pulando = True
            velocidade_y = -FORCA_PULO  # no Pygame, subir é diminuir o y

    clock.tick(60)
    dt = clock.get_time()  # milissegundos desde o último frame

    # ===== ANIMAÇÃO 1: sempre soma o tempo e troca de frame =====
    anim1_time += dt
    if anim1_time > 150:  # 150 ms por frame
        anim1_curr_frame = (anim1_curr_frame + 1) % len(anim1_frames)  # o % volta para o 0 no fim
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

    hero_x = max(0, min(hero_x, 800 - 128))  # não deixa o herói sair da tela

    if pulando:
        velocidade_y += GRAVIDADE * dt / 1000  # a gravidade puxa para baixo
        hero_y += velocidade_y * dt / 1000
        if hero_y >= CHAO_Y:  # voltou ao chão -> termina o pulo
            hero_y = CHAO_Y
            velocidade_y = 0
            pulando = False

    if moving or pulando:  # anima andando ou no ar
        hero_anim_time += dt
        if hero_anim_time > 120:
            hero_curr_frame = (hero_curr_frame + 1) % 4
            hero_anim_time = 0
    else:
        hero_curr_frame = 0  # soltou a tecla -> para no frame 0 (parado)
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
    screen.fill((255, 255, 255))  # fundo branco

    screen.blit(anim1_frames[anim1_curr_frame], (50, 50))  # animação 1 (constante)

    if hero_facing_right:  # animação 2: herói controlado
        screen.blit(walk_right_frames[hero_curr_frame], (int(hero_x), int(hero_y)))
    else:
        screen.blit(walk_left_frames[hero_curr_frame], (int(hero_x), int(hero_y)))

    if run_animation:  # animação 3: só aparece depois do clique ou do espaço
        coluna = mm_curr_frame % 5
        linha = mm_curr_frame // 5
        recorte = (coluna * MM_FRAME_W, linha * MM_FRAME_H, MM_FRAME_W, MM_FRAME_H)  # pedaço da spritesheet
        screen.blit(megaman_spritesheet, (400, 80), recorte)

    pygame.display.update()
