# Gera o tileset "floresta" (assets/tileset_floresta.png) desenhado com pygame.
# Rode uma vez:  python gerar_tileset.py
# Grade de 4 colunas x 2 linhas, cada tile com 64x64:
#   linha 0: grama | grama com flor | caminho de terra | água
#   linha 1: árvore | pedra         | muro de pedra    | ponte de madeira
import random
from pathlib import Path

import pygame

T = 64
BASE_DIR = Path(__file__).resolve().parent
random.seed(7)

pygame.init()
sheet = pygame.Surface((T * 4, T * 2))


def grama(x, y):
    pygame.draw.rect(sheet, (88, 170, 72), (x, y, T, T))
    for _ in range(18):
        gx, gy = x + random.randint(3, T - 4), y + random.randint(4, T - 3)
        pygame.draw.line(sheet, (64, 140, 56), (gx, gy), (gx + random.choice((-2, 2)), gy - 4), 2)


def grama_flor(x, y):
    grama(x, y)
    for fx, fy, cor in ((16, 18, (250, 240, 90)), (44, 30, (240, 120, 160)), (24, 46, (255, 255, 255))):
        for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3)):
            pygame.draw.circle(sheet, cor, (x + fx + dx, y + fy + dy), 3)
        pygame.draw.circle(sheet, (240, 170, 40), (x + fx, y + fy), 2)


def caminho(x, y):
    pygame.draw.rect(sheet, (196, 160, 104), (x, y, T, T))
    for _ in range(14):
        px, py = x + random.randint(4, T - 5), y + random.randint(4, T - 5)
        pygame.draw.circle(sheet, (170, 136, 86), (px, py), random.randint(1, 3))


def agua(x, y):
    pygame.draw.rect(sheet, (52, 120, 200), (x, y, T, T))
    for wy in (12, 32, 52):
        for wx in (6, 36):
            pygame.draw.arc(sheet, (140, 200, 250), (x + wx, y + wy - 4, 20, 8), 0, 3.14, 2)


def arvore(x, y):
    grama(x, y)
    pygame.draw.ellipse(sheet, (40, 90, 40), (x + 10, y + 46, 44, 14))           # sombra
    pygame.draw.rect(sheet, (110, 70, 36), (x + 27, y + 36, 10, 18))            # tronco
    pygame.draw.circle(sheet, (30, 110, 46), (x + 32, y + 26), 22)              # copa
    pygame.draw.circle(sheet, (46, 140, 60), (x + 26, y + 20), 12)
    pygame.draw.circle(sheet, (70, 165, 80), (x + 24, y + 16), 5)


def pedra(x, y):
    grama(x, y)
    pygame.draw.ellipse(sheet, (60, 110, 50), (x + 8, y + 40, 50, 14))
    pygame.draw.ellipse(sheet, (128, 128, 136), (x + 8, y + 14, 48, 38))
    pygame.draw.ellipse(sheet, (170, 170, 180), (x + 16, y + 18, 22, 14))


def muro(x, y):
    pygame.draw.rect(sheet, (90, 90, 100), (x, y, T, T))
    for linha in range(4):
        desloc = 0 if linha % 2 == 0 else 16
        for col in range(-1, 3):
            bx = x + col * 32 + desloc
            r = pygame.Rect(bx + 1, y + linha * 16 + 1, 30, 14).clip(pygame.Rect(x, y, T, T))
            pygame.draw.rect(sheet, (150, 150, 160), r)


def ponte(x, y):
    agua(x, y)
    pygame.draw.rect(sheet, (150, 100, 50), (x, y + 4, T, T - 8))
    for py in range(y + 4, y + T - 4, 8):
        pygame.draw.line(sheet, (110, 70, 34), (x, py), (x + T, py), 2)
    pygame.draw.rect(sheet, (90, 56, 26), (x, y + 2, T, 4))
    pygame.draw.rect(sheet, (90, 56, 26), (x, y + T - 6, T, 4))


for i, f in enumerate((grama, grama_flor, caminho, agua, arvore, pedra, muro, ponte)):
    f((i % 4) * T, (i // 4) * T)

pygame.image.save(sheet, str(BASE_DIR / "assets" / "tileset_floresta.png"))
print("tileset salvo em assets/tileset_floresta.png")
