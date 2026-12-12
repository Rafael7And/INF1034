# Atividade 12 - Mapa da caverna
import os  # para montar o caminho dos arquivos
import pygame  # biblioteca que cria a janela e desenha

pygame.init()  # liga o Pygame

pasta = os.path.dirname(os.path.abspath(__file__))  # pasta onde este arquivo está
tela = pygame.display.set_mode((800, 600))  # cria a janela
pygame.display.set_caption("Atividade 12")
relogio = pygame.time.Clock()  # conta o tempo entre uma volta e outra

blocos = pygame.image.load(os.path.join(pasta, "blocos.png"))  # pedaços do mapa
folha = pygame.image.load(os.path.join(pasta, "personagem.png"))  # desenhos do personagem

# ---------- Dicionário: letra -> recorte na imagem de blocos (x, y, largura, altura) ----------
RECORTES = {
    ".": (0, 0, 64, 64),  # terra
    "P": (64, 0, 64, 64),  # parede
    "C": (128, 0, 64, 64),  # cristal
    "A": (192, 0, 64, 64),  # água
    "m": (256, 0, 64, 64),  # cogumelo
}
SOLIDOS = "PCA"  # letras que o personagem não atravessa

# ---------- Mapa carregado do txt ----------
mapa = []
with open(os.path.join(pasta, "mapa.txt")) as arquivo:
    for linha in arquivo:
        mapa.append(linha.strip())

# ---------- Colisores: um quadrado para cada bloco sólido ----------
colisores = []
for i in range(len(mapa)):  # i = linha
    for j in range(len(mapa[i])):  # j = coluna
        if mapa[i][j] in SOLIDOS:
            colisores.append(pygame.Rect(j * 64, i * 64, 64, 64))

# ---------- Personagem ----------
LINHAS = {"baixo": 0, "cima": 1, "esquerda": 2, "direita": 3}  # linha de cada direção na folha
x = 128  # posição no mapa (não na tela)
y = 300
direcao = "baixo"
quadro = 0
tempo = 0

# ---------- Laço principal ----------
rodando = True
while rodando:
    dt = relogio.tick(60)  # milissegundos desde a última volta

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:  # clicou no X
            rodando = False

    antigo_x = x  # guarda a posição para voltar se bater
    antigo_y = y

    teclas = pygame.key.get_pressed()  # teclas que estão sendo seguradas
    andando = True
    if teclas[pygame.K_RIGHT]:
        x += 0.25 * dt
        direcao = "direita"
    elif teclas[pygame.K_LEFT]:
        x -= 0.25 * dt
        direcao = "esquerda"
    elif teclas[pygame.K_UP]:
        y -= 0.25 * dt
        direcao = "cima"
    elif teclas[pygame.K_DOWN]:
        y += 0.25 * dt
        direcao = "baixo"
    else:
        andando = False

    pes = pygame.Rect(x + 14, y + 56, 36, 22)  # só os pés batem
    for colisor in colisores:
        if pes.colliderect(colisor):  # bateu: volta para onde estava
            x = antigo_x
            y = antigo_y

    if andando:
        tempo += dt
        if tempo > 130:  # troca de desenho
            quadro = (quadro + 1) % 4
            tempo = 0
    else:
        quadro = 0  # parado

    # ---------- Câmera: segue o personagem sem sair do mapa ----------
    cam_x = x - 368  # deixa o personagem no meio da tela
    cam_y = y - 260
    cam_x = int(max(0, min(cam_x, len(mapa[0]) * 64 - 800)))  # trava nas bordas
    cam_y = int(max(0, min(cam_y, len(mapa) * 64 - 600)))

    # ---------- Desenho ----------
    for i in range(len(mapa)):
        for j in range(len(mapa[i])):
            tela.blit(blocos, (j * 64 - cam_x, i * 64 - cam_y), RECORTES[mapa[i][j]])

    recorte = (quadro * 64, LINHAS[direcao] * 80, 64, 80)  # quadro certo da folha
    tela.blit(folha, (x - cam_x, y - cam_y), recorte)

    pygame.display.flip()  # mostra na janela

pygame.quit()  # encerra o Pygame
