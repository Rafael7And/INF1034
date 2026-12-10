import os
import pygame
from pygame.locals import QUIT, KEYDOWN

pygame.init()                                         # ativa o som e o vídeo do pygame

# XXXXXXXXXXXXXXXXXXXXXXXXXX 1) JANELA XXXXXXXXXXXXXXXXXXXXXXXXXXXX
LARGURA, ALTURA = 800, 600                          # tamanho da tela
tela = pygame.display.set_mode((LARGURA, ALTURA))     # largura x altura em pixels
pygame.display.set_caption("A FUGA HIPOTETICA")       # título da tela do jogo
relogio = pygame.time.Clock()                         # controla a velocidade do jogo (FPS)
fonte = pygame.font.Font(None, 28)                    # fonte da letra
fonte_grande = pygame.font.Font(None, 72)           # letra dos títulos

# XXXXXXXXXXXXXXXXXXXXXXXXXX 2) CONSTANTES XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
CHAO = 432           # y (altura na tela) onde fica o chão; o y cresce para BAIXO
VEL_ANDAR = 5                    # pixels que o personagem anda por quadro
GRAVIDADE = 0.8                # quanto a velocidade vertical aumenta por quadro
FORCA_PULO = 15             # velocidade para cima no começo do pulo
LARGURA_JOGADOR = 30
ALTURA_EM_PE = 57
ALTURA_ABAIXADO = 32
DURACAO_SOCO = 22       # quadros
VIDAS_INICIAIS = 3
TEMPO_INVENCIVEL = 90   # quadros sem levar dano depois de um toque (90 = 1,5 s)
LARGURA_MAPA = 3600     # o mapa é bem maior que a tela
TIROS_LASER = 10        # tiros que cada arma laser dá
VEL_LASER = 12

# onde ficam os inimigos e as caixas (posição x no mapa)
POS_INIMIGOS = [600, 1000, 1400, 1750, 2150, 2500, 2850]
# Em cada fase: 1 vida e 2 lasers; as outras caixas são vazias
# MONTE O SEU MAPA: uma caixa por linha -> (posição x, altura do chão, o que tem dentro)
#   posição x: de 0 a 3550     altura: 0 = no chão, 100 = flutuando
#   dentro: "vida", "laser" ou "nada"
CAIXAS_MAPA = [
    (300, 0, "laser"),
    (850, 0, "nada"),
    (1200, 0, "nada"),
    (1200, 48, "nada"),
    (1200, 96, "nada"),
    (1600, 0, "nada"),
    (1600, 48, "nada"),
    (2000, 0, "vida"),
    (2350, 0, "nada"),
    (2350, 48, "nada"),
    (2350, 96, "nada"),
    (2700, 0, "laser"),
    (3000, 0, "nada"),
    (3000, 48, "nada"),
]

# XXXXXXXXXXXXXXXXXXXXXXXXX IMAGENS XXXXXXXXXXXXXXXXXXXXXXXXXXX
PASTA = os.path.dirname(os.path.abspath(__file__))  # pasta onde está este arquivo

def carregar_skin(nome, altura):
    img = pygame.image.load(os.path.join(PASTA, "assets", "skins", nome)).convert_alpha()
    # corta a margem; min_alpha=128 ignora a sobra quase transparente embaixo dos pés
    img = img.subsurface(img.get_bounding_rect(min_alpha=128)).copy()
    largura = int(img.get_width() * altura / img.get_height())
    return pygame.transform.smoothscale(img, (largura, altura))

ESCALA_HEROI = 80 / 139     # o herói em pé (139 px) vira 80 px

def carregar_heroi(nome):
    img = pygame.image.load(os.path.join(PASTA, "assets", "heroi", nome + ".png")).convert_alpha()
    tamanho = (int(img.get_width() * ESCALA_HEROI), int(img.get_height() * ESCALA_HEROI))
    return pygame.transform.smoothscale(img, tamanho)

# as imagens olham para a DIREITA; para olhar para a esquerda é só espelhar
heroi_parado = carregar_heroi("parado")
heroi_andando = [carregar_heroi(f"andar_{i}") for i in range(1, 7)]
heroi_pulando = carregar_heroi("pular")
heroi_agachado = carregar_heroi("agachar")
heroi_soco = [carregar_heroi(f"soco_{i}") for i in range(1, 5)]   # 4 quadros do soco

# caixa e itens: cada arquivo tem várias figuras juntas (sprite sheet); recorto só a que quero
def recortar(arquivo, area, largura, altura):
    folha = pygame.image.load(os.path.join(PASTA, "assets", arquivo)).convert_alpha()
    pedaco = folha.subsurface(area)                          # area = (x, y, largura, altura)
    pedaco = pedaco.subsurface(pedaco.get_bounding_rect(min_alpha=128))   # tira a margem
    return pygame.transform.smoothscale(pedaco, (largura, altura))

FOLHA_CAIXA = "Sprite Sheet de Caixas de Madeira Destrutíveis.png"
FOLHA_ICONES = "Ícones Pixelados_ Vida, Trabalho e Laser.png"
skin_caixa = recortar(FOLHA_CAIXA, (79, 261, 365, 387), 48, 48)
ICONES = {"vida":  recortar(FOLHA_ICONES, (0, 0, 700, 724), 40, 40),
          "laser": recortar(FOLHA_ICONES, (1400, 0, 772, 724), 44, 40)}

# XXXXXXXXXXXXXXXXXXXXXXXXX INIMIGO XXXXXXXXXXXXXXXXXXXXXXXXXXX
# cada tipo tem sua imagem e sua velocidade
TIPOS = {
    "burocrata":   {"img": carregar_skin("mob_burocrata.png", 95),   "vel": 2},
    "sapo":        {"img": carregar_skin("mob_sapo_toga.png", 80),   "vel": 1},
    "panfleteiro": {"img": carregar_skin("mob_panfleteiro.png", 95), "vel": 2},
    "cartazista":  {"img": carregar_skin("mob_cartazista.png", 100), "vel": 2},
}

# XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX4.1) FASES E CHEFES XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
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
    {"nome": "Fase 3 - Do Paraná à Argentina", "tema": "curitiba",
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
def criar_caixa(pos_x, altura_chao, conteudo):
    rect = pygame.Rect(pos_x, CHAO - 48 - altura_chao, 48, 48)
    return {"rect": rect, "tem": conteudo}

def nova_fase(numero):
    """Coloca o personagem e os inimigos no começo da fase escolhida."""
    global fase, x, pe, vel_y, no_chao, abaixado, direcao, soco_tempo, anim_andar
    global vidas, invencivel, pontos, inimigos, chefe, tiros, tempo
    global caixas, itens, lasers, municao, camera
    fase = numero
    x = 100                                           # posição horizontal (lado esquerdo do personagem)
    pe = CHAO                                         # posição vertical dos PÉS (usar os pés facilita agachar)
    vel_y = 0                                         # velocidade vertical: negativo = subindo, positivo = descendo
    no_chao = True                                    # está tocando o chão?
    abaixado = False
    direcao = 1                                       # 1 = olhando para a direita, -1 = para a esquerda
    soco_tempo = 0                                    # quadros que faltam para o soco acabar (0 = sem soco)
    anim_andar = 0                                    # contador para trocar os quadros da caminhada
    vidas = VIDAS_INICIAIS
    invencivel = 0        # quadros de proteção que faltam
    pontos = 0
    tempo = 0             # conta os quadros da fase
    chefe = None          # None = o chefe ainda não apareceu
    tiros = []            # palavras que o chefe atira
    camera = 0            # quanto o mapa já "andou" para a esquerda
    municao = 0           # tiros de laser
    lasers = []
    itens = []            # vidas e armas soltas pelas caixas
    caixas = []
    for pos_x, altura_chao, conteudo in CAIXAS_MAPA:
        caixas.append(criar_caixa(pos_x, altura_chao, conteudo))
    inimigos = []
    for i, pos_x in enumerate(POS_INIMIGOS):
        tipo = FASES[fase]["inimigos"][i % 2]      # alterna os dois tipos da fase
        inimigos.append(criar_inimigo(tipo, pos_x))

def criar_chefe():
    dados = FASES[fase]
    return {"rect": dados["img"].get_rect(midbottom=(LARGURA_MAPA - 80, CHAO)), "vida": dados["vida"],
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

# ===================== 6) CENÁRIOS =====================
# O x cresce para a DIREITA e o y cresce para BAIXO.
#   pygame.draw.rect(tela, cor, (x, y, largura, altura))
#   pygame.draw.circle(tela, cor, (x_do_centro, y_do_centro), raio)
#   pygame.draw.polygon(tela, cor, [ponto1, ponto2, ponto3])

# ---------- COPACABANA ----------
def copacabana(tela, camera):
    tela.fill((120, 190, 240))                                      # céu
    pygame.draw.circle(tela, (255, 230, 90), (700, 90), 45)         # sol

    # morros: longe, por isso andam devagar (camera // 5)
    for i in range(5):
        x = i * 400 - camera // 5
        pygame.draw.circle(tela, (70, 120, 90), (x, 340), 130)

    pygame.draw.rect(tela, (30, 110, 190), (0, 300, 960, 80))       # mar
    pygame.draw.rect(tela, (235, 215, 160), (0, 380, 960, 52))      # areia

    # guarda-sóis: perto, andam junto com o jogador (camera inteira)
    for i in range(12):
        x = i * 320 + 150 - camera
        pygame.draw.rect(tela, (120, 80, 40), (x, 370, 6, 62))      # cabo
        pygame.draw.polygon(tela, (220, 50, 50), [(x - 45, 380), (x + 3, 345), (x + 51, 380)])


# ---------- SÃO PAULO ----------
def saopaulo(tela, camera):
    tela.fill((165, 170, 180))                                      # céu cinza

    # prédios: a altura se repete em um ciclo de 4 valores
    alturas = [220, 300, 180, 260]
    for i in range(18):
        x = i * 130 - camera // 2
        altura = alturas[i % 4]
        topo = CHAO - altura
        pygame.draw.rect(tela, (90, 95, 110), (x, topo, 100, altura))
        # janelas: um for dentro do outro (linhas e colunas)
        for linha in range(topo + 15, CHAO - 20, 35):
            for coluna in range(x + 12, x + 90, 30):
                pygame.draw.rect(tela, (250, 230, 130), (coluna, linha, 15, 18))


# ---------- PARANÁ E FRONTEIRA COM A ARGENTINA ----------
FRONTEIRA = 1800    # posição x no mapa onde fica a fronteira (o meio do mapa)

def placa(tela, texto, x, y):
    fonte = pygame.font.Font(None, 34)
    img = fonte.render(texto, True, (255, 255, 255))
    caixa = img.get_rect(center=(x, y))
    pygame.draw.rect(tela, (20, 100, 50), caixa.inflate(20, 14))    # fundo verde
    tela.blit(img, caixa)

def curitiba(tela, camera):
    tela.fill((150, 185, 220))                                      # céu
    pygame.draw.rect(tela, (100, 150, 90), (0, 330, 960, 102))      # grama

    # PARANÁ: araucárias só antes da fronteira
    for x_mapa in range(60, FRONTEIRA - 150, 220):
        x = x_mapa - camera
        pygame.draw.rect(tela, (100, 70, 45), (x, 220, 14, 212))    # tronco
        pygame.draw.ellipse(tela, (30, 90, 50), (x - 53, 210, 120, 30))
        pygame.draw.ellipse(tela, (30, 90, 50), (x - 38, 188, 90, 28))
        pygame.draw.ellipse(tela, (30, 90, 50), (x - 23, 168, 60, 26))

    # BRASIL: bandeiras antes da fronteira, entre as árvores
    for x_mapa in range(150, FRONTEIRA - 200, 440):
        x = x_mapa - camera
        pygame.draw.rect(tela, (90, 90, 90), (x, 270, 6, 162))           # mastro
        pygame.draw.rect(tela, (0, 150, 60), (x + 6, 270, 90, 60))       # fundo verde
        pygame.draw.polygon(tela, (255, 215, 0),                         # losango amarelo
                            [(x + 14, 300), (x + 51, 276), (x + 88, 300), (x + 51, 324)])
        pygame.draw.circle(tela, (0, 40, 120), (x + 51, 300), 13)        # círculo azul

    # FRONTEIRA: rio e ponte
    x = int(FRONTEIRA - camera)
    pygame.draw.rect(tela, (40, 110, 180), (x - 120, 330, 240, 102))     # rio
    pygame.draw.rect(tela, (130, 130, 130), (x - 140, 405, 280, 27))     # ponte
    for poste in range(x - 140, x + 141, 40):
        pygame.draw.rect(tela, (80, 80, 80), (poste, 380, 6, 25))        # grade
    pygame.draw.rect(tela, (80, 80, 80), (x - 140, 378, 286, 6))
    placa(tela, "PARANÁ  |  ARGENTINA", x, 180)

    # ARGENTINA: bandeiras depois da fronteira
    for x_mapa in range(FRONTEIRA + 300, 3600, 450):
        x = x_mapa - camera
        pygame.draw.rect(tela, (90, 90, 90), (x, 200, 6, 232))           # mastro
        pygame.draw.rect(tela, (110, 180, 230), (x + 6, 200, 90, 20))    # faixa azul
        pygame.draw.rect(tela, (255, 255, 255), (x + 6, 220, 90, 20))    # faixa branca
        pygame.draw.rect(tela, (110, 180, 230), (x + 6, 240, 90, 20))    # faixa azul
        pygame.draw.circle(tela, (250, 190, 40), (x + 51, 230), 8)       # sol


# liga o nome do tema (usado em FASES) à função que desenha
FUNDOS = {
    "copacabana": copacabana,
    "saopaulo": saopaulo,
    "curitiba": curitiba,
}

# ===================== 6.1) FUNÇÕES DE DESENHO =====================
def escrever(texto, y, fonte_usada=fonte, cor=(255, 255, 255)):
    """Escreve um texto centralizado, com sombra preta para dar leitura."""
    for desloc, c in ((2, (0, 0, 0)), (0, cor)):
        img = fonte_usada.render(texto, True, c)
        tela.blit(img, img.get_rect(center=(LARGURA // 2 + desloc, y + desloc)))

def desenhar_cenario():
    FUNDOS[FASES[fase]["tema"]](tela, camera)   # o fundo anda junto com a câmera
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

def quebrar(caixa):
    """A caixa some e, se tinha algo dentro, deixa o item no lugar dela."""
    caixas.remove(caixa)
    if caixa["tem"] != "nada":
        itens.append({"rect": pygame.Rect(caixa["rect"].x + 8, caixa["rect"].y + 16, 32, 32),
                      "tipo": caixa["tem"]})

def desenhar_caixas_e_itens():
    for caixa in caixas:
        # posição no mapa -> posição na tela
        tela.blit(skin_caixa, caixa["rect"].move(-camera, 0))
    for item in itens:
        r = item["rect"].move(-camera, 0)
        img = ICONES[item["tipo"]]
        tela.blit(img, img.get_rect(midbottom=r.midbottom))

# ===================== 7) LOOP PRINCIPAL =====================
nova_fase(0)
estado = "titulo"     # "titulo", "jogando", "pausa", "passou", "venceu" ou "perdeu"
rodando = True
while rodando:

    # ---------- 7.1) EVENTOS: acontecem uma vez por aperto ----------
    for evento in pygame.event.get():
        if evento.type == QUIT:                       # fechar a janela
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
                # faz o personagem pular, só se estiver no chão e em pé
                if evento.key == pygame.K_SPACE and no_chao and not abaixado:
                    vel_y = -FORCA_PULO          # negativo = vai para cima
                # apenas um soco por vez, até acabar
                if evento.key == pygame.K_z and soco_tempo == 0:
                    soco_tempo = DURACAO_SOCO
                if evento.key == pygame.K_x and municao > 0:
                    municao -= 1
                    altura_tiro = pe - (ALTURA_ABAIXADO if abaixado else ALTURA_EM_PE) + 14
                    lasers.append({"rect": pygame.Rect(x, altura_tiro, 30, 6),
                                   "vel": VEL_LASER * direcao})

    teclas = pygame.key.get_pressed()                 # retorna uma lista de todas as teclas (as SEGURADAS)
    andando = False

    # ---------- 7.2) ATUALIZAÇÃO: só quando está jogando ----------
    if estado == "jogando":
        # agachar
        abaixado = teclas[pygame.K_DOWN] and no_chao

        if not abaixado:                              # NÃO andar agachado
            if teclas[pygame.K_LEFT]:
                x -= VEL_ANDAR
                direcao = -1
                andando = True
            if teclas[pygame.K_RIGHT]:
                x += VEL_ANDAR
                direcao = 1
                andando = True

        # não sair do mapa, senão vai embora
        x = max(0, min(x, LARGURA_MAPA - LARGURA_JOGADOR))
        # CAIXA DE LADO: se os pés estão abaixo do topo, ela bloqueia a passagem
        altura_atual = ALTURA_ABAIXADO if abaixado else ALTURA_EM_PE
        for caixa in caixas:
            r = caixa["rect"]
            mesma_altura = pe > r.top and pe - altura_atual < r.bottom
            if x + LARGURA_JOGADOR > r.left and x < r.right and mesma_altura:
                if x + LARGURA_JOGADOR // 2 < r.centerx:
                    x = r.left - LARGURA_JOGADOR      # veio pela esquerda
                else:
                    x = r.right                       # veio pela direita

        # a câmera segue o jogador, sem passar das pontas do mapa
        camera = max(0, min(x - LARGURA // 2, LARGURA_MAPA - LARGURA))

        pe_antes = pe
        vel_y += GRAVIDADE                            # gravidade: faz descer a cada quadro
        pe += vel_y
        no_chao = pe >= CHAO                          # passou do chão?
        if no_chao:
            pe = CHAO                                 # volta pro chão
            vel_y = 0                                 # para de cair

        # CAIXA POR CIMA: estava acima do topo e agora passou dele = pousou
        for caixa in caixas:
            r = caixa["rect"]
            em_cima = x + LARGURA_JOGADOR > r.left and x < r.right
            if em_cima and pe_antes <= r.top and pe >= r.top:
                pe = r.top
                vel_y = 0
                no_chao = True
            # CAIXA POR BAIXO: bateu a cabeça
            elif em_cima and pe_antes - altura_atual >= r.bottom and pe - altura_atual < r.bottom:
                pe = r.bottom + altura_atual
                vel_y = 0

    altura = ALTURA_ABAIXADO if abaixado else ALTURA_EM_PE
    # retângulo do jogador (área do personagem para colisão): x, y, largura, altura
    jogador = pygame.Rect(x, pe - altura, LARGURA_JOGADOR, altura)   # área de colisão

    if estado == "jogando":
        # inimigos andam de um lado para o outro e viram nas pontas
        for inimigo in inimigos:
            inimigo["rect"].x += TIPOS[inimigo["tipo"]]["vel"] * inimigo["dir"]
            for caixa in caixas:                 # inimigo bate na caixa e volta
                if inimigo["rect"].colliderect(caixa["rect"]):
                    if inimigo["rect"].centerx < caixa["rect"].centerx:
                        inimigo["dir"] = -1
                    else:
                        inimigo["dir"] = 1
            if inimigo["rect"].centerx < inimigo["min"]:
                inimigo["dir"] = 1
            elif inimigo["rect"].centerx > inimigo["max"]:
                inimigo["dir"] = -1

        # SOCO: um retângulo na frente do personagem
        if soco_tempo > 0:
            soco_tempo -= 1                           # a cada quadro, diminui o tempo do soco
            esquerda = jogador.right if direcao == 1 else jogador.left - 26
            punho = pygame.Rect(esquerda, jogador.top + 12, 26, 14)
            # COLISÃO: o punho encostou em algum inimigo?
            for inimigo in inimigos[:]:          # [:] = cópia, para poder remover
                if punho.colliderect(inimigo["rect"]):
                    inimigos.remove(inimigo)
                    pontos += 1
            for caixa in caixas[:]:
                if punho.colliderect(caixa["rect"]):
                    quebrar(caixa)
            if chefe and chefe["piscar"] == 0 and punho.colliderect(chefe["rect"]):
                chefe["vida"] -= 1
                chefe["piscar"] = 30             # 30 > 22: um soco conta uma vez só

        # LASER: voa para o lado e some no primeiro alvo
        for laser in lasers[:]:
            laser["rect"].x += laser["vel"]
            acertou = False
            for inimigo in inimigos[:]:
                if not acertou and laser["rect"].colliderect(inimigo["rect"]):
                    inimigos.remove(inimigo)
                    pontos += 1
                    acertou = True
            for caixa in caixas[:]:
                if not acertou and laser["rect"].colliderect(caixa["rect"]):
                    quebrar(caixa)
                    acertou = True
            if not acertou and chefe and laser["rect"].colliderect(chefe["rect"]):
                if chefe["piscar"] == 0:
                    chefe["vida"] -= 1
                    chefe["piscar"] = 10
                acertou = True
            # saiu da tela ou acertou algo
            if acertou or abs(laser["rect"].x - x) > LARGURA:
                lasers.remove(laser)

        # ITENS: pega encostando
        for item in itens[:]:
            if jogador.colliderect(item["rect"]):
                if item["tipo"] == "laser":
                    municao += TIROS_LASER
                    itens.remove(item)
                elif vidas < VIDAS_INICIAIS:     # vida cheia: o item fica guardado ali
                    vidas += 1
                    itens.remove(item)

        # CHEFE: aparece quando o jogador chega no fim do mapa
        if chefe is None and x > LARGURA_MAPA - LARGURA:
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
        tela.blit(img, inimigo["rect"].move(-camera, 0))

    desenhar_caixas_e_itens()
    for laser in lasers:
        pygame.draw.rect(tela, (0, 220, 255), laser["rect"].move(-camera, 0))

    if chefe and chefe["vida"] > 0:
        img = FASES[fase]["img"]
        if x < chefe["rect"].centerx:            # vira para o jogador
            img = pygame.transform.flip(img, True, False)
        if chefe["piscar"] % 10 < 5:
            tela.blit(img, chefe["rect"].move(-camera, 0))
        # nome, barra de vida e fala
        escrever(FASES[fase]["chefe"], 24)
        pygame.draw.rect(tela, (60, 0, 0), (LARGURA // 2 - 150, 40, 300, 14))
        largura_vida = 300 * chefe["vida"] // FASES[fase]["vida"]
        pygame.draw.rect(tela, (220, 40, 40), (LARGURA // 2 - 150, 40, largura_vida, 14))
        balao = fonte.render(chefe["fala"], True, (0, 0, 0), (255, 255, 255))
        pos = balao.get_rect(midbottom=(chefe["rect"].centerx - camera, chefe["rect"].top - 6))
        tela.blit(balao, pos.clamp(tela.get_rect()))    # clamp: não sai da tela

    for tiro in tiros:
        na_tela = tiro["rect"].move(-camera, 0)
        pygame.draw.rect(tela, (255, 230, 120), na_tela)
        palavra = fonte.render(FASES[fase]["tiro"], True, (0, 0, 0))
        tela.blit(palavra, palavra.get_rect(center=na_tela.center))

    desenhar_jogador(jogador.move(-camera, 0), andando)

    # textos na tela, em cima do jogo; um círculo vermelho por vida
    for i in range(vidas):
        pygame.draw.circle(tela, (220, 40, 40), (30 + i * 32, 30), 12)
    caminho = 100 * x // (LARGURA_MAPA - LARGURA_JOGADOR)      # % do mapa andado
    placar = f"Derrotados: {pontos}   Laser: {municao}   Caminho: {int(caminho)}%"
    tela.blit(fonte.render(placar, True, (255, 255, 255), (0, 0, 0)), (16, 52))

    if estado == "titulo":
        escrever("A FUGA", 110, fonte_grande, (255, 220, 60))
        escrever("Siga para a direita, quebre caixas e vença o chefe de cada cidade", 170)
        escrever("SETAS andar   ESPAÇO pular   BAIXO agachar   Z soco   X laser   P pausa", 205)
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

    pygame.display.flip()                             # mostra na tela tudo o que foi desenhado
    relogio.tick(60)                                  # para ficar em 60 FPS

pygame.quit()
