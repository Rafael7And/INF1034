import os
import pygame
from pygame.locals import QUIT, KEYDOWN
from config import LARGURA, ALTURA   # tamanho da tela (arquivo config.py)
import cenarios                      # desenhos das cidades (arquivo cenarios.py)

pygame.init()  # ativa o som e o vídeo do pygame

# ===================== 1) JANELA =====================
tela = pygame.display.set_mode((LARGURA, ALTURA))   # largura x altura em pixels
pygame.display.set_caption("A FUGA")                # título da janela
relogio = pygame.time.Clock()                       # controla a velocidade do jogo (FPS)
fonte = pygame.font.Font(None, 28)                  # letra normal
fonte_grande = pygame.font.Font(None, 72)           # letra dos títulos

# ===================== 2) CONSTANTES =====================
CHAO = cenarios.Y_CHAO  # y do chão (o y cresce para BAIXO)
VEL_ANDAR = 5           # pixels que o personagem anda por quadro
GRAVIDADE = 0.8         # quanto a velocidade vertical aumenta por quadro
FORCA_PULO = 15         # velocidade para cima no começo do pulo
LARGURA_JOGADOR = 30
ALTURA_EM_PE = 57
ALTURA_ABAIXADO = 32
DURACAO_SOCO = 22       # quadros
VIDAS_INICIAIS = 3
TEMPO_INVENCIVEL = 90   # quadros sem levar dano depois de um toque (90 = 1,5 s)
META_ACERTOS = 5        # inimigos derrotados até o chefe aparecer

# ===================== 3) IMAGENS =====================
PASTA = os.path.dirname(os.path.abspath(__file__))  # pasta onde está este arquivo

def carregar_skin(nome, altura):
    img = pygame.image.load(os.path.join(PASTA, "assets", "skins", nome)).convert_alpha()
    img = img.subsurface(img.get_bounding_rect()).copy()   # corta a margem transparente
    largura = int(img.get_width() * altura / img.get_height())
    return pygame.transform.smoothscale(img, (largura, altura))

ESCALA_HEROI = 80 / 139     # o herói em pé (139 px) vira 80 px

def carregar_heroi(nome):
    img = pygame.image.load(os.path.join(PASTA, "assets", "heroi", nome + ".png")).convert_alpha()
    tamanho = (int(img.get_width() * ESCALA_HEROI), int(img.get_height() * ESCALA_HEROI))
    return pygame.transform.smoothscale(img, tamanho)

heroi_parado = carregar_heroi("parado")
heroi_andando = [carregar_heroi(f"andar_{i}") for i in range(1, 7)]
heroi_pulando = carregar_heroi("pular")
heroi_agachado = carregar_heroi("agachar")
heroi_soco = [carregar_heroi(f"soco_{i}") for i in range(1, 5)]   # 4 quadros do soco

# ===================== 4) INIMIGOS =====================
# cada tipo tem sua imagem e sua velocidade
TIPOS = {
    "burocrata":   {"img": carregar_skin("mob_burocrata.png", 68),   "vel": 2},
    "sapo":        {"img": carregar_skin("mob_sapo_toga.png", 70),   "vel": 3},
    "panfleteiro": {"img": carregar_skin("mob_panfleteiro.png", 68), "vel": 3},
    "cartazista":  {"img": carregar_skin("mob_cartazista.png", 100), "vel": 2},
}

# ===================== 4.1) FASES E CHEFES =====================
# Para criar outra fase, basta acrescentar um dicionário nesta lista.
FASES = [
    {"nome": "Fase 1 - Calçadão de Copacabana", "tema": "copacabana",
     "chao": (214, 184, 120), "inimigos": ["burocrata", "sapo"],
     "chefe": "GENERAL RACHADINHA", "img": carregar_skin("boss_megafone.png", 124),
     "vida": 6, "tiro": "BLÁ!",
     "falas": ["ATENÇÃO, POVO!", "EU FALO MAIS ALTO!", "ISSO É UM ABSURDO!"]},
    {"nome": "Fase 2 - São Paulo", "tema": "saopaulo",
     "chao": (110, 110, 115), "inimigos": ["panfleteiro", "burocrata"],
     "chefe": "Fiscal do Pedágio", "img": carregar_skin("boss_fiscal.png", 124),
     "vida": 8, "tiro": "TAXA!",
     "falas": ["Cadê o comprovante?", "Taxa extra!", "Volte amanhã."]},
    {"nome": "Fase 3 - Curitiba e a Fronteira", "tema": "curitiba",
     "chao": (95, 120, 85), "inimigos": ["sapo", "cartazista"],
     "chefe": "Juiz da Toga CABEÇA DE OVO", "img": carregar_skin("boss_juiz.png", 124),
     "vida": 10, "tiro": "FAKE!",
     "falas": ["FAKE NEWS!", "ESTADO DEMOCRÁTICO!", "JURISDIQUÊS!"]},
]

def criar_inimigo(tipo, x_inicial):
    rect = TIPOS[tipo]["img"].get_rect(midbottom=(x_inicial, CHAO))
    return {"tipo": tipo, "rect": rect, "dir": -1,
            "min": x_inicial - 120, "max": x_inicial + 120}

# ===================== 5) ESTADO DO JOGO =====================
def nova_fase(numero):
    """Coloca o personagem e os inimigos no começo da fase escolhida."""
    global fase, x, pe, vel_y, no_chao, abaixado, direcao, soco_tempo, anim_andar
    global vidas, invencivel, pontos, inimigos, chefe, tiros, tempo
    fase = numero
    x = 100               # posição horizontal (lado esquerdo do personagem)
    pe = CHAO             # posição vertical dos PÉS (facilita agachar)
    vel_y = 0             # negativo = subindo, positivo = descendo
    no_chao = True
    abaixado = False
    direcao = 1           # 1 = direita, -1 = esquerda
    soco_tempo = 0        # quadros que faltam para o soco acabar
    anim_andar = 0        # contador dos quadros da caminhada
    vidas = VIDAS_INICIAIS
    invencivel = 0        # quadros de proteção que faltam
    pontos = 0
    tempo = 0             # conta os quadros da fase
    chefe = None          # None = o chefe ainda não apareceu
    tiros = []            # palavras que o chefe atira
    primeiro, segundo = FASES[fase]["inimigos"]
    inimigos = [criar_inimigo(primeiro, 500), criar_inimigo(segundo, 750)]

def criar_chefe():
    dados = FASES[fase]
    return {"rect": dados["img"].get_rect(midbottom=(850, CHAO)), "vida": dados["vida"],
            "piscar": 0, "timer": 0, "fala": dados["falas"][0]}

def atualizar_chefe(jogador):
    """O chefe segue o jogador, fala e atira uma palavra a cada 2 segundos."""
    chefe["timer"] += 1
    if chefe["piscar"] > 0:
        chefe["piscar"] -= 1
    distancia = jogador.centerx - chefe["rect"].centerx
    lado = 1 if distancia > 0 else -1
    if abs(distancia) > 150:              # chega perto, mas não gruda
        chefe["rect"].x += lado
    if chefe["timer"] % 120 == 0:         # % = resto da divisão
        falas = FASES[fase]["falas"]
        chefe["fala"] = falas[(chefe["timer"] // 120) % len(falas)]
        rect = pygame.Rect(chefe["rect"].centerx, CHAO - 30, 62, 24)
        tiros.append({"rect": rect, "vel": 6 * lado})

# ===================== 6) FUNÇÕES DE DESENHO =====================
def escrever(texto, y, fonte_usada=fonte, cor=(255, 255, 255)):
    """Escreve um texto centralizado, com sombra preta para dar leitura."""
    for desloc, c in ((2, (0, 0, 0)), (0, cor)):
        img = fonte_usada.render(texto, True, c)
        tela.blit(img, img.get_rect(center=(LARGURA // 2 + desloc, y + desloc)))

def desenhar_cenario():
    cenarios.FUNDOS[FASES[fase]["tema"]](tela, 0)      # fundo da cidade (0 = sem câmera)
    pygame.draw.rect(tela, FASES[fase]["chao"], (0, CHAO, LARGURA, ALTURA - CHAO))   # chão

def desenhar_jogador(jogador, andando):
    global anim_andar
    # escolhe a imagem: soco > agachado > pulando > andando > parado
    if soco_tempo > 0:
        progresso = (DURACAO_SOCO - soco_tempo) / DURACAO_SOCO    # de 0 a 1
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
        img = pygame.transform.flip(img, True, False)   # espelha para a esquerda

    if invencivel % 10 >= 5:    # pisca: 5 quadros aparece, 5 some
        return

    pos = img.get_rect(midbottom=(jogador.centerx, jogador.bottom))
    if soco_tempo > 0:          # fixa o corpo para só o braço esticar
        if direcao == 1:
            pos.left = jogador.centerx - 20
        else:
            pos.right = jogador.centerx + 20
    tela.blit(img, pos)

# ===================== 7) LOOP PRINCIPAL =====================
nova_fase(0)
estado = "titulo"     # "titulo", "jogando", "pausa", "passou", "venceu" ou "perdeu"
rodando = True
while rodando:

    # ---------- 7.1) EVENTOS: acontecem uma vez por aperto ----------
    for evento in pygame.event.get():
        if evento.type == QUIT:
            rodando = False

        if evento.type == KEYDOWN:
            if evento.key == pygame.K_ESCAPE:
                rodando = False
            elif estado == "titulo" and evento.key == pygame.K_RETURN:
                estado = "jogando"
            elif estado == "passou" and evento.key == pygame.K_RETURN:
                nova_fase(fase + 1)
                estado = "jogando"
            elif estado == "perdeu" and evento.key == pygame.K_r:
                nova_fase(fase)          # repete a fase em que perdeu
                estado = "jogando"
            elif estado == "venceu" and evento.key == pygame.K_r:
                nova_fase(0)             # começa tudo de novo
                estado = "jogando"
            elif evento.key == pygame.K_p and estado in ("jogando", "pausa"):
                estado = "pausa" if estado == "jogando" else "jogando"
            elif estado == "jogando":
                if evento.key == pygame.K_SPACE and no_chao and not abaixado:
                    vel_y = -FORCA_PULO          # negativo = vai para cima
                if evento.key == pygame.K_z and soco_tempo == 0:
                    soco_tempo = DURACAO_SOCO    # um soco por vez

    teclas = pygame.key.get_pressed()   # teclas que estão SEGURADAS
    andando = False

    # ---------- 7.2) ATUALIZAÇÃO: só quando está jogando ----------
    if estado == "jogando":
        abaixado = teclas[pygame.K_DOWN] and no_chao

        if not abaixado:                 # não anda agachado
            if teclas[pygame.K_LEFT]:
                x -= VEL_ANDAR
                direcao = -1
                andando = True
            if teclas[pygame.K_RIGHT]:
                x += VEL_ANDAR
                direcao = 1
                andando = True

        x = max(0, min(x, LARGURA - LARGURA_JOGADOR))   # não sai da tela

        vel_y += GRAVIDADE               # gravidade
        pe += vel_y
        no_chao = pe >= CHAO             # chegou no chão?
        if no_chao:
            pe = CHAO
            vel_y = 0

    altura = ALTURA_ABAIXADO if abaixado else ALTURA_EM_PE
    jogador = pygame.Rect(x, pe - altura, LARGURA_JOGADOR, altura)   # área de colisão

    if estado == "jogando":
        # inimigos andam e viram nas pontas
        for inimigo in inimigos:
            inimigo["rect"].x += TIPOS[inimigo["tipo"]]["vel"] * inimigo["dir"]
            if inimigo["rect"].centerx < inimigo["min"]:
                inimigo["dir"] = 1
            elif inimigo["rect"].centerx > inimigo["max"]:
                inimigo["dir"] = -1

        # SOCO: um retângulo na frente do personagem
        if soco_tempo > 0:
            soco_tempo -= 1
            esquerda = jogador.right if direcao == 1 else jogador.left - 26
            punho = pygame.Rect(esquerda, jogador.top + 12, 26, 14)
            for inimigo in inimigos[:]:          # [:] = cópia, para poder remover
                if punho.colliderect(inimigo["rect"]):
                    pontos += 1
                    if pontos >= META_ACERTOS:   # meta batida: some o inimigo
                        inimigos.remove(inimigo)
                    else:                        # volta do lado oposto ao do jogador
                        novo_x = 850 if jogador.centerx < LARGURA // 2 else 110
                        inimigo.update(criar_inimigo(inimigo["tipo"], novo_x))
            if chefe and chefe["piscar"] == 0 and punho.colliderect(chefe["rect"]):
                chefe["vida"] -= 1
                chefe["piscar"] = 30             # 30 > 22: um soco conta uma vez só

        # CHEFE: aparece quando a meta é batida e não há mais inimigos
        if chefe is None and pontos >= META_ACERTOS and not inimigos:
            chefe = criar_chefe()
        if chefe:
            atualizar_chefe(jogador)
        for tiro in tiros:
            tiro["rect"].x += tiro["vel"]

        # DANO: inimigo, chefe ou palavra encostou no jogador?
        perigos = [i["rect"].inflate(-30, -20) for i in inimigos]  # inflate encolhe a área
        perigos += [t["rect"] for t in tiros]
        if chefe:
            perigos.append(chefe["rect"].inflate(-30, -20))
        if invencivel > 0:
            invencivel -= 1
        elif jogador.collidelist(perigos) != -1:   # -1 = não encostou em nada
            vidas -= 1
            invencivel = TEMPO_INVENCIVEL

        tempo += 1

        # acabou?
        if vidas <= 0:
            estado = "perdeu"
        elif chefe and chefe["vida"] <= 0:
            estado = "venceu" if fase == len(FASES) - 1 else "passou"

    # ---------- 7.3) DESENHO: o que vem depois fica por cima ----------
    desenhar_cenario()

    for inimigo in inimigos:
        img = TIPOS[inimigo["tipo"]]["img"]
        if inimigo["dir"] == -1:
            img = pygame.transform.flip(img, True, False)
        tela.blit(img, inimigo["rect"])

    if chefe and chefe["vida"] > 0:
        img = FASES[fase]["img"]
        if x < chefe["rect"].centerx:            # vira para o jogador
            img = pygame.transform.flip(img, True, False)
        if chefe["piscar"] % 10 < 5:
            tela.blit(img, chefe["rect"])
        # nome, barra de vida e fala
        escrever(FASES[fase]["chefe"], 24)
        pygame.draw.rect(tela, (60, 0, 0), (LARGURA // 2 - 150, 40, 300, 14))
        largura_vida = 300 * chefe["vida"] // FASES[fase]["vida"]
        pygame.draw.rect(tela, (220, 40, 40), (LARGURA // 2 - 150, 40, largura_vida, 14))
        balao = fonte.render(chefe["fala"], True, (0, 0, 0), (255, 255, 255))
        pos = balao.get_rect(midbottom=(chefe["rect"].centerx, chefe["rect"].top - 6))
        tela.blit(balao, pos.clamp(tela.get_rect()))    # clamp: não sai da tela

    for tiro in tiros:
        pygame.draw.rect(tela, (255, 230, 120), tiro["rect"])
        palavra = fonte.render(FASES[fase]["tiro"], True, (0, 0, 0))
        tela.blit(palavra, palavra.get_rect(center=tiro["rect"].center))

    desenhar_jogador(jogador, andando)

    # placar: um círculo vermelho por vida
    for i in range(vidas):
        pygame.draw.circle(tela, (220, 40, 40), (30 + i * 32, 30), 12)
    placar = f"Acertos: {min(pontos, META_ACERTOS)}/{META_ACERTOS}"
    tela.blit(fonte.render(placar, True, (255, 255, 255), (0, 0, 0)), (16, 52))

    if estado == "titulo":
        escrever("A FUGA", 110, fonte_grande, (255, 220, 60))
        escrever(f"Derrote {META_ACERTOS} inimigos e depois o chefe de cada cidade", 170)
        escrever("SETAS andar   ESPAÇO pular   BAIXO agachar   Z soco   P pausa", 205)
        escrever("ENTER para começar", 245)
    elif estado == "pausa":
        escrever("PAUSA", 170, fonte_grande)
        escrever("P para continuar", 230)
    elif estado == "passou":
        escrever("FASE CONCLUÍDA!", 170, fonte_grande, (120, 255, 120))
        escrever("ENTER para a próxima cidade", 230)
    elif estado == "venceu":
        escrever("VOCÊ ESCAPOU!", 170, fonte_grande, (120, 255, 120))
        escrever("R = jogar de novo   ESC = sair", 230)
    elif estado == "perdeu":
        escrever("FOI PRESO!", 170, fonte_grande, (255, 90, 90))
        escrever("R = tentar esta fase   ESC = sair", 230)
    elif tempo < 150:
        escrever(FASES[fase]["nome"], 120)    # nome da fase por 2,5 s

    pygame.display.flip()   # mostra na tela tudo o que foi desenhado
    relogio.tick(60)        # no máximo 60 quadros por segundo

pygame.quit()
