from pygame import *
import os
import pygame
from pygame.locals import QUIT, KEYDOWN
pygame.init() #atv o som e video do pygame

# 1 JANELA+++++

LARGURA, ALTURA = 800, 600
tela = pygame.display.set_mode((LARGURA, ALTURA))   # largura x altura  pixels
pygame.display.set_caption("A FUGA") #titulo da tela ou jog
relogio = pygame.time.Clock()       # controla a veloci do jogo (FPS)
fonte = pygame.font.Font(None, 28) #fonte da letra


CHAO = 480        # y (altura na tela) 
VEL_ANDAR = 5    #pixels que o personagem anda por quadro
GRAVIDADE = 0.8      #velocidade vertical aumenta por quadro
FORCA_PULO = 15    #velocidade para cima no começo do pulo
LARGURA_JOGADOR = 30
ALTURA_EM_PE = 57
ALTURA_ABAIXADO = 32
DURACAO_SOCO = 22   
VIDAS_INICIAIS = 3     # quantos toques de sapo o jogador aguenta
TEMPO_INVENCIVEL = 90  # quadros sem levar dano depois de um toque (90 = 1,5 s)
META_ACERTOS = 10      # acertos necessários para vencer

###########3) "estado" do personagem ----------------

x = 100               # posição horizontal (lado esquerdo do personagem)
pe = CHAO             # posição vertical dos PÉS (usar os pés facilita agachar)
vel_y = 0             # velocidade vertical: negativo = subindo, positivo = descendo
no_chao = True        # está tocando o chão?
abaixado = False
direcao = 1           # 1 = olhando para a direita, -1 = para a esquerda
soco_tempo = 0        # quadros que faltam para o soco acabar (0 = sem soco)
vidas = VIDAS_INICIAIS
invencivel = 0        # quadros de proteção que faltam (0 = pode levar dano)

#### skins (imagens) ------------------------------
PASTA_SKINS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "skins")

def carregar_skin(nome, altura):
    img = pygame.image.load(os.path.join(PASTA_SKINS, nome)).convert_alpha()
    img = img.subsurface(img.get_bounding_rect()).copy()   # corta a margem transparente
    largura = int(img.get_width() * altura / img.get_height())
    return pygame.transform.smoothscale(img, (largura, altura))

# as imagens olham para a DIREITA; para olhar para a esquerda é só espelhar
PASTA_HEROI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "heroi")
ESCALA_HEROI = 80 / 139     # o herói em pé (139 px) vira 80 px; todos os quadros usam a mesma escala

def carregar_heroi(nome):
    img = pygame.image.load(os.path.join(PASTA_HEROI, nome + ".png")).convert_alpha()
    tamanho = (int(img.get_width() * ESCALA_HEROI), int(img.get_height() * ESCALA_HEROI))
    return pygame.transform.smoothscale(img, tamanho)

heroi_parado = carregar_heroi("parado")
heroi_andando = [carregar_heroi(f"andar_{i}") for i in range(1, 7)]
heroi_pulando = carregar_heroi("pular")
heroi_agachado = carregar_heroi("agachar")
heroi_soco = [carregar_heroi(f"soco_{i}") for i in range(1, 5)]    # 4 quadros do soco
anim_andar = 0          # contador para trocar os quadros da caminhada

skin_sapo = carregar_skin("mob_sapo_toga.png", 80)

# inimigos: sapos que andam de um lado para o outro
VEL_SAPO = 2
def criar_sapo(x_inicial):
    rect = skin_sapo.get_rect(midbottom=(x_inicial, CHAO))
    return {"rect": rect, "dir": -1, "min": x_inicial - 120, "max": x_inicial + 120}

sapos = [criar_sapo(450), criar_sapo(650)]
pontos = 0

################# LOOP PRINCIPAL   -----------------------

rodando = True
fim = False
jogador = pygame.Rect(x, pe - ALTURA_EM_PE, LARGURA_JOGADOR, ALTURA_EM_PE)
while rodando:

    for evento in pygame.event.get():
        if evento.type == QUIT: #fechar a janela
            rodando = False

        if evento.type == KEYDOWN:
            if evento.key == pygame.K_ESCAPE:
                rodando = False

            # faz o persona pular, só se estiver no chão e em pé
            if evento.key == pygame.K_SPACE and no_chao and not abaixado:
                vel_y = -FORCA_PULO     # negativo = vai para cima

            ## apenas um soco por vez ate acaba
            if evento.key == pygame.K_z and soco_tempo == 0:
                soco_tempo = DURACAO_SOCO

            # R recomeça, só depois que o jogo acabou
            if evento.key == pygame.K_r and fim:
                x, pe, vel_y, direcao = 100, CHAO, 0, 1
                soco_tempo, invencivel, pontos = 0, 0, 0
                vidas = VIDAS_INICIAIS
                sapos = [criar_sapo(450), criar_sapo(650)]

    fim = vidas <= 0 or pontos >= META_ACERTOS
    teclas = pygame.key.get_pressed() # retorna uma lista de todas as teclas

    if not fim:
        #############----- 2 quando presionar uma TECLA(get_pressed)

        #agachar
        abaixado = teclas[pygame.K_DOWN] and no_chao
        if abaixado:
            altura = ALTURA_ABAIXADO
        else: 
                altura = ALTURA_EM_PE

        # NAO andar agachado
        if not abaixado:
            if teclas[pygame.K_LEFT]:
                x -= VEL_ANDAR
                direcao = -1
            if teclas[pygame.K_RIGHT]:
                x += VEL_ANDAR
                direcao = 1 

        # nao sair da tela/ se n fica vai embora 
        if x < 0:
            x = 0
        if x > LARGURA - LARGURA_JOGADOR:
            x = LARGURA - LARGURA_JOGADOR
        # gravidade para descer a cada quadro
        vel_y += GRAVIDADE
        pe += vel_y

        #chao se nao passar do chao
        if pe > CHAO: #passou do chao?
            pe = CHAO #volta pro chao bolsominon
            vel_y = 0 #para de cair
            no_chao = True
        else:
            no_chao = False

        #retangulo do jogador(area do personagem p colisao)
        jogador = pygame.Rect(x, pe - altura, LARGURA_JOGADOR, altura) #x,y,largura,altura

        #soco 
        punho = None
        if soco_tempo > 0: #existe um punho na frente do personagem
            soco_tempo -= 1 #a cada quadro, diminui o tempo do soco
            if direcao == 1: #olhando para a direita
                    punho = pygame.Rect(jogador.right, jogador.top + 12, 26, 14)
            else: #olhando para a esquerda
                    punho = pygame.Rect(jogador.left - 26, jogador.top + 12, 26, 14)
                # COLISÃO: o punho encostou em algum sapo? (ele some e volta no lado oposto)
            for sapo in sapos:
                if punho.colliderect(sapo["rect"]):
                    pontos += 1
                    novo_x = 700 if jogador.centerx < LARGURA // 2 else 100
                    sapo.update(criar_sapo(novo_x))

        # sapos andam e viram nas pontas
        for sapo in sapos:
            sapo["rect"].x += VEL_SAPO * sapo["dir"]
            if sapo["rect"].centerx < sapo["min"]:
                sapo["dir"] = 1
            elif sapo["rect"].centerx > sapo["max"]:
                sapo["dir"] = -1

        # DANO: sapo encostou no jogador? (inflate encolhe a área do sapo, fica mais justo)
        if invencivel > 0:
            invencivel -= 1
        else:
            for sapo in sapos:
                if jogador.colliderect(sapo["rect"].inflate(-30, -20)):
                    vidas -= 1
                    invencivel = TEMPO_INVENCIVEL
                    break      # no máximo um dano por quadro

    # para desenhar
    tela.fill((120,190,240)) #cor do ceu
    pygame.draw.rect(tela, (90, 160, 80), (0, CHAO, LARGURA, ALTURA - CHAO)) #chao

    #sapos (espelhados quando andam para a esquerda)
    for sapo in sapos:
        img = skin_sapo if sapo["dir"] == 1 else pygame.transform.flip(skin_sapo, True, False)
        tela.blit(img, sapo["rect"])

    #personagem com a skin (espelhada quando olha para a esquerda)
    andando = (teclas[pygame.K_LEFT] or teclas[pygame.K_RIGHT]) and not abaixado
    socando = soco_tempo > 0
    if socando:
        # o quadro depende de quanto do soco já passou (0 a 1)
        progresso = (DURACAO_SOCO - soco_tempo) / DURACAO_SOCO
        img = heroi_soco[min(len(heroi_soco) - 1, int(progresso * len(heroi_soco)))]
    elif abaixado:
        img = heroi_agachado
    elif not no_chao:
        img = heroi_pulando
    elif andando:
        anim_andar += 0.2     # a cada 5 quadros troca de imagem
        img = heroi_andando[int(anim_andar) % len(heroi_andando)]
    else:
        img = heroi_parado
    if direcao == -1:
        img = pygame.transform.flip(img, True, False)
    # pisca enquanto está invencível: desenha 5 quadros sim, 5 não
    if invencivel % 10 < 5:
        if socando:
            # fixa o corpo no lugar para só o braço esticar na direção do soco
            pos = img.get_rect(bottom=jogador.bottom)
            if direcao == 1:
                pos.left = jogador.centerx - 20
            else:
                pos.right = jogador.centerx + 20
            tela.blit(img, pos)
        else:
            tela.blit(img, img.get_rect(midbottom=(jogador.centerx, jogador.bottom)))

    #textos na tela em cima do jogo
    tela.blit(fonte.render(f"Acertos: {pontos}/{META_ACERTOS}   Vidas: {vidas}", True, (0, 0, 0)), (16, 12))
    tela.blit(fonte.render("SETAS andar   ESPAÇO pular   SETA BAIXO agachar   Z soco", True, (0, 0, 0)), (16, 40))

    # mensagem final no meio da tela
    if vidas <= 0 or pontos >= META_ACERTOS:
        msg = "VOCÊ ESCAPOU!" if vidas > 0 else "FOI PRESO!"
        texto = fonte.render(msg + "   R = jogar de novo   ESC = sair", True, (255, 255, 255), (0, 0, 0))
        tela.blit(texto, texto.get_rect(center=(LARGURA // 2, ALTURA // 2)))

    pygame.display.flip()      # mostra na tela tudo o que foi desenhado
    relogio.tick(60)     # para ficar em 60 (fPS)

pygame.quit()

