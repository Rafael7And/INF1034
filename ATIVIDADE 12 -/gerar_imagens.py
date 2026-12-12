# Desenha o tileset.png e o personagem.png (só precisa rodar se quiser mudar os desenhos)
import os
import pygame

pasta = os.path.dirname(os.path.abspath(__file__))  # pasta deste arquivo

# ---------- Tileset: 5 tiles de 64x64, um do lado do outro ----------
tileset = pygame.Surface((320, 64))
for i in range(5):
    pygame.draw.rect(tileset, (112, 84, 72), (i * 64, 0, 64, 64))  # fundo de terra em todos
    pygame.draw.rect(tileset, (140, 108, 92), (i * 64 + 12, 16, 8, 4))  # pedrinhas
    pygame.draw.rect(tileset, (140, 108, 92), (i * 64 + 40, 44, 8, 4))

# tile 1: parede de pedra
pygame.draw.rect(tileset, (62, 58, 86), (64, 0, 64, 64))
pygame.draw.rect(tileset, (96, 90, 124), (68, 4, 56, 24))
pygame.draw.rect(tileset, (96, 90, 124), (68, 34, 24, 26))
pygame.draw.rect(tileset, (96, 90, 124), (98, 34, 26, 26))

# tile 2: cristal
pygame.draw.polygon(tileset, (88, 224, 232), [(160, 6), (178, 30), (172, 58), (148, 58), (142, 30)])
pygame.draw.line(tileset, (232, 248, 255), (156, 16), (156, 50), 4)

# tile 3: poça de água
pygame.draw.ellipse(tileset, (40, 104, 160), (194, 6, 60, 52))
pygame.draw.rect(tileset, (96, 176, 216), (208, 24, 24, 4))
pygame.draw.rect(tileset, (96, 176, 216), (220, 38, 20, 4))

# tile 4: cogumelo (dá para passar por cima)
pygame.draw.rect(tileset, (232, 248, 255), (284, 30, 10, 20))
pygame.draw.ellipse(tileset, (184, 112, 240), (270, 14, 38, 24))

pygame.image.save(tileset, os.path.join(pasta, "tileset.png"))

# ---------- Personagem: 4 direções (linhas) x 4 passos (colunas), 64x80 cada ----------
folha = pygame.Surface((256, 320), pygame.SRCALPHA)
for linha, direcao in enumerate(["baixo", "cima", "esquerda", "direita"]):
    for passo in range(4):
        x = passo * 64
        y = linha * 80
        sobe_esq = 6 if passo == 1 else 0  # qual perna está levantada
        sobe_dir = 6 if passo == 3 else 0
        pygame.draw.rect(folha, (104, 72, 56), (x + 18, y + 60, 12, 18 - sobe_esq))  # pernas
        pygame.draw.rect(folha, (104, 72, 56), (x + 34, y + 60, 12, 18 - sobe_dir))
        pygame.draw.rect(folha, (240, 184, 40), (x + 14, y + 38, 36, 24))  # colete
        pygame.draw.rect(folha, (200, 136, 96), (x + 16, y + 14, 32, 26))  # cabeça
        pygame.draw.rect(folha, (240, 184, 40), (x + 12, y + 4, 40, 14))  # capacete

        if direcao == "baixo":  # de frente: dois olhos e a lanterna
            pygame.draw.rect(folha, (16, 16, 24), (x + 22, y + 24, 6, 6))
            pygame.draw.rect(folha, (16, 16, 24), (x + 36, y + 24, 6, 6))
            pygame.draw.rect(folha, (232, 248, 255), (x + 27, y + 7, 10, 8))
        if direcao == "esquerda":
            pygame.draw.rect(folha, (16, 16, 24), (x + 20, y + 24, 6, 6))
            pygame.draw.rect(folha, (232, 248, 255), (x + 8, y + 7, 8, 8))
        if direcao == "direita":
            pygame.draw.rect(folha, (16, 16, 24), (x + 38, y + 24, 6, 6))
            pygame.draw.rect(folha, (232, 248, 255), (x + 48, y + 7, 8, 8))

pygame.image.save(folha, os.path.join(pasta, "personagem.png"))
print("Imagens geradas!")
