"""
A FUGA - movimentos básicos do personagem (semana 2)

Contoles do jogo
 ← →      andar
 ESPAÇO   pular
 (seta para baixo)   agachar
 Z        soco
 ESC      sair
"""
import pygame

pygame.init()

# 1) JANELA
# -----------------------------------------------------------
LARGURA, ALTURA = 800, 600
tela = pygame.display.set_mode((LARGURA, ALTURA))   # largura x altura em pixels
pygame.display.set_caption("A FUGA") #titulo da tela ou jogo
relogio = pygame.time.Clock()                       # controla a velocidade do jogo (FPS)
fonte = pygame.font.Font(None, 28) #fonte do jogo

# ------------------------------------------------------------
# 2) CONSTANTES (números que você pode mudar para ajustar o jogo)
# ------------------------------------------------------------
CHAO = 522    # y (altura na tela) onde fica o chão
VEL_ANDAR = 4    # pixels que o personagem anda por quadro
GRAVIDADE = 0.5  # cair aumenta por quadro
FORCA_PULO = 17       # velocidade para cima no começo do pulo
LARGURA_JOGADOR = 22
ALTURA_EM_PE = 51
ALTURA_ABAIXADO = 22
DURACAO_SOCO = 22     # 22 quadros = 0,22 s

# ------------------------------------------------------------
# 3) VARIÁVEIS DO JOGO (o "estado" do personagem)
# ------------------------------------------------------------
x = 22            # posição inicial 
pe = CHAO             # posição vertical dos PÉS (usar os pés facilita agachar)
vel_y = 0             # velocidade vertical: negativo = subindo, positivo = descendo
no_chao = True        # está tocando o chão?
abaixado = False
direcao = 1           # 1 = olhando para a direita, -1 = para a esquerda
soco_tempo = 0        # quadros que faltam para o soco acabar (0 = sem soco)
soco_acertou = False  # o soco atual já acertou o alvo? (evita contar duas vezes)

# alvo de treino para ver o soco funcionando
alvo = pygame.Rect(600, CHAO - 60, 40, 60)
alvo_piscar = 0
pontos = 0

# ------------------------------------------------------------
# 4) LOOP PRINCIPAL: repete 60 vezes por segundo
# ------------------------------------------------------------
rodando = True
while rodando:
    # ---------- A) EVENTOS: coisas que acontecem UMA vez (apertou a tecla) ----------
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:                  # clicou no X da janela
            rodando = False

        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_ESCAPE:
                rodando = False

            # PULAR: só se estiver no chão e em pé
            if evento.key == pygame.K_SPACE and no_chao and not abaixado:
                vel_y = -FORCA_PULO                     # negativo = vai para cima

            # SOCO: só se não houver outro soco em andamento
            if evento.key == pygame.K_z and soco_tempo == 0:
                soco_tempo = DURACAO_SOCO
                soco_acertou = False

    # ---------- B) ATUALIZAR: tecla SEGURADA (get_pressed) ----------
    teclas = pygame.key.get_pressed()

    # AGACHAR: segurando ↓ e no chão
    abaixado = teclas[pygame.K_DOWN] and no_chao
    if abaixado:
        altura = ALTURA_ABAIXADO
    else:
        altura = ALTURA_EM_PE

    # ANDAR: não anda agachado
    if not abaixado:
        if teclas[pygame.K_LEFT]:
            x -= VEL_ANDAR
            direcao = -1
        if teclas[pygame.K_RIGHT]:
            x += VEL_ANDAR
            direcao = 1

    # não deixa sair da tela
    if x < 0:
        x = 0
    if x > LARGURA - LARGURA_JOGADOR:
        x = LARGURA - LARGURA_JOGADOR

    # GRAVIDADE: a cada quadro a velocidade vertical aumenta e o personagem se move
    vel_y += GRAVIDADE
    pe += vel_y
    

    # CHÃO: se os pés passaram do chão, volta para cima dele e para de cair
    if pe >= CHAO:
        pe = CHAO
        vel_y = 0
        no_chao = True
    else:
        no_chao = False

    # retângulo do personagem (a "caixa" usada para desenhar e detectar colisão)
    jogador = pygame.Rect(x, pe - altura, LARGURA_JOGADOR, altura)

    # SOCO: enquanto soco_tempo > 0, existe um punho na frente do personagem
    punho = None
    if soco_tempo > 0:
        soco_tempo -= 1
        if direcao == 1:
            punho = pygame.Rect(jogador.right, jogador.top + 12, 26, 14)
        else:
            punho = pygame.Rect(jogador.left - 26, jogador.top + 12, 26, 14)

        # COLISÃO: o punho encostou no alvo?
        if not soco_acertou and punho.colliderect(alvo):
            soco_acertou = True
            pontos += 1
            alvo_piscar = 10

    if alvo_piscar > 0:
        alvo_piscar -= 1

    # ---------- C) DESENHAR ----------
    tela.fill((120, 190, 240))                                          # céu
    pygame.draw.rect(tela, (90, 160, 80), (0, CHAO, LARGURA, ALTURA - CHAO))  # chão

    # alvo (fica vermelho quando é acertado)
    cor_alvo = (230, 60, 60) if alvo_piscar > 0 else (200, 160, 60)
    pygame.draw.rect(tela, cor_alvo, alvo)

    # personagem (um "olho" mostra para que lado ele está olhando)
    pygame.draw.rect(tela, (40, 60, 140), jogador, border_radius=6)
    olho = (jogador.centerx + 7 * direcao, jogador.top + 12)
    pygame.draw.circle(tela, (255, 255, 255), olho, 4)

    if punho is not None:
        pygame.draw.rect(tela, (255, 220, 0), punho)

    # textos na tela
    tela.blit(fonte.render(f"Acertos: {pontos}", True, (0, 0, 0)), (16, 12))
    tela.blit(fonte.render("SETAS andar   ESPAÇO pular   SETA BAIXO agachar   Z soco", True, (0, 0, 0)), (16, 40))

    pygame.display.flip()      # mostra na tela tudo o que foi desenhado
    relogio.tick(60)           # para ficar em 60 quadros por segundo(fPS)

pygame.quit()
