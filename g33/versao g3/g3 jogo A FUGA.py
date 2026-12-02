"""Primeiro protótipo de A Fuga.

Esta versão começa do zero e usa formas simples no lugar da arte final.
O objetivo é entender os controles, o pulo, o agachamento e o soco.
"""

import pygame


# Inicialização e configuração da janela
pygame.init()

LARGURA = 960
ALTURA = 540
FPS = 60

tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("A Fuga - protótipo")
relogio = pygame.time.Clock()
fonte = pygame.font.Font(None, 30)


# 2. Cores usadas nos desenhos provisórios
COR_CEU = (135, 195, 235)
COR_CHAO = (65, 145, 80)
COR_JOGADOR = (35, 80, 190)
COR_CABECA = (235, 185, 145)
COR_SOCO = (245, 190, 60)
COR_TEXTO = (25, 25, 25)


# 3. Dados do jogador e da física
CHAO_Y = 455
LARGURA_JOGADOR = 38
ALTURA_EM_PE = 58
ALTURA_AGACHADO = 36

player = pygame.Rect(
    100,
    CHAO_Y - ALTURA_EM_PE,
    LARGURA_JOGADOR,
    ALTURA_EM_PE,
)

velocidade_x = 0
velocidade_y = 0.0
gravidade = 0.65
forca_pulo = -13
velocidade_andar = 5
no_chao = True
olhando_para = 1  # 1 aponta para a direita; -1 aponta para a esquerda.


# 4. Variáveis do soco
TECLAS_POR_SOCO = (pygame.K_z,)
DURACAO_SOCO = 12  # duração em quadros; 12 quadros duram 0,2 s a 60 FPS.
TEMPO_SOCO = 0
LARGURA_SOCO = 30
ALTURA_SOCO = 16


def criar_area_do_soco():
    """Cria o retângulo à frente do jogador que representa o punho."""
    y_soco = player.y + player.height // 2 - ALTURA_SOCO // 2

    if olhando_para == 1:
        x_soco = player.right
    else:
        x_soco = player.left - LARGURA_SOCO

    return pygame.Rect(x_soco, y_soco, LARGURA_SOCO, ALTURA_SOCO)


def desenhar_jogador():
    """Desenha um boneco provisório usando formas do Pygame."""
    pygame.draw.rect(tela, COR_JOGADOR, player, border_radius=6)

    # Cabeça: o círculo acompanha a altura do corpo ao agachar.
    raio_cabeca = 11
    centro_cabeca = (player.centerx, player.y + raio_cabeca + 2)
    pygame.draw.circle(tela, COR_CABECA, centro_cabeca, raio_cabeca)

    # Olho simples para indicar para qual lado o personagem está olhando.
    deslocamento_olho = 5 * olhando_para
    olho = (player.centerx + deslocamento_olho, centro_cabeca[1] - 1)
    pygame.draw.circle(tela, (20, 20, 20), olho, 2)

    # Durante o soco, desenhamos o braço à frente do personagem.
    if TEMPO_SOCO > 0:
        area_soco = criar_area_do_soco()
        pygame.draw.rect(tela, COR_SOCO, area_soco, border_radius=5)


def desenhar_cenario():
    """Desenha o fundo provisório, o chão e as instruções."""
    tela.fill(COR_CEU)
    pygame.draw.rect(
        tela,
        COR_CHAO,
        (0, CHAO_Y, LARGURA, ALTURA - CHAO_Y),
    )

    instrucoes = [
        "Setas esquerda/direita: andar",
        "Espaco: pular     Baixo: agachar     Z: socar",
        "Esc: sair",
    ]

    for indice, texto in enumerate(instrucoes):
        imagem = fonte.render(texto, True, COR_TEXTO)
        tela.blit(imagem, (20, 20 + indice * 32))


# 5. Loop principal: recebe controles, atualiza e desenha o jogo.
executando = True

while executando:
    # Limita o jogo a 60 quadros por segundo.
    relogio.tick(FPS)

    # Eventos são ações pontuais, como apertar uma tecla ou fechar a janela.
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            executando = False

        elif evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_ESCAPE:
                executando = False

            # O pulo começa no instante em que a tecla é pressionada.
            elif evento.key == pygame.K_SPACE and no_chao:
                velocidade_y = forca_pulo
                no_chao = False

            # O soco inicia um contador para ficar visível por alguns quadros.
            elif evento.key in TECLAS_POR_SOCO:
                TEMPO_SOCO = DURACAO_SOCO

    # get_pressed verifica teclas que continuam sendo seguradas.
    teclas = pygame.key.get_pressed()
    agachado = teclas[pygame.K_DOWN] and no_chao

    # Muda a altura do retângulo, preservando a posição dos pés.
    altura_nova = ALTURA_AGACHADO if agachado else ALTURA_EM_PE
    base_do_jogador = player.bottom
    player.height = altura_nova
    player.bottom = base_do_jogador

    # Movimento horizontal e direção para a qual o personagem olha.
    velocidade_x = 0
    if teclas[pygame.K_LEFT]:
        velocidade_x = -velocidade_andar
        olhando_para = -1
    if teclas[pygame.K_RIGHT]:
        velocidade_x = velocidade_andar
        olhando_para = 1

    # Agachado, o jogador anda mais devagar.
    if agachado:
        velocidade_x *= 0.45

    player.x += int(velocidade_x)

    # Impede que o jogador saia pelas laterais da janela.
    player.left = max(player.left, 0)
    player.right = min(player.right, LARGURA)

    # Gravidade: aumenta a velocidade para baixo enquanto está no ar.
    if not no_chao:
        velocidade_y += gravidade
        player.y += int(velocidade_y)

    # O chão interrompe a queda e mantém o jogador apoiado.
    if player.bottom >= CHAO_Y:
        player.bottom = CHAO_Y
        velocidade_y = 0
        no_chao = True

    # O contador termina o soco automaticamente.
    if TEMPO_SOCO > 0:
        TEMPO_SOCO -= 1

    # Desenho do quadro atual.
    desenhar_cenario()
    desenhar_jogador()
    pygame.display.flip()


# 6. Encerra o Pygame quando o jogador fecha o protótipo.
pygame.quit()
