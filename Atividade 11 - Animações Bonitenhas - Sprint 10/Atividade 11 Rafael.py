# Atividade 11 - Animações no Pygame
import os  # para montar o caminho das imagens
import pygame  # biblioteca que cria a janela e desenha

pygame.init()  # liga o Pygame

pasta = os.path.dirname(os.path.abspath(__file__))  # pasta onde este arquivo está
tela = pygame.display.set_mode((800, 600))  # cria a janela (largura, altura)
pygame.display.set_caption("Atividade 11")
relogio = pygame.time.Clock()  # conta o tempo entre uma volta e outra

# ---------- Imagens do herói ----------
frames = []  # lista com os 16 desenhos do herói
for i in range(1, 17):
    nome = f"Hero_Walk_{i:02}.png"  # 01, 02, 03 ... 16
    imagem = pygame.image.load(os.path.join(pasta, "assets", "assets", nome))
    frames.append(imagem)

anda_direita = frames[0:4]  # desenhos 01 a 04
anda_esquerda = frames[4:8]  # desenhos 05 a 08
de_frente = frames[12:16]  # desenhos 13 a 16

# ---------- Animação 1: roda o tempo todo ----------
frame1 = 0  # qual desenho está aparecendo
tempo1 = 0  # tempo desde a última troca

# ---------- Animação 2: personagem (anda e pula) ----------
x = 50  # posição do herói na horizontal
chao = 400  # altura do chão
y = chao  # o herói começa no chão
frame2 = 0
tempo2 = 0
olhando_direita = True  # para saber para qual lado ele olha quando para
pulando = False  # True enquanto está no ar
vel_y = 0  # velocidade para cima ou para baixo

# ---------- Animação 3: Megaman da spritesheet, roda uma vez ----------
megaman = pygame.image.load(os.path.join(pasta, "megaman_spritesheet.png"))  # 2 linhas com 5 desenhos
larg_mm = 60  # largura de cada desenho
alt_mm = 64  # altura de cada desenho
rodando_mm = False  # True enquanto a animação está acontecendo
frame3 = 0
tempo3 = 0

# ---------- Laço principal ----------
rodando = True
while rodando:
    dt = relogio.tick(60)  # milissegundos desde a última volta

    for evento in pygame.event.get():  # o evento acontece uma vez só, no momento que aperta
        if evento.type == pygame.QUIT:  # clicou no X
            rodando = False

        if evento.type == pygame.MOUSEBUTTONDOWN:  # clique liga a animação 3
            rodando_mm = True
            frame3 = 0
            tempo3 = 0

        if evento.type == pygame.KEYDOWN:  # apertou alguma tecla
            if evento.key == pygame.K_SPACE:  # espaço também liga a animação 3
                rodando_mm = True
                frame3 = 0
                tempo3 = 0
            if evento.key == pygame.K_UP and not pulando:  # seta para cima pula, só se estiver no chão
                pulando = True
                vel_y = -600  # negativo porque no Pygame subir é diminuir o y

    # animação 1
    tempo1 += dt
    if tempo1 > 150:  # troca de desenho a cada 150 ms
        frame1 = (frame1 + 1) % 4  # o % faz voltar para 0 depois do 3
        tempo1 = 0

    # animação 2
    teclas = pygame.key.get_pressed()  # teclas que estão sendo seguradas agora
    andando = False
    if teclas[pygame.K_RIGHT]:
        x += 200 * dt / 1000  # 200 pixels por segundo
        olhando_direita = True
        andando = True
    elif teclas[pygame.K_LEFT]:
        x -= 200 * dt / 1000
        olhando_direita = False
        andando = True

    if x < 0:  # não deixa sair pela esquerda
        x = 0
    if x > 800 - 128:  # nem pela direita (o herói tem 128 de largura)
        x = 800 - 128

    if pulando:
        vel_y += 1500 * dt / 1000  # gravidade puxando para baixo
        y += vel_y * dt / 1000
        if y >= chao:  # chegou no chão, acaba o pulo
            y = chao
            pulando = False

    if andando or pulando:
        tempo2 += dt
        if tempo2 > 120:
            frame2 = (frame2 + 1) % 4
            tempo2 = 0
    else:
        frame2 = 0  # soltou a tecla, fica parado
        tempo2 = 0

    # animação 3
    if rodando_mm:
        tempo3 += dt
        if tempo3 > 100:
            frame3 += 1
            tempo3 = 0
            if frame3 == 10:  # passou pelos 10 desenhos, desliga
                rodando_mm = False
                frame3 = 0

    # ---------- Desenho ----------
    tela.fill((255, 255, 255))  # fundo branco
    tela.blit(de_frente[frame1], (50, 50))  # animação 1

    if olhando_direita:  # animação 2
        tela.blit(anda_direita[frame2], (x, y))
    else:
        tela.blit(anda_esquerda[frame2], (x, y))

    if rodando_mm:  # animação 3
        coluna = frame3 % 5  # posição na linha (0 a 4)
        linha = frame3 // 5  # linha 0 ou 1
        recorte = (coluna * larg_mm, linha * alt_mm, larg_mm, alt_mm)  # pedaço da imagem que vai aparecer
        tela.blit(megaman, (400, 80), recorte)

    pygame.display.flip()  # mostra na janela o que foi desenhado

pygame.quit()  # encerra o Pygame
