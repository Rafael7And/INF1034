from pygame import *
import pygame
from pygame.locals import QUIT, KEYDOWN
pygame.init() #atv o som e video do pygame

# 1 JANELA+++++

LARGURA, ALTURA = 800, 600
tela = pygame.display.set_mode((LARGURA, ALTURA))   # largura x altura  pixels
pygame.display.set_caption("A FUGA") #titulo da tela ou jog
relogio = pygame.time.Clock()       # controla a veloci do jogo (FPS)
fonte = pygame.font.Font(None, 28) #fonte da letra


CHAO = 422          # y (altura na tela) 
VEL_ANDAR = 5    #pixels que o personagem anda por quadro
GRAVIDADE = 0.8      #velocidade vertical aumenta por quadro
FORCA_PULO = 15    #velocidade para cima no começo do pulo
LARGURA_JOGADOR = 30
ALTURA_EM_PE = 57
ALTURA_ABAIXADO = 32
DURACAO_SOCO = 22   

###########3) "estado" do personagem ----------------

x = 100               # posição horizontal (lado esquerdo do personagem)
pe = CHAO             # posição vertical dos PÉS (usar os pés facilita agachar)
vel_y = 0             # velocidade vertical: negativo = subindo, positivo = descendo
no_chao = True        # está tocando o chão?
abaixado = False
direcao = 1           # 1 = olhando para a direita, -1 = para a esquerda
soco_tempo = 0        # quadros que faltam para o soco acabar (0 = sem soco)
soco_acertou = False  # o soco atual já acertou o alvo? (evita contar duas vezes)

# teste  para ver  mobs futuros
alvo = pygame.Rect(600, CHAO - 60, 40, 60)
alvo_piscar = 0
pontos = 0

################# LOOP PRINCIPAL   -----------------------

rodando = True
while rodando:

    for evento in pygame.event.get():
        if evento.type == QUIT: #fechar a janela
            rodando = False

        if evento.type == KEYDOWN:
            if evento.type == pygame.K_ESCAPE:
                rodando = False

# faz o persona pular pular, só se estiver no chão e em pé
        if evento.type == pygame.K_SPACE and no_chao and not abaixado:
            vel_y = -FORCA_PULO     # negativo = vai para cima

## apenas um soco por vez ate acaba
        if evento.key == pygame.K_Z and soco_tempo == 0:
            soco_tempo = DURACAO_SOCO
            soco_acertou = False

#############----- 2 quando presionar uma TECLA(get_pressed)
teclas = pygame.key.get_pressed() # retorna uma lista de todas as teclas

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
    X = LARGURA -LARGURA_JOGADOR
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
jogador = pygame.rect(x, pe - altura, LARGURA_JOGADOR, altura) #x,y,largura,altura

#soco 
punho = None
if soco_tempo > 0: #existe um punho na frente do personagem
    soco_tempo -= 1 #a cada quadro, diminui o tempo do soco
    if direcao == 1: #olhando para a direita
            punho = pygame.Rect(jogador.right, jogador.top + 12, 26, 14)
    else: #olhando para a esquerda
            punho = pygame.Rect(jogador.left - 26, jogador.top + 12, 26, 14)
        # COLISÃO: o punho encostou no alvo?
    if not soco_acertou and punho.colliderect(alvo):
            soco_acertou = True
            pontos += 1
            alvo_piscar = 10

if alvo_piscar > 0:
    alvo_piscar -= 1

# para desenhar
tela.fill((120,190,240)) #cor do ceu
pygame.draw.rect(tela, (90, 160, 80), (0, CHAO, LARGURA, ALTURA - CHAO)) #chao



