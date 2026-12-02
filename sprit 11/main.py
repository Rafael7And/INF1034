import sys
from pathlib import Path

import pygame
from pygame.locals import QUIT, KEYDOWN

pygame.init()

BASE_DIR = Path(__file__).resolve().parent
ASSETS = BASE_DIR / "assets"

LARGURA_TELA = 800
ALTURA_TELA = 600
screen = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
pygame.display.set_caption("Sprint 11 - Floresta (top-down)")
clock = pygame.time.Clock()

TILE = 64

# ---------------------------------------------------------------
# TILESET (diferente do da aula) — gerado por gerar_tileset.py
# ---------------------------------------------------------------
tileset = pygame.image.load(str(ASSETS / "tileset_floresta.png")).convert()

# EXTRA: dicionário letra -> recorte no tileset (sem precisar de vários ifs)
#              (x no tileset, y no tileset, largura, altura)
RECORTES = {
    "G": (0 * TILE, 0 * TILE, TILE, TILE),  # grama
    "F": (1 * TILE, 0 * TILE, TILE, TILE),  # grama com flor
    "P": (2 * TILE, 0 * TILE, TILE, TILE),  # caminho de terra
    "A": (3 * TILE, 0 * TILE, TILE, TILE),  # água
    "T": (0 * TILE, 1 * TILE, TILE, TILE),  # árvore
    "R": (1 * TILE, 1 * TILE, TILE, TILE),  # pedra
    "M": (2 * TILE, 1 * TILE, TILE, TILE),  # muro
    "B": (3 * TILE, 1 * TILE, TILE, TILE),  # ponte
}
# Tiles em que o personagem NÃO pode entrar
SOLIDOS = "ATRM"

# ---------------------------------------------------------------
# EXTRA: mapa carregado de um .txt (cada letra = 1 tile)
# ---------------------------------------------------------------
with open(BASE_DIR / "mapa.txt", encoding="utf-8") as arquivo:
    mapa = [linha.rstrip("\n") for linha in arquivo if linha.strip()]

LARGURA_MAPA = len(mapa[0]) * TILE   # 40 * 64 = 2560 px
ALTURA_MAPA = len(mapa) * TILE       # 30 * 64 = 1920 px

# Monta a lista de colisores uma vez só (um Rect por tile sólido)
colisores = []
for i in range(len(mapa)):              # para cada linha
    for j in range(len(mapa[i])):       # para cada coluna (letra)
        if mapa[i][j] in SOLIDOS:
            colisores.append(pygame.Rect(j * TILE, i * TILE, TILE, TILE))

# ---------------------------------------------------------------
# PERSONAGEM (herói da Sprint 10, com animação nas 4 direções)
# ---------------------------------------------------------------
HERO_TAM = 96
hero_frames = [
    pygame.transform.scale(pygame.image.load(str(ASSETS / f"Hero_Walk_{i:02}.png")).convert_alpha(), (HERO_TAM, HERO_TAM))
    for i in range(1, 17)
]
ANIMACOES = {
    "direita": hero_frames[0:4],
    "esquerda": hero_frames[4:8],
    "cima": hero_frames[8:12],
    "baixo": hero_frames[12:16],
}

pos_x = 2 * TILE - 30      # posição no MUNDO (não na tela)
pos_y = 15 * TILE - 70
hero_speed = 0.25          # pixels por milissegundo
direcao = "baixo"
curr_frame = 0
anim_time = 0


def collider_do_heroi(x, y):
    # Colisor só nos "pés" do herói (fica mais natural no top-down)
    return pygame.Rect(x + 33, y + 72, 30, 18)


mostrar_colisores = False

while True:
    for event in pygame.event.get():
        if event.type == QUIT:
            pygame.quit()
            sys.exit()
        if event.type == KEYDOWN and event.key == pygame.K_F1:
            mostrar_colisores = not mostrar_colisores

    clock.tick(60)
    dt = clock.get_time()

    # ===== MOVIMENTO (4 direções) =====
    old_pos_x = pos_x
    old_pos_y = pos_y

    keys = pygame.key.get_pressed()
    moving = True
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        pos_x = pos_x + hero_speed * dt
        direcao = "direita"
    elif keys[pygame.K_LEFT] or keys[pygame.K_a]:
        pos_x = pos_x - hero_speed * dt
        direcao = "esquerda"
    elif keys[pygame.K_UP] or keys[pygame.K_w]:
        pos_y = pos_y - hero_speed * dt
        direcao = "cima"
    elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
        pos_y = pos_y + hero_speed * dt
        direcao = "baixo"
    else:
        moving = False

    # ===== COLISÃO (colliderect, como em aula): bateu -> volta pra posição antiga =====
    collider_jogador = collider_do_heroi(pos_x, pos_y)
    for collider in colisores:
        if collider_jogador.colliderect(collider):
            pos_x = old_pos_x
            pos_y = old_pos_y
            break

    # ===== ANIMAÇÃO =====
    if moving:
        anim_time += dt
        if anim_time > 120:
            curr_frame = (curr_frame + 1) % 4
            anim_time = 0
    else:
        curr_frame = 0
        anim_time = 0

    # ===== CÂMERA: centraliza no herói, sem passar da borda do mapa =====
    cam_x = pos_x + HERO_TAM / 2 - LARGURA_TELA / 2
    cam_y = pos_y + HERO_TAM / 2 - ALTURA_TELA / 2
    cam_x = int(max(0, min(cam_x, LARGURA_MAPA - LARGURA_TELA)))
    cam_y = int(max(0, min(cam_y, ALTURA_MAPA - ALTURA_TELA)))

    # ===== DESENHO =====
    screen.fill((0, 0, 0))

    # Só desenha os tiles que aparecem na tela
    primeira_col = cam_x // TILE
    primeira_lin = cam_y // TILE
    ultima_col = min(len(mapa[0]), primeira_col + LARGURA_TELA // TILE + 2)
    ultima_lin = min(len(mapa), primeira_lin + ALTURA_TELA // TILE + 2)

    for i in range(primeira_lin, ultima_lin):
        for j in range(primeira_col, ultima_col):
            letra = mapa[i][j]
            screen.blit(tileset, (j * TILE - cam_x, i * TILE - cam_y), RECORTES[letra])

    screen.blit(ANIMACOES[direcao][curr_frame], (int(pos_x) - cam_x, int(pos_y) - cam_y))

    if mostrar_colisores:
        for collider in colisores:
            pygame.draw.rect(screen, (255, 0, 0), collider.move(-cam_x, -cam_y), 1)
        pygame.draw.rect(screen, (0, 0, 255), collider_do_heroi(pos_x, pos_y).move(-cam_x, -cam_y), 2)

    pygame.display.update()
