"""
Fuga Hipotética — plataforma 2D em Pygame

Controles:
  ← →      andar
  Espaço   pular (segurar = pulo mais alto)
  ↓        abaixar
  Z        soco (também quebra blocos 'B')
  X        atirar com a arma atual (sem arma = poder básico)
  P        pausar / continuar
  M        ligar / desligar o som
  Enter    começar (tela de título)
  R        reiniciar (game over / vitória)
  Esc      sair

Pontuação:
  inimigo derrotado 100 · arma coletada 50 · chefe 1000 · fase concluída 500
  Bandeiras de checkpoint ('!') mudam o ponto de renascimento.

Armas (itens no mapa):
  g  Arma comum      -> inimigo leva carimbo "CANCELADO" e some
  c  Lança-carteira  -> granada em arco; inimigos atingidos viram fumaça
  r  Raio            -> inimigo muda de skin e vai embora (não dá mais dano)
"""
import os
import glob
import math
import random
from collections import deque
import pygame

# ---------------- CONFIGURAÇÕES ----------------
LARGURA, ALTURA = 960, 528
TILE = 48
FPS = 60
GRAVIDADE = 0.6
VEL_MAX_QUEDA = 14
VEL_ANDAR = 4.5
FORCA_PULO = 13.5
ALTURA_SPRITE = 64
PASTA = os.path.dirname(os.path.abspath(__file__))
SKINS_VISUAIS = {}
ANIMACOES_VISUAIS = {}

# munição ao pegar cada arma / recarga entre tiros (frames)
ARMAS = {
    "poder":    {"nome": "Poder",          "municao": None, "recarga": 30},
    "arma":     {"nome": "Arma comum",     "municao": 15,   "recarga": 12},
    "carteira": {"nome": "Lança-carteira", "municao": 5,    "recarga": 40},
    "raio":     {"nome": "Raio",           "municao": 8,    "recarga": 25},
}
DANO_CHEFE = {"soco": 1, "pisao": 1, "poder": 1, "arma": 1, "raio": 2, "carteira": 3}
PONTOS = {"inimigo": 100, "item": 50, "chefe": 1000, "fase": 500}

# Legenda do mapa:
#   '#' chão   'B' bloco quebrável   'P' início   'V' van   'K' chefe   '!' checkpoint
#   'E' burocrata   'S' sapo de toga   'F' panfleteiro   'M' cartazista
#   'g' arma comum  'c' lança-carteira  'r' raio
FASES = [
    {
        "nome": "Fase 1 - Calçadão de Copacabana",
        "tema": "copacabana",
        "chefe": "megafone",
        "cores": {"ceu": (120, 190, 240), "predios": (90, 150, 200),
                  "chao": (214, 184, 120), "bloco": (230, 130, 60)},
        "mapa": [
            "",
            "",
            "",
            "",
            "                      BBB",
            "                                       ###",
            "             BB                             r",
            "          g                      ##                         c",
            "    P              E      ##         S  !     F     M  B              K             V",
            "##############   ###########   ##################   #######################################",
            "##############   ###########   ##################   #######################################",
        ],
    },
    {
        "nome": "Fase 2 - São Paulo",
        "tema": "saopaulo",
        "chefe": "fiscal",
        "cores": {"ceu": (165, 170, 180), "predios": (120, 125, 135),
                  "chao": (110, 110, 115), "bloco": (180, 90, 70)},
        "mapa": [
            "",
            "",
            "",
            "",
            "                                      F r",
            "                                      ####                      c",
            "        g                             ####                    #####",
            "       ###                  B    #### ####             ##",
            "   P   ###            E     B    #### ####   S   !          #   M      E           F   M   ##      K        V",
            "##############   ####################################      #################   ##################################",
            "##############   ####################################      #################   ##################################",
        ],
    },
    {
        "nome": "Fase 3 - Curitiba e a Fronteira",
        "tema": "curitiba",
        "ponte_inicio": 56,   # coluna do mapa onde começa a ponte para a Argentina
        "chefe": "juiz",
        "cores": {"ceu": (150, 175, 200), "predios": (70, 110, 80),
                  "chao": (95, 120, 85), "bloco": (140, 100, 70)},
        "mapa": [
            "",
            "",
            "",
            "",
            "                ##",
            "              BB",                                 
            "         BB             ###   c",
            "        g                                                         r",
            "    P             S   E       !  F            S   E           F  M B                 K             V",
            "###########   ###########   ###########   ###########   ###############################################",
            "###########   ###########   ###########   ###########   ###############################################",
        ],
    },
]

CHEFES = {
    "megafone": {"nome": "GENERAL RACHADINHA", "vida": 12, "cor": (200, 90, 40),
                 "falas": ["ATENÇÃO, POVO!", "EU FALO MAIS ALTO!", "MICROFONE LIGADO!",
                           "ISSO É UM ABSURDO!"]},
    "fiscal":   {"nome": "Fiscal do Pedágio", "vida": 14, "cor": (230, 190, 40),
                 "falas": ["Cadê o comprovante?", "Taxa extra!", "Volte amanhã.",
                           "Carimbo em três vias!"]},
    "juiz":     {"nome": "Juiz da Toga CABEÇA DE OVO", "vida": 16, "cor": (30, 30, 40),
                 "falas": ["ATOS ANTI DEMOCATICOS!", "FAKE NEWS!", "ESTADO DEMOCRÁTICO!",
                           "JURISDISQUES!"]},
}


# ---------------- UTILITÁRIOS ----------------
def mover_com_colisao(ent, solidos):
    """Move ent (rect, vx, vy) colidindo com os sólidos. Retorna (no_chao, bateu_na_parede)."""
    bateu = False
    ent.rect.x += round(ent.vx)
    for b in solidos:
        if ent.rect.colliderect(b.rect):
            if ent.vx > 0:
                ent.rect.right = b.rect.left
            elif ent.vx < 0:
                ent.rect.left = b.rect.right
            bateu = True
    no_chao = False
    ent.rect.y += round(ent.vy)
    for b in solidos:
        if ent.rect.colliderect(b.rect):
            if ent.vy > 0:
                ent.rect.bottom = b.rect.top
                no_chao = True
            elif ent.vy < 0:
                ent.rect.top = b.rect.bottom
            ent.vy = 0
    return no_chao, bateu


# Faixas da folha de animações (x, y, largura, altura) onde ficam os bonecos de cada estado.
# Os quadros são achados automaticamente dentro de cada faixa, da esquerda para a direita.
FAIXAS_FOLHA = {
    "parado":  (12, 18, 492, 180),
    "andar":   (522, 18, 668, 180),
    "pulo":    (12, 492, 684, 196),
    "abaixar": (714, 492, 474, 196),
    "soco":    (12, 1002, 392, 188),   # usa a animação "empurrar"
}


def recortar_quadros_folha(caminho, faixas):
    """Acha cada boneco dentro das faixas da folha e recorta só ele.

    1. O fundo quadriculado claro que encosta na borda da faixa vira transparente.
    2. O que sobra é separado em pedaços (componentes conectados).
    3. Pedaços pequenos (números "01", sombras, moldura) são descartados.
    Cada quadro fica justo no boneco, então dá para alinhar todos pelos pés.
    """
    folha = pygame.image.load(caminho).convert()
    animacoes = {}
    for estado, ret in faixas.items():
        faixa = folha.subsurface(ret).copy()
        w, h = faixa.get_size()
        claro = pygame.mask.from_threshold(faixa, (220, 220, 220), (37, 37, 37))
        fundo = pygame.mask.Mask((w, h))
        borda = ([(x, 0) for x in range(w)] + [(x, h - 1) for x in range(w)] +
                 [(0, y) for y in range(h)] + [(w - 1, y) for y in range(h)])
        for p in borda:
            if claro.get_at(p) and not fundo.get_at(p):
                fundo.draw(claro.connected_component(p), (0, 0))
        fundo.invert()  # agora: 1 = boneco

        pedacos = []
        for comp in fundo.connected_components(minimum=300):
            r = comp.get_bounding_rects()[0]
            if r.h > 60 and r.w > 30:
                pedacos.append((r, comp))
        pedacos.sort(key=lambda p: p[0].x)

        faixa_alfa = faixa.convert_alpha()
        quadros = []
        for r, comp in pedacos:
            img = comp.to_surface(faixa_alfa.copy(), setsurface=faixa_alfa, unsetcolor=(0, 0, 0, 0))
            quadros.append(img.subsurface(r).copy())
        if quadros:
            animacoes[estado] = quadros
    return animacoes


def carregar_animacoes():
    """Carrega animações do projeto ou usa os quadros de exemplo existentes.

    Para adicionar animações próprias, salve PNGs transparentes em
    assets/jogador/<estado>_<n>.png (por exemplo, andar_01.png).
    Enquanto isso, usa Hero_Walk_01 e Hero_Walk_02 da pasta ``do prof``.
    """
    brutos = {}
    for estado in ("parado", "andar", "pulo", "abaixar", "soco"):
        arquivos = glob.glob(os.path.join(PASTA, "assets", "jogador", f"{estado}_*.png"))
        arquivos.sort(key=lambda a: int(os.path.splitext(a)[0].rsplit("_", 1)[1]))
        if arquivos:
            brutos[estado] = [pygame.image.load(a).convert_alpha() for a in arquivos]

    # Usa a folha de animações que está junto deste arquivo em "versao 1".
    if not brutos:
        folhas = glob.glob(os.path.join(PASTA, "WhatsApp Image*.jpeg"))
        if not folhas:
            folhas = glob.glob(os.path.join(PASTA, "versao 1", "WhatsApp Image*.jpeg"))
        if folhas:
            brutos = recortar_quadros_folha(folhas[0], FAIXAS_FOLHA)

    # Fallback para os quadros PNG antigos, se a folha não estiver disponível.
    if not brutos:
        pastas = [os.path.join(PASTA, "do prof"),
                  os.path.join(os.path.dirname(PASTA), "do prof")]
        for pasta_exemplo in pastas:
            caminhos = [os.path.join(pasta_exemplo, f"Hero_Walk_{n:02}.png") for n in (1, 2)]
            quadros = [pygame.image.load(a).convert_alpha() for a in caminhos if os.path.isfile(a)]
            if quadros:
                brutos = {"parado": [quadros[0]], "andar": quadros,
                          "pulo": [quadros[-1]], "abaixar": [quadros[0]],
                          "soco": [quadros[-1]]}
                break

    if not brutos:
        return {}
    base = brutos.get("parado", brutos.get("andar", next(iter(brutos.values()))))[0]
    for estado in ("parado", "andar", "pulo", "abaixar", "soco"):
        if estado not in brutos:
            brutos[estado] = [base]
    ref = brutos.get("parado", next(iter(brutos.values())))[0]
    fator = ALTURA_SPRITE / ref.get_height()
    return {e: [pygame.transform.scale(
                    i, (max(1, int(i.get_width() * fator)), max(1, int(i.get_height() * fator)))) for i in q]
            for e, q in brutos.items()}


def carregar_tiles():
    """Recorta e ajusta os tiles do tileset usado no exercício de plataforma."""
    caminhos = [os.path.join(PASTA, "do prof", "1", "plataform_tileset.png"),
                os.path.join(os.path.dirname(PASTA), "do prof", "1", "plataform_tileset.png")]
    caminho = next((a for a in caminhos if os.path.isfile(a)), None)
    if caminho is None:
        return {}

    folha = pygame.image.load(caminho).convert_alpha()
    tiles = {}
    recortes = {"chao": (0, 0), "subsolo": (0, 64), "bloco": (0, 128)}
    for nome, (x, y) in recortes.items():
        if x + 64 <= folha.get_width() and y + 64 <= folha.get_height():
            original = folha.subsurface((x, y, 64, 64))
            tiles[nome] = pygame.transform.scale(original, (TILE, TILE))
    return tiles


def remover_fundo_branco(frame):
    """Limpa o fundo branco conectado às bordas de uma célula de sprite."""
    largura, altura = frame.get_size()
    visitados = bytearray(largura * altura)
    fila = deque()

    def fundo(cor):
        r, g, b = cor[:3]
        return min(r, g, b) >= 220 and max(r, g, b) - min(r, g, b) <= 22

    for x in range(largura):
        fila.append((x, 0))
        fila.append((x, altura - 1))
    for y in range(altura):
        fila.append((0, y))
        fila.append((largura - 1, y))
    while fila:
        x, y = fila.popleft()
        pos = y * largura + x
        if visitados[pos] or not fundo(frame.get_at((x, y))):
            continue
        visitados[pos] = 1
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < largura and 0 <= ny < altura:
                fila.append((nx, ny))
    for pos, removido in enumerate(visitados):
        if removido:
            frame.set_at((pos % largura, pos // largura), (0, 0, 0, 0))
    return frame


def carregar_skins():
    """Carrega os sprites ilustrados e remove a margem transparente do arquivo."""
    global ANIMACOES_VISUAIS
    arquivos = {
        "burocrata": ("mob_burocrata.png", 68),
        "sapo": ("mob_sapo_toga.png", 70),
        "panfleteiro": ("mob_panfleteiro.png", 68),
        "cartazista": ("mob_cartazista.png", 106),
        "patriota": ("mob_patriota.png", 106),
        "megafone": ("boss_megafone.png", 124),
        "fiscal": ("boss_fiscal.png", 124),
        "juiz": ("boss_juiz.png", 124),
    }
    skins = {}
    ANIMACOES_VISUAIS = {}
    pasta = os.path.join(PASTA, "assets", "skins")
    for nome, (arquivo, altura) in arquivos.items():
        caminho = os.path.join(pasta, arquivo)
        if not os.path.isfile(caminho):
            continue
        imagem = pygame.image.load(caminho).convert_alpha()
        recorte = imagem.get_bounding_rect()
        if recorte.width and recorte.height:
            imagem = imagem.subsurface(recorte).copy()
        largura = max(1, round(imagem.get_width() * altura / imagem.get_height()))
        skins[nome] = pygame.transform.scale(imagem, (largura, altura))
        skins[f"{nome}_esquerda"] = pygame.transform.flip(skins[nome], True, False)

    folhas = {
        "burocrata": ("mob_burocrata_anim.png", 68),
        "sapo": ("mob_sapo_toga_anim.png", 70),
        "panfleteiro": ("mob_panfleteiro_anim.png", 68),
        "cartazista": ("mob_cartazista_anim.png", 106),
        "patriota": ("mob_patriota_anim.png", 106),
        "megafone": ("boss_megafone_anim.png", 124),
        "fiscal": ("boss_fiscal_anim.png", 124),
        "juiz": ("boss_juiz_anim.png", 124),
    }
    for nome, (arquivo, altura) in folhas.items():
        caminho = os.path.join(pasta, arquivo)
        if not os.path.isfile(caminho):
            continue
        folha = pygame.image.load(caminho).convert_alpha()
        celula_w, celula_h = folha.get_width() // 3, folha.get_height() // 2
        ciclos = {"andar": [], "ataque": []}
        for linha, acao in ((0, "andar"), (1, "ataque")):
            for coluna in range(3):
                frame = folha.subsurface((coluna * celula_w, linha * celula_h,
                                          celula_w, celula_h)).copy()
                if nome == "juiz":
                    frame = remover_fundo_branco(frame)
                recorte = frame.get_bounding_rect(8)
                if recorte.width and recorte.height:
                    frame = frame.subsurface(recorte).copy()
                largura = max(1, round(frame.get_width() * altura / frame.get_height()))
                ciclos[acao].append(pygame.transform.scale(frame, (largura, altura)))
        ciclos["andar_esquerda"] = [pygame.transform.flip(i, True, False) for i in ciclos["andar"]]
        ciclos["ataque_esquerda"] = [pygame.transform.flip(i, True, False) for i in ciclos["ataque"]]
        ANIMACOES_VISUAIS[nome] = ciclos
    return skins


def balao(tela, fonte, texto, x, y):
    """Balão de fala centralizado em x, com a base em y."""
    s = fonte.render(texto, True, (0, 0, 0))
    r = s.get_rect(midbottom=(x, y - 8)).inflate(14, 8)
    pygame.draw.rect(tela, (255, 255, 255), r, border_radius=8)
    pygame.draw.rect(tela, (0, 0, 0), r, 2, border_radius=8)
    pygame.draw.polygon(tela, (255, 255, 255), [(x - 6, r.bottom - 2), (x + 6, r.bottom - 2), (x, y)])
    tela.blit(s, s.get_rect(center=r.center))


# ---------------- ENTIDADES ----------------
class Bloco:
    def __init__(self, x, y, tipo):
        self.rect = pygame.Rect(x, y, TILE, TILE)
        self.tipo = tipo


class Item:
    CORES = {"arma": (60, 60, 60), "carteira": (30, 70, 160), "raio": (60, 220, 230)}

    def __init__(self, x, y, tipo):
        self.rect = pygame.Rect(x + 10, y + 10, 28, 28)
        self.tipo = tipo
        self.t = random.random() * 6

    def desenhar(self, tela, cam_x, fonte):
        self.t += 0.08
        r = self.rect.move(-cam_x, round(math.sin(self.t) * 4))
        pygame.draw.rect(tela, (255, 255, 255), r.inflate(6, 6), border_radius=6)
        pygame.draw.rect(tela, self.CORES[self.tipo], r, border_radius=4)
        letra = fonte.render(self.tipo[0].upper(), True, (255, 255, 255))
        tela.blit(letra, letra.get_rect(center=r.center))


class Jogador:
    LARG, ALT, ALT_ABAIXADO = 30, 58, 36

    def __init__(self, anims):
        self.anims = anims
        self.vidas = 3
        self.pontos = 0
        self.inicio = (0, 0)

    def reiniciar(self):
        x, base = self.inicio
        self.rect = pygame.Rect(x, base - self.ALT, self.LARG, self.ALT)
        self.vx = self.vy = 0
        self.no_chao = self.abaixado = False
        self.direcao = 1
        self.soco = self.recarga = 0
        self.invencivel = 90
        self.tempo_anim = 0
        self.arma, self.municao = "poder", None
        self.coyote = self.buffer_pulo = 0   # tolerâncias do pulo (em quadros)
        self.pulou = self.pousou = False     # avisos para som e poeira

    def pegar_arma(self, tipo):
        self.arma, self.municao = tipo, ARMAS[tipo]["municao"]

    def atirar(self):
        """Retorna um Tiro ou None."""
        if self.recarga:
            return None
        self.recarga = ARMAS[self.arma]["recarga"]
        tiro = Tiro(self.arma, self.rect.centerx, self.rect.top + 20, self.direcao)
        if self.municao is not None:
            self.municao -= 1
            if self.municao <= 0:
                self.arma, self.municao = "poder", None
        return tiro

    def pular(self):
        # Só anota o pedido: o pulo acontece em atualizar(). Assim, apertar um
        # pouco antes de pousar ainda vale (o pedido fica guardado por 8 quadros).
        self.buffer_pulo = 8

    def soltar_pulo(self):
        if self.vy < -4:
            self.vy = -4

    def socar(self):
        if self.soco == 0:
            self.soco = 18

    def atualizar(self, teclas, solidos):
        quer = teclas[pygame.K_DOWN] and self.no_chao
        if quer != self.abaixado:
            alt = self.ALT_ABAIXADO if quer else self.ALT
            novo = pygame.Rect(self.rect.x, self.rect.bottom - alt, self.LARG, alt)
            if quer or not any(novo.colliderect(b.rect) for b in solidos):
                self.rect, self.abaixado = novo, quer

        self.vx = 0
        if not self.abaixado:
            if teclas[pygame.K_LEFT]:
                self.vx, self.direcao = -VEL_ANDAR, -1
            if teclas[pygame.K_RIGHT]:
                self.vx, self.direcao = VEL_ANDAR, 1

        # "coyote time": por 6 quadros depois de sair da beirada ainda dá para pular
        self.coyote = 6 if self.no_chao else max(0, self.coyote - 1)
        self.pulou = False
        if self.buffer_pulo:
            self.buffer_pulo -= 1
            if self.coyote and not self.abaixado:
                self.vy = -FORCA_PULO
                self.coyote = self.buffer_pulo = 0
                self.pulou = True

        self.vy = min(self.vy + GRAVIDADE, VEL_MAX_QUEDA)
        estava_no_chao, vel_queda = self.no_chao, self.vy
        self.no_chao, _ = mover_com_colisao(self, solidos)
        self.pousou = self.no_chao and not estava_no_chao and vel_queda > 5
        self.rect.left = max(0, self.rect.left)

        self.soco = max(0, self.soco - 1)
        self.recarga = max(0, self.recarga - 1)
        self.invencivel = max(0, self.invencivel - 1)
        self.tempo_anim += 1

    def caixa_soco(self):
        if self.soco <= 8:
            return None
        w, h = 28, 18
        x = self.rect.right if self.direcao > 0 else self.rect.left - w
        return pygame.Rect(x, self.rect.top + 10, w, h)

    def estado(self):
        if self.soco > 0:
            return "soco"
        if not self.no_chao:
            return "pulo"
        if self.abaixado:
            return "abaixar"
        return "andar" if self.vx else "parado"

    def indice_quadro(self, estado, n):
        """Qual quadro da animação mostrar agora (cada estado tem seu ritmo)."""
        if estado == "pulo" and n >= 5:
            # quadro de acordo com a velocidade vertical: subindo, no topo, descendo
            if self.vy < -4:
                return 2
            if self.vy < 2:
                return 3
            return 4
        if estado == "abaixar":
            return n - 1                                  # fica agachado, sem subir e descer
        if estado == "soco":
            return min(n - 1, (18 - self.soco) * n // 18)  # toca uma vez durante o soco
        if estado == "parado":
            return (self.tempo_anim // 12) % n             # respiração lenta
        return (self.tempo_anim // 6) % n                  # andar

    def desenhar(self, tela, cam_x):
        if self.invencivel and (self.invencivel // 4) % 2:
            return
        estado = self.estado()
        quadros = self.anims.get(estado) or self.anims.get("parado")
        if quadros:
            img = quadros[self.indice_quadro(estado, len(quadros))]
            if self.direcao < 0:
                img = pygame.transform.flip(img, True, False)
            tela.blit(img, img.get_rect(midbottom=(self.rect.centerx - cam_x, self.rect.bottom)))
        else:
            pygame.draw.rect(tela, (40, 60, 140), self.rect.move(-cam_x, 0), border_radius=6)
            olho = (self.rect.centerx - cam_x + 7 * self.direcao, self.rect.top + 12)
            pygame.draw.circle(tela, (255, 255, 255), olho, 4)
            caixa = self.caixa_soco()
            if caixa:
                pygame.draw.rect(tela, (255, 220, 0), caixa.move(-cam_x, 0))


class Tiro:
    """Projétil do jogador. tipo: poder, arma, raio, carteira."""
    def __init__(self, tipo, x, y, direcao):
        self.tipo = tipo
        tam = {"poder": (16, 10), "arma": (10, 4), "raio": (34, 6), "carteira": (14, 18)}[tipo]
        vel = {"poder": 9, "arma": 13, "raio": 15, "carteira": 6}[tipo]
        self.rect = pygame.Rect(0, 0, *tam)
        self.rect.center = (x, y)
        self.vx = vel * direcao
        self.vy = -8 if tipo == "carteira" else 0
        self.vida = 90

    def atualizar(self, solidos):
        self.rect.x += self.vx
        if self.tipo == "carteira":
            self.vy += 0.5
            self.rect.y += round(self.vy)
        self.vida -= 1
        if any(self.rect.colliderect(b.rect) for b in solidos) or self.rect.top > ALTURA:
            self.vida = 0

    def desenhar(self, tela, cam_x):
        r = self.rect.move(-cam_x, 0)
        if self.tipo == "poder":
            pygame.draw.ellipse(tela, (255, 230, 60), r)
        elif self.tipo == "arma":
            pygame.draw.rect(tela, (40, 40, 40), r)
        elif self.tipo == "raio":
            pygame.draw.rect(tela, (60, 220, 230), r, border_radius=3)
            pygame.draw.rect(tela, (255, 255, 255), r.inflate(-10, -4), border_radius=2)
        else:  # carteira de trabalho
            pygame.draw.rect(tela, (30, 70, 160), r, border_radius=2)
            pygame.draw.rect(tela, (230, 200, 80), (r.x + 3, r.y + 4, r.w - 6, 3))


class TiroInimigo:
    """Projétil que machuca o jogador (balão, folheto, palavra, carimbo, onda)."""
    def __init__(self, x, y, vx, vy, texto="", cor=(255, 255, 255), gravidade=0.0, tam=(20, 14)):
        self.rect = pygame.Rect(0, 0, *tam)
        self.rect.center = (x, y)
        self.vx, self.vy, self.g = vx, vy, gravidade
        self.texto, self.cor = texto, cor
        self.vida = 240

    def atualizar(self, solidos):
        self.vy += self.g
        self.rect.x += round(self.vx)
        self.rect.y += round(self.vy)
        self.vida -= 1
        if any(self.rect.colliderect(b.rect) for b in solidos) or self.rect.top > ALTURA:
            self.vida = 0

    def desenhar(self, tela, cam_x, fonte):
        r = self.rect.move(-cam_x, 0)
        pygame.draw.rect(tela, self.cor, r, border_radius=6)
        pygame.draw.rect(tela, (0, 0, 0), r, 2, border_radius=6)
        if self.texto:
            s = fonte.render(self.texto, True, (0, 0, 0))
            tela.blit(s, s.get_rect(center=r.center))


class Explosao:
    def __init__(self, centro, raio=80):
        self.centro, self.raio, self.t = centro, raio, 18

    def desenhar(self, tela, cam_x):
        r = int(self.raio * (1 - self.t / 18) + 10)
        pygame.draw.circle(tela, (255, 200, 60), (self.centro[0] - cam_x, self.centro[1]), r, 4)
        self.t -= 1


class Inimigo:
    """tipos: burocrata (patrulha), sapo de toga (solta frases), panfleteiro (arremessa folhetos), cartazista (solta slogans).
    estado: ativo | cancelado | fumaca | convertido"""
    COR = {"burocrata": (110, 110, 120), "sapo": (60, 160, 70),
           "panfleteiro": (190, 80, 160), "cartazista": (190, 35, 50)}
    LARG, ALT = 34, 44

    def __init__(self, tipo, x, base):
        self.tipo = tipo
        self.rect = pygame.Rect(x, base - self.ALT, self.LARG, self.ALT)
        self.vx = -1.5 if tipo == "burocrata" else 0
        self.vy = 0
        self.estado = "ativo"
        self.timer = random.randint(0, 60)
        self.no_chao = False
        self.pontuado = False  # já rendeu pontos ao jogador?
        self.direcao = -1
        self.anim_tick = 0
        self.attack_anim = 0
        self.attack_warning = 0

    @property
    def perigoso(self):
        return self.estado == "ativo"

    def atingir(self, ataque, jogador_x):
        if self.estado != "ativo":
            return
        if ataque == "arma":
            self.estado, self.timer = "cancelado", 45
            self.attack_anim = self.attack_warning = 0
        elif ataque == "carteira":
            self.estado, self.timer, self.vx = "fumaca", 28, 0
            self.attack_anim = self.attack_warning = 0
        elif ataque == "raio":
            self.estado = "convertido"
            self.vx = 3 if self.rect.centerx > jogador_x else -3
            self.direcao = 1 if self.vx > 0 else -1
            self.timer = 240
            self.attack_anim = self.attack_warning = 0
        else:  # soco, pisão, poder
            self.estado, self.timer = "removido", 0

    def atualizar(self, solidos, jogador, tiros_ini):
        self.anim_tick += 1
        self.attack_anim = max(0, self.attack_anim - 1)
        self.attack_warning = max(0, self.attack_warning - 1)
        self.vy = min(self.vy + GRAVIDADE, VEL_MAX_QUEDA)
        if self.estado in ("cancelado", "convertido", "fumaca"):
            self.timer -= 1
            if self.timer <= 0:
                self.estado = "removido"
            if self.estado in ("cancelado", "fumaca"):
                return
        no_chao, bateu = mover_com_colisao(self, solidos)
        self.no_chao = no_chao
        if self.estado != "ativo":
            return

        self.timer += 1
        dist = jogador.rect.centerx - self.rect.centerx
        self.direcao = 1 if dist > 0 else -1
        if self.tipo == "burocrata":
            if self.timer % 120 == 96 and abs(dist) < 90:
                self.attack_warning = 24
            if self.timer % 120 == 0 and abs(dist) < 90:
                self.attack_anim, self.attack_warning = 18, 0
            if bateu:
                self.vx *= -1
            elif no_chao:
                fx = self.rect.right + 2 if self.vx > 0 else self.rect.left - 3
                if not any(b.rect.collidepoint(fx, self.rect.bottom + 2) for b in solidos):
                    self.vx *= -1
        elif self.tipo == "sapo":
            if no_chao:
                self.vx = 0
                if self.timer % 100 == 0 and abs(dist) < 500:
                    self.vy, self.vx = -9, (2 if dist > 0 else -2)
                if self.timer % 150 == 60 and abs(dist) < 450:
                    self.attack_warning = 15
                if self.timer % 150 == 75 and abs(dist) < 450:
                    d = 1 if dist > 0 else -1
                    frase = random.choice(("INDEFERIDO!", "DATA VENIA!",
                                           "TÁ NOS AUTOS!", "DECISÃO MANTIDA!"))
                    tiros_ini.append(TiroInimigo(self.rect.centerx, self.rect.top + 14, 4 * d, 0,
                                                 frase, (245, 245, 255), tam=(150, 24)))
                    self.attack_anim, self.attack_warning = 18, 0
        elif self.tipo == "panfleteiro":
            if self.timer % 120 == 96 and abs(dist) < 480:
                self.attack_warning = 24
            if self.timer % 120 == 0 and abs(dist) < 480:
                d = 1 if dist > 0 else -1
                tiros_ini.append(TiroInimigo(self.rect.centerx, self.rect.top, 4.5 * d, -7,
                                             "", (255, 250, 200), gravidade=0.35, tam=(16, 12)))
                self.attack_anim, self.attack_warning = 18, 0
        elif self.tipo == "cartazista":
            if self.timer % 135 == 110 and abs(dist) < 480:
                self.attack_warning = 25
            if self.timer % 135 == 0 and abs(dist) < 480:
                d = 1 if dist > 0 else -1
                tiros_ini.append(TiroInimigo(self.rect.centerx, self.rect.top + 14,
                                             4 * d, -0.4, "RECÚA!", (255, 170, 175),
                                             tam=(78, 26)))
                self.attack_anim, self.attack_warning = 18, 0

    def desenhar(self, tela, cam_x, fonte):
        r = self.rect.move(-cam_x, 0)
        if self.estado == "fumaca":
            progresso = 1 - max(0, self.timer) / 28
            nuvem = pygame.Surface((76, 64), pygame.SRCALPHA)
            alpha = max(0, int(175 * (1 - progresso)))
            centro_y = 49 - round(progresso * 24)
            for dx, dy, raio in ((20, 42, 13), (34, 30, 16), (49, 40, 14),
                                 (29, 19, 11), (48, 17, 10)):
                atual = max(3, round(raio * (0.65 + progresso * 0.8)))
                pygame.draw.circle(nuvem, (205, 210, 220, alpha),
                                   (dx, centro_y + dy - 38), atual)
            tela.blit(nuvem, (r.centerx - 38, r.bottom - 55))
            return

        skin = "patriota" if self.estado == "convertido" else self.tipo
        andando = abs(self.vx) > 0.3 or not self.no_chao
        sequencia = ANIMACOES_VISUAIS.get(skin)
        animada = sequencia is not None
        if sequencia:
            if self.attack_anim:
                quadros = sequencia["ataque_esquerda"] if self.direcao < 0 else sequencia["ataque"]
                quadro = min(2, ((18 - self.attack_anim) * 3) // 18)
            else:
                quadros = sequencia["andar_esquerda"] if self.direcao < 0 else sequencia["andar"]
                quadro = (self.anim_tick // 8) % 3 if andando else 0
            imagem = quadros[quadro]
        else:
            imagem = SKINS_VISUAIS.get(f"{skin}_esquerda") if self.direcao < 0 else None
            imagem = imagem or SKINS_VISUAIS.get(skin)
        if imagem:
            bob = round(abs(math.sin(self.anim_tick * 0.28)) * 2) if andando else round(
                math.sin(self.anim_tick * 0.12))
            pose = imagem
            if self.attack_anim and not animada:
                w, h = imagem.get_size()
                pose = pygame.transform.scale(imagem, (round(w * 1.08), round(h * 0.94)))
            elif andando and not animada:
                angulo = math.sin(self.anim_tick * 0.32) * 3.5
                pose = pygame.transform.rotate(imagem, angulo)
            destino = pose.get_rect(midbottom=(r.centerx + (self.direcao * 2 if self.attack_anim else 0),
                                               self.rect.bottom - bob))
            tela.blit(pose, destino)
            if self.attack_warning:
                pulso = 13 + (self.attack_warning % 4)
                pygame.draw.circle(tela, (255, 220, 55), (destino.centerx, destino.top + 13), pulso, 2)
                alerta = fonte.render("!", True, (255, 80, 40))
                tela.blit(alerta, alerta.get_rect(midbottom=(destino.centerx, destino.top + 12)))
            if self.estado == "convertido":
                centro_x = destino.left + round(destino.width * 0.72)
                for texto, pos_y in (("ANISTIA", 0.15), ("JÁ!", 0.27)):
                    letras = fonte.render(texto, True, (20, 75, 28))
                    max_w, max_h = round(destino.width * 0.50), round(destino.height * 0.10)
                    fator = min(max_w / letras.get_width(), max_h / letras.get_height())
                    letras = pygame.transform.scale(letras, (max(1, round(letras.get_width() * fator)),
                                                              max(1, round(letras.get_height() * fator))))
                    tela.blit(letras, letras.get_rect(center=(centro_x,
                                                              destino.top + round(destino.height * pos_y))))
            elif self.tipo == "cartazista":
                # Escreve sobre a placa em branco do sprite para manter o slogan legível.
                for texto, pos_y in (("RECÚA", 0.15), ("FASCISTA!", 0.27)):
                    letras = fonte.render(texto, True, (140, 18, 28))
                    max_w, max_h = round(destino.width * 0.52), round(destino.height * 0.10)
                    fator = min(max_w / letras.get_width(), max_h / letras.get_height())
                    letras = pygame.transform.scale(letras, (max(1, round(letras.get_width() * fator)),
                                                              max(1, round(letras.get_height() * fator))))
                    tela.blit(letras, letras.get_rect(center=(destino.centerx,
                                                              destino.top + round(destino.height * pos_y))))
            if self.estado == "cancelado":
                carimbo = pygame.transform.rotate(fonte.render("CANCELADO", True, (220, 0, 0)), 12)
                tela.blit(carimbo, carimbo.get_rect(center=r.center))
            elif self.estado == "passivo":
                tela.blit(fonte.render("zzz", True, (40, 40, 80)), (destino.right - 6, destino.top - 8))
            return

        cor = {"passivo": (150, 180, 220), "convertido": (240, 200, 60)}.get(self.estado,
                                                                           self.COR[self.tipo])
        # Sapato/sombra comum dá uma base visual consistente aos personagens.
        pygame.draw.ellipse(tela, (35, 35, 40), (r.x + 3, r.bottom - 5, r.w - 6, 7))
        if self.tipo == "sapo":
            toga = (32, 32, 38) if self.estado == "ativo" else cor
            # Capa, manto, gola e filete dourado do sapo de toga.
            pygame.draw.polygon(tela, (18, 18, 24), [
                (r.centerx - 10, r.y + 15), (r.centerx + 10, r.y + 15),
                (r.right + 2, r.bottom - 2), (r.left - 2, r.bottom - 2)])
            pygame.draw.polygon(tela, toga, [
                (r.centerx - 9, r.y + 15), (r.centerx + 9, r.y + 15),
                (r.centerx + 15, r.bottom - 2), (r.centerx - 15, r.bottom - 2)])
            pygame.draw.line(tela, (190, 155, 65), (r.left + 4, r.bottom - 7),
                             (r.right - 4, r.bottom - 7), 2)
            # Cabeça de sapo, olhos salientes e gola branca.
            pygame.draw.ellipse(tela, cor, (r.centerx - 14, r.y + 2, 28, 21))
            for dx in (-8, 8):
                pygame.draw.circle(tela, cor, (r.centerx + dx, r.y + 5), 6)
                pygame.draw.circle(tela, (250, 245, 225), (r.centerx + dx, r.y + 5), 3)
                pygame.draw.circle(tela, (20, 20, 20), (r.centerx + dx, r.y + 5), 1)
            pygame.draw.polygon(tela, (235, 235, 225), [
                (r.centerx - 7, r.y + 16), (r.centerx + 7, r.y + 16),
                (r.centerx, r.y + 28)])
            pygame.draw.line(tela, (180, 180, 175), (r.centerx, r.y + 27),
                             (r.centerx, r.bottom - 5), 2)
            pygame.draw.line(tela, (25, 25, 30), (r.centerx - 5, r.y + 14),
                             (r.centerx + 5, r.y + 14), 2)
        elif self.tipo == "burocrata":
            # Terno azul-marinho, camisa, gravata e pasta de documentos.
            pygame.draw.rect(tela, (26, 43, 72), (r.x + 4, r.y + 18, r.w - 8, 22), border_radius=4)
            pygame.draw.rect(tela, (235, 232, 218), (r.centerx - 5, r.y + 18, 10, 15))
            pygame.draw.polygon(tela, (180, 40, 48), [(r.centerx - 2, r.y + 20),
                             (r.centerx + 2, r.y + 20), (r.centerx + 4, r.y + 33),
                             (r.centerx, r.y + 37), (r.centerx - 4, r.y + 33)])
            pygame.draw.line(tela, (17, 25, 40), (r.x + 10, r.bottom - 7),
                             (r.x + 10, r.bottom - 1), 4)
            pygame.draw.line(tela, (17, 25, 40), (r.right - 10, r.bottom - 7),
                             (r.right - 10, r.bottom - 1), 4)
            pygame.draw.ellipse(tela, (225, 174, 132), (r.centerx - 9, r.y + 2, 18, 18))
            pygame.draw.arc(tela, (55, 37, 28), (r.centerx - 10, r.y, 20, 15), 0, math.pi, 4)
            pygame.draw.rect(tela, (125, 76, 40), (r.x - 4, r.y + 25, 9, 12), border_radius=2)
            pygame.draw.line(tela, (220, 185, 110), (r.x - 2, r.y + 28),
                             (r.x + 3, r.y + 28), 1)
        elif self.tipo == "panfleteiro":
            # Jaqueta violeta, boné, bolsa de folhetos e pilha de panfletos.
            pygame.draw.rect(tela, cor, (r.x + 4, r.y + 18, r.w - 8, 22), border_radius=5)
            pygame.draw.line(tela, (245, 220, 245), (r.centerx, r.y + 20),
                             (r.centerx, r.y + 38), 2)
            pygame.draw.ellipse(tela, (225, 172, 130), (r.centerx - 9, r.y + 3, 18, 17))
            pygame.draw.arc(tela, (45, 35, 48), (r.centerx - 10, r.y, 20, 14), 0, math.pi, 4)
            pygame.draw.rect(tela, (75, 45, 95), (r.centerx - 12, r.y + 2, 24, 5), border_radius=2)
            pygame.draw.rect(tela, (95, 57, 42), (r.right - 3, r.y + 22, 9, 15), border_radius=2)
            pygame.draw.rect(tela, (255, 250, 220), (r.right - 1, r.y + 18, 11, 7))
            pygame.draw.line(tela, (40, 35, 45), (r.x + 10, r.bottom - 7),
                             (r.x + 10, r.bottom - 1), 4)
            pygame.draw.line(tela, (40, 35, 45), (r.right - 10, r.bottom - 7),
                             (r.right - 10, r.bottom - 1), 4)
        elif self.tipo == "cartazista":
            # Camiseta vermelha, braços erguidos, tênis e placa de protesto.
            pygame.draw.rect(tela, cor, (r.x + 5, r.y + 17, r.w - 10, r.h - 20), border_radius=5)
            pygame.draw.line(tela, (225, 175, 135), (r.x + 7, r.y + 20),
                             (r.x + 1, r.y + 12), 4)
            pygame.draw.line(tela, (225, 175, 135), (r.right - 7, r.y + 20),
                             (r.right - 1, r.y + 12), 4)
            pygame.draw.line(tela, (35, 35, 40), (r.x + 11, r.bottom - 7),
                             (r.x + 9, r.bottom - 1), 4)
            pygame.draw.line(tela, (35, 35, 40), (r.right - 11, r.bottom - 7),
                             (r.right - 9, r.bottom - 1), 4)
            pygame.draw.circle(tela, (220, 170, 130), (r.centerx, r.y + 10), 9)
            pygame.draw.arc(tela, (45, 30, 25), (r.centerx - 10, r.y, 20, 17), 0, math.pi, 4)
            placa = pygame.Rect(r.centerx - 55, r.y - 39, 110, 38)
            pygame.draw.rect(tela, (245, 240, 220), placa, border_radius=3)
            pygame.draw.rect(tela, (80, 50, 35), placa, 2, border_radius=3)
            linha1 = fonte.render("RECÚA", True, (150, 20, 30))
            linha2 = fonte.render("FASCISTA!", True, (150, 20, 30))
            tela.blit(linha1, linha1.get_rect(center=(placa.centerx, placa.y + 10)))
            tela.blit(linha2, linha2.get_rect(center=(placa.centerx, placa.y + 28)))
        if self.estado == "cancelado":
            s = fonte.render("CANCELADO", True, (220, 0, 0))
            s = pygame.transform.rotate(s, 12)
            tela.blit(s, s.get_rect(center=r.center))
        elif self.estado == "passivo":
            tela.blit(fonte.render("zzz", True, (40, 40, 80)), (r.right - 4, r.top - 14))


class Chefe:
    LARG, ALT = 80, 104

    def __init__(self, tipo, x, base):
        self.tipo = tipo
        dados = CHEFES[tipo]
        self.nome, self.cor, self.falas = dados["nome"], dados["cor"], dados["falas"]
        self.vida = self.vida_max = dados["vida"]
        self.rect = pygame.Rect(x, base - self.ALT, self.LARG, self.ALT)
        self.origem = (x, base)
        self.vx, self.vy = 0, 0
        self.acordado = False
        self.timer = 0
        self.piscar = 0
        self.fala, self.tempo_fala = "", 0
        self.no_chao = True
        self.direcao = -1
        self.anim_tick = 0
        self.attack_anim = 0
        self.telegraph = 0
        self.telegraph_type = None
        self.telegraph_targets = []
        self.telegraph_dir = -1

    def atingir(self, ataque):
        if self.piscar or self.vida <= 0:
            return
        self.vida -= DANO_CHEFE.get(ataque, 1)
        self.piscar = 20

    def falar(self):
        self.fala, self.tempo_fala = random.choice(self.falas), 110

    def atualizar(self, solidos, jogador, tiros_ini):
        dist = jogador.rect.centerx - self.rect.centerx
        if not self.acordado:
            if abs(dist) < 520:
                self.acordado = True
                self.falar()
            return
        self.timer += 1
        self.anim_tick += 1
        self.attack_anim = max(0, self.attack_anim - 1)
        self.piscar = max(0, self.piscar - 1)
        self.tempo_fala = max(0, self.tempo_fala - 1)
        if self.timer % 200 == 0:
            self.falar()
        d = 1 if dist > 0 else -1
        self.direcao = d
        estava_no_ar = not self.no_chao
        self.vy = min(self.vy + GRAVIDADE, VEL_MAX_QUEDA)

        # A contagem regressiva mostra o perigo antes de cada ataque.
        if self.telegraph > 0:
            self.telegraph -= 1
            if self.telegraph == 0:
                self.attack_anim = 28
                if self.telegraph_type == "chuva":
                    for x in self.telegraph_targets:
                        tiros_ini.append(TiroInimigo(x, -20, 0, 2, "BLÁ!", (255, 230, 120),
                                                     gravidade=0.15, tam=(48, 24)))
                elif self.telegraph_type == "linha":
                    tiros_ini.append(TiroInimigo(self.rect.centerx, self.rect.centery,
                                                 6 * self.telegraph_dir, 0, "TAXA!",
                                                 (255, 210, 120), tam=(62, 24)))
                elif self.telegraph_type == "martelo":
                    self.vy, self.vx = -14, 2.5 * self.telegraph_dir
                self.telegraph_type = None

        if self.tipo == "megafone":
            self.vx = 1.2 * d if abs(dist) > 150 else 0
            if self.timer % 120 == 80 and self.telegraph == 0:
                self.telegraph = 40
                self.telegraph_type = "chuva"
                self.telegraph_targets = [jogador.rect.centerx - 72,
                                          jogador.rect.centerx + 72]
        elif self.tipo == "fiscal":
            if self.no_chao:
                self.vx = 0
            if self.timer % 120 == 82 and self.telegraph == 0:
                self.telegraph = 30
                self.telegraph_type = "linha"
                self.telegraph_dir = d
            if self.timer % 150 == 0 and self.no_chao:
                self.vy, self.vx = -12, 3 * d
        elif self.tipo == "juiz":
            if self.no_chao and self.telegraph_type != "martelo" and self.attack_anim == 0:
                self.vx = 0.8 * d
            if self.timer % 150 == 100 and self.no_chao and self.telegraph == 0:
                self.telegraph = 36
                self.telegraph_type = "martelo"
                self.telegraph_dir = d

        self.no_chao, _ = mover_com_colisao(self, solidos)
        if self.rect.top > ALTURA:  # caiu num buraco: volta ao ponto de origem (evita travar a fase)
            x, base = self.origem
            self.rect.update(x, base - self.ALT, self.LARG, self.ALT)
            self.vx = self.vy = 0
            self.falar()
            return
        if self.tipo == "juiz" and estava_no_ar and self.no_chao:  # pancada do martelo
            self.attack_anim = 10
            for v in (-6, 6):
                tiros_ini.append(TiroInimigo(self.rect.centerx, self.rect.bottom - 10, v, 0,
                                             "", (200, 200, 210), tam=(30, 18)))

    def desenhar(self, tela, cam_x, fonte):
        r = self.rect.move(-cam_x, 0)
        andando = abs(self.vx) > 0.35 or not self.no_chao
        sequencia = ANIMACOES_VISUAIS.get(self.tipo)
        animada = sequencia is not None
        if sequencia:
            if self.attack_anim:
                quadros = sequencia["ataque_esquerda"] if self.direcao < 0 else sequencia["ataque"]
                quadro = min(2, ((28 - self.attack_anim) * 3) // 28)
            else:
                quadros = sequencia["andar_esquerda"] if self.direcao < 0 else sequencia["andar"]
                quadro = (self.anim_tick // 9) % 3 if andando else 0
            imagem = quadros[quadro]
        else:
            imagem = (SKINS_VISUAIS.get(f"{self.tipo}_esquerda") if self.direcao < 0 else None)
            imagem = imagem or SKINS_VISUAIS.get(self.tipo)
        if imagem:
            pose = imagem
            deslocamento_y = round(abs(math.sin(self.anim_tick * 0.22)) * 2) if andando else 0
            if self.telegraph:
                w, h = imagem.get_size()
                pose = pygame.transform.scale(imagem, (round(w * 1.04), round(h * 0.96)))
            elif self.attack_anim and not animada:
                w, h = imagem.get_size()
                pose = pygame.transform.scale(imagem, (round(w * 1.12), round(h * 0.90)))
            elif andando and not animada:
                pose = pygame.transform.rotate(imagem, math.sin(self.anim_tick * 0.24) * 2.5)
            destino = pose.get_rect(midbottom=(r.centerx + (self.direcao * 3 if self.attack_anim else 0),
                                               self.rect.bottom - deslocamento_y))

            if self.telegraph and self.telegraph_type == "chuva":
                for x in self.telegraph_targets:
                    sx = x - cam_x
                    if -28 <= sx <= LARGURA + 28:
                        faixa = pygame.Surface((26, max(1, Y_CHAO - 100)), pygame.SRCALPHA)
                        faixa.fill((255, 70, 40, 32))
                        tela.blit(faixa, (sx - 13, 100))
                        for yy in range(110, Y_CHAO - 16, 20):
                            pygame.draw.line(tela, (250, 110, 55), (sx, yy), (sx, yy + 8), 2)
                        pygame.draw.circle(tela, (255, 80, 45), (sx, Y_CHAO - 8),
                                           16 + (self.telegraph % 5), 3)
                        marca = fonte.render("BLÁ!", True, (160, 30, 20))
                        tela.blit(marca, marca.get_rect(midbottom=(sx, Y_CHAO - 25)))
            elif self.telegraph and self.telegraph_type == "linha":
                y = destino.centery
                inicio = destino.centerx
                fim = LARGURA if self.telegraph_dir > 0 else 0
                esquerda, largura = min(inicio, fim), abs(fim - inicio)
                faixa = pygame.Surface((max(1, largura), 10), pygame.SRCALPHA)
                faixa.fill((255, 190, 40, 85))
                tela.blit(faixa, (esquerda, y - 5))
                for xx in range(esquerda, esquerda + largura, 28):
                    pygame.draw.line(tela, (245, 75, 35), (xx, y - 8), (xx + 12, y + 8), 3)
                aviso = fonte.render("TAXA!", True, (175, 45, 20))
                tela.blit(aviso, aviso.get_rect(midbottom=(fim - self.telegraph_dir * 8, y - 12)))
            elif self.telegraph and self.telegraph_type == "martelo":
                y = Y_CHAO - 8
                x = destino.centerx
                pygame.draw.line(tela, (245, 80, 45), (x - 76, y), (x + 76, y), 4)
                for dx in (-60, -30, 0, 30, 60):
                    pygame.draw.circle(tela, (255, 205, 60), (x + dx, y),
                                       7 + (self.telegraph % 4), 2)
                aviso = fonte.render("MARTELADA!", True, (165, 35, 25))
                tela.blit(aviso, aviso.get_rect(midbottom=(x, y - 15)))

            tela.blit(pose, destino)
            if self.telegraph:
                alerta = fonte.render("!", True, (255, 75, 35))
                tela.blit(alerta, alerta.get_rect(midbottom=(destino.centerx, destino.top + 15)))
            if self.piscar % 4 >= 2:
                brilho = pygame.Surface(destino.size, pygame.SRCALPHA)
                brilho.fill((255, 255, 255, 105))
                tela.blit(brilho, destino)
            if self.tempo_fala:
                balao(tela, fonte, self.fala, r.centerx, destino.top)
            return

        cor = (255, 255, 255) if self.piscar % 4 >= 2 else self.cor
        pele = (230, 180, 138)
        pygame.draw.ellipse(tela, (35, 35, 40), (r.x + 8, r.bottom - 9, r.w - 16, 12))
        # Pernas e botas deixam a silhueta do chefe mais clara durante a luta.
        calca = (55, 55, 65) if self.tipo != "megafone" else (82, 45, 39)
        pygame.draw.rect(tela, calca, (r.x + 18, r.y + 78, 18, 19), border_radius=4)
        pygame.draw.rect(tela, calca, (r.x + 45, r.y + 78, 18, 19), border_radius=4)
        pygame.draw.rect(tela, (30, 28, 30), (r.x + 14, r.bottom - 10, 27, 11), border_radius=4)
        pygame.draw.rect(tela, (30, 28, 30), (r.x + 40, r.bottom - 10, 27, 11), border_radius=4)

        if self.tipo == "megafone":
            # Terno terracota, camisa clara, gravata e megafone dourado.
            pygame.draw.rect(tela, cor, (r.x + 10, r.y + 38, r.w - 20, 48), border_radius=10)
            pygame.draw.polygon(tela, (245, 238, 215), [(r.centerx - 12, r.y + 39),
                             (r.centerx + 12, r.y + 39), (r.centerx, r.y + 63)])
            pygame.draw.polygon(tela, (170, 35, 42), [(r.centerx - 3, r.y + 48),
                             (r.centerx + 3, r.y + 48), (r.centerx + 6, r.y + 70),
                             (r.centerx, r.y + 76), (r.centerx - 6, r.y + 70)])
            pygame.draw.ellipse(tela, pele, (r.centerx - 19, r.y + 7, 38, 36))
            pygame.draw.arc(tela, (50, 32, 26), (r.centerx - 20, r.y + 2, 40, 22), 0, math.pi, 7)
            pygame.draw.line(tela, (60, 30, 25), (r.centerx - 8, r.y + 27),
                             (r.centerx + 8, r.y + 27), 3)
            pygame.draw.polygon(tela, (230, 175, 50), [
                (r.right - 7, r.y + 48), (r.right + 25, r.y + 37),
                (r.right + 25, r.y + 73), (r.right - 7, r.y + 62)])
            pygame.draw.ellipse(tela, (250, 220, 125), (r.right + 17, r.y + 39, 13, 32), 3)
            pygame.draw.line(tela, pele, (r.right - 4, r.y + 61),
                             (r.right + 13, r.y + 58), 7)
        elif self.tipo == "fiscal":
            # Uniforme verde-oliva, colete amarelo refletivo, quepe e prancheta.
            pygame.draw.rect(tela, (63, 83, 61), (r.x + 10, r.y + 38, r.w - 20, 48), border_radius=9)
            pygame.draw.rect(tela, cor, (r.x + 16, r.y + 42, r.w - 32, 40), border_radius=4)
            pygame.draw.line(tela, (245, 235, 170), (r.x + 17, r.y + 56),
                             (r.right - 17, r.y + 56), 5)
            pygame.draw.line(tela, (245, 235, 170), (r.x + 17, r.y + 71),
                             (r.right - 17, r.y + 71), 4)
            pygame.draw.ellipse(tela, pele, (r.centerx - 18, r.y + 8, 36, 34))
            pygame.draw.rect(tela, (35, 42, 35), (r.x + 18, r.y + 5, r.w - 36, 10), border_radius=3)
            pygame.draw.rect(tela, (35, 42, 35), (r.x + 10, r.y + 13, r.w - 20, 6), border_radius=3)
            pygame.draw.circle(tela, (235, 195, 65), (r.centerx + 15, r.y + 52), 7)
            pygame.draw.circle(tela, (255, 240, 150), (r.centerx + 15, r.y + 52), 3)
            pygame.draw.rect(tela, (130, 83, 45), (r.x - 12, r.y + 47, 22, 34), border_radius=3)
            pygame.draw.rect(tela, (245, 235, 205), (r.x - 9, r.y + 52, 16, 23))
            pygame.draw.line(tela, (90, 70, 50), (r.x - 6, r.y + 58),
                             (r.x + 4, r.y + 58), 2)
        else:  # juiz da toga
            # Toga preta, jabô branco, peruca grisalha e martelo de juiz.
            pygame.draw.polygon(tela, cor, [(r.x + 20, r.y + 37), (r.right - 20, r.y + 37),
                             (r.right - 7, r.bottom - 10), (r.x + 7, r.bottom - 10)])
            pygame.draw.polygon(tela, (235, 232, 220), [(r.centerx - 11, r.y + 38),
                             (r.centerx + 11, r.y + 38), (r.centerx + 6, r.y + 72),
                             (r.centerx, r.y + 78), (r.centerx - 6, r.y + 72)])
            for dx, dy, raio in ((-15, 19, 11), (-7, 11, 10), (5, 11, 10),
                                 (15, 19, 11), (-17, 30, 7), (17, 30, 7)):
                pygame.draw.circle(tela, (190, 190, 195), (r.centerx + dx, r.y + dy), raio)
                pygame.draw.circle(tela, (225, 225, 225), (r.centerx + dx - 2, r.y + dy - 2), 3)
            pygame.draw.ellipse(tela, pele, (r.centerx - 18, r.y + 17, 36, 29))
            pygame.draw.line(tela, (35, 30, 28), (r.centerx - 10, r.y + 32),
                             (r.centerx - 3, r.y + 32), 3)
            pygame.draw.line(tela, (35, 30, 28), (r.centerx + 3, r.y + 32),
                             (r.centerx + 10, r.y + 32), 3)
            pygame.draw.line(tela, (90, 55, 35), (r.right - 8, r.y + 53),
                             (r.right + 13, r.y + 37), 6)
            pygame.draw.rect(tela, (135, 88, 48), (r.right + 5, r.y + 30, 23, 12), border_radius=3)
            pygame.draw.line(tela, (205, 160, 95), (r.right + 8, r.y + 33),
                             (r.right + 25, r.y + 33), 2)

        # Olhos, cinto e pequenos detalhes acompanham o piscar de dano.
        pygame.draw.circle(tela, (255, 255, 255), (r.centerx - 8, r.y + 25), 5)
        pygame.draw.circle(tela, (255, 255, 255), (r.centerx + 8, r.y + 25), 5)
        pygame.draw.circle(tela, (35, 28, 27), (r.centerx - 8, r.y + 25), 2)
        pygame.draw.circle(tela, (35, 28, 27), (r.centerx + 8, r.y + 25), 2)
        if self.tempo_fala:
            balao(tela, fonte, self.fala, r.centerx, r.top)


# ---------------- FASE ----------------
TIPO_INIMIGO = {"E": "burocrata", "S": "sapo", "F": "panfleteiro", "M": "cartazista"}
TIPO_ITEM = {"g": "arma", "c": "carteira", "r": "raio"}


def carregar_fase(indice, jogador):
    fase = FASES[indice]
    nivel = {"fase": fase, "blocos": [], "inimigos": [], "itens": [], "van": None,
             "chefe": None, "tiros": [], "tiros_ini": [], "explosoes": [], "aviso": 120,
             "checkpoints": []}
    for lin, linha in enumerate(fase["mapa"]):
        for col, c in enumerate(linha):
            x, y = col * TILE, lin * TILE
            if c in "#B":
                nivel["blocos"].append(Bloco(x, y, c))
            elif c == "P":
                jogador.inicio = (x + 9, y + TILE)
            elif c in TIPO_INIMIGO:
                nivel["inimigos"].append(Inimigo(TIPO_INIMIGO[c], x + 7, y + TILE))
            elif c in TIPO_ITEM:
                nivel["itens"].append(Item(x, y, TIPO_ITEM[c]))
            elif c == "K":
                nivel["chefe"] = Chefe(fase["chefe"], x, y + TILE)
            elif c == "V":
                nivel["van"] = pygame.Rect(x, y + TILE - 64, 110, 64)
            elif c == "!":
                nivel["checkpoints"].append({"rect": pygame.Rect(x + 18, y - 24, 12, 72),
                                             "ativo": False})
    jogador.reiniciar()
    nivel["largura"] = max(len(l) for l in fase["mapa"]) * TILE
    rnd = random.Random(indice)
    nivel["predios"] = [(i * 70, rnd.randint(120, 300), rnd.randint(50, 80))
                        for i in range(nivel["largura"] // 140 + LARGURA // 70 + 2)]
    return nivel


def desenhar_van(tela, van, cam_x, trancada, fonte):
    r = van.move(-cam_x, 0)
    pygame.draw.rect(tela, (240, 240, 240), r, border_radius=10)
    for wx in (r.x + 10, r.x + 50):
        pygame.draw.rect(tela, (120, 180, 220), (wx, r.y + 10, 30, 20))
    pygame.draw.rect(tela, (120, 180, 220), (r.right - 22, r.y + 10, 16, 24))
    for wx in (r.x + 22, r.right - 22):
        pygame.draw.circle(tela, (30, 30, 30), (wx, r.bottom), 11)
    if trancada:
        s = fonte.render("TRANCADA", True, (200, 0, 0))
        tela.blit(s, s.get_rect(midbottom=(r.centerx, r.top - 4)))


def desenhar_checkpoints(tela, nivel, cam_x):
    for cp in nivel["checkpoints"]:
        r = cp["rect"].move(-cam_x, 0)
        pygame.draw.rect(tela, (80, 80, 80), (r.x, r.y, 4, r.h))  # mastro
        cor = (60, 200, 80) if cp["ativo"] else (200, 60, 60)
        pygame.draw.polygon(tela, cor, [(r.x + 4, r.y), (r.x + 30, r.y + 10), (r.x + 4, r.y + 20)])


# ======================= CENÁRIOS =======================
# Como funciona: cada objeto do fundo (árvore, quiosque, prédio...) é desenhado UMA vez
# numa imagem guardada em cache (um "sprite"). A cada quadro o jogo só cola essas imagens
# prontas, em camadas que andam em velocidades diferentes (parallax). Por isso dá para
# ter muito detalhe sem deixar o jogo lento.
Y_CHAO = 9 * TILE        # topo da linha de chão dos mapas
_sprites = {}


def _sprite(chave, w, h, pintor):
    """Devolve a imagem 'chave'; na primeira vez, cria e chama pintor(superficie)."""
    if chave not in _sprites:
        s = pygame.Surface((int(w), int(h)), pygame.SRCALPHA)
        pintor(s)
        _sprites[chave] = s
    return _sprites[chave]


def _fonte_placa(tamanho):
    chave = ("fonte", tamanho)
    if chave not in _sprites:
        _sprites[chave] = pygame.font.Font(None, tamanho)
    return _sprites[chave]


def _clarear(cor, q):
    return tuple(min(255, int(c + (255 - c) * q)) for c in cor[:3])


def _escurecer(cor, q):
    return tuple(max(0, int(c * (1 - q))) for c in cor[:3])


def _degrade(w, h, paradas):
    """Imagem com degradê vertical. paradas = [(posição de 0 a 1, cor), ...]."""
    s = pygame.Surface((w, h))
    for y in range(h):
        u = y / max(1, h - 1)
        for (p0, c0), (p1, c1) in zip(paradas, paradas[1:]):
            if p0 <= u <= p1:
                k = (u - p0) / max(1e-6, p1 - p0)
                s.fill(tuple(int(a + (b - a) * k) for a, b in zip(c0, c1)), (0, y, w, 1))
                break
    return s


def _repetir(cam_x, fator, espaco):
    """Posições na tela de objetos que se repetem a cada `espaco` px com parallax `fator`."""
    desloc = (cam_x * fator) % espaco
    x = -desloc - espaco
    while x < LARGURA + espaco:
        yield x
        x += espaco


def desenhar_camada(tela, cam_x, fator, ciclo, itens, limite_x=None, desloc=0.0):
    """Cola uma camada de sprites que se repete a cada `ciclo` px.
    itens = [(x dentro do ciclo, sprite, y da base), ...].
    limite_x: não desenha o que passar desse x da tela (objeto inteiro ou nada)."""
    inicio = -((cam_x * fator + desloc) % ciclo)
    for base in (inicio - ciclo, inicio, inicio + ciclo):
        for ox, spr, y in itens:
            x = base + ox
            w = spr.get_width()
            if x >= LARGURA or x + w <= 0:
                continue
            if limite_x is not None and x + w > limite_x:
                continue
            tela.blit(spr, (x, y - spr.get_height()))


def _brilho(raio, cor, alfa=90):
    """Halo de luz redondo (mais forte no centro)."""
    def pintar(s):
        for r in range(raio, 0, -2):
            a = int(alfa * (1 - r / raio) ** 2)
            pygame.draw.circle(s, (*cor, a), (raio, raio), r)
    return _sprite(("brilho", raio, cor, alfa), raio * 2, raio * 2, pintar)


def _nuvem(semente, w, h, cor, alfa=235):
    def pintar(s):
        rnd = random.Random(semente)
        sombra = _escurecer(cor, 0.10)
        bolhas = [(rnd.uniform(0.12, 0.88) * w, rnd.uniform(0.45, 0.75) * h,
                   rnd.uniform(0.16, 0.30) * w, rnd.uniform(0.30, 0.50) * h) for _ in range(9)]
        for bx, by, bw, bh in bolhas:  # parte de baixo, mais escura
            pygame.draw.ellipse(s, (*sombra, alfa), (bx - bw / 2, by - bh / 2 + 5, bw, bh))
        for bx, by, bw, bh in bolhas:
            pygame.draw.ellipse(s, (*cor, alfa), (bx - bw / 2, by - bh / 2, bw, bh * 0.9))
        pygame.draw.rect(s, (0, 0, 0, 0), (0, int(h * 0.86), w, h))  # base reta
    return _sprite(("nuvem", semente, w, h, cor, alfa), w, h, pintar)


def _camada_nuvens(chave, cor, alfa, y_min, y_max, n=7, ciclo=1700):
    if chave not in _sprites:
        rnd = random.Random(str(chave))
        _sprites[chave] = [(i * ciclo // n + rnd.randint(-60, 60),
                            _nuvem(i + len(str(chave)), rnd.randint(130, 260), rnd.randint(46, 80), cor, alfa),
                            rnd.randint(y_min, y_max)) for i in range(n)]
    return _sprites[chave]


def desenhar_passaros(tela, t, n, cor, y0, vel=0.03):
    for i in range(n):
        x = (i * 311 + t * vel * (1 + i * 0.13)) % (LARGURA + 100) - 50
        y = y0 + (i * 47) % 90 + math.sin(t / 400 + i) * 6
        asa = math.sin(t / 120 + i * 2) * 4
        pygame.draw.lines(tela, cor, False, [(x - 7, y - asa), (x, y), (x + 7, y - asa)], 2)


def chao_livre(nivel, col):
    """True se a coluna tem chão na linha 9 e nada sólido logo em cima."""
    mapa = nivel["fase"]["mapa"]
    def letra(lin):
        return mapa[lin][col] if lin < len(mapa) and 0 <= col < len(mapa[lin]) else " "
    return letra(9) == "#" and letra(8) not in "#B" and letra(7) not in "#B"


def desenhar_props_chao(tela, nivel, cam_x, passo, sprites, inicio_col=2, fim_col=None, fase=0):
    """Objetos presos ao chão do mapa (postes, bancos...), um a cada `passo` colunas."""
    if not nivel:
        return
    fim = nivel["largura"] // TILE - 1 if fim_col is None else fim_col
    primeira = max(inicio_col, int(cam_x // TILE) - 4)
    ultima = min(fim, int((cam_x + LARGURA) // TILE) + 2)
    for col in range(primeira, ultima + 1):
        if (col - fase) % passo == 0 and chao_livre(nivel, col):
            spr = sprites[((col - fase) // passo) % len(sprites)]
            x = col * TILE + (TILE - spr.get_width()) // 2 - cam_x
            tela.blit(spr, (x, Y_CHAO - spr.get_height()))


def _pintar_morro(s, cor, semente, potencia=0.8, textura=True, area=None):
    """Pinta um morro de contorno irregular em s (ou no retângulo `area`). Devolve topo(x)."""
    ax, ay, w, h = area or (0, 0, *s.get_size())
    rnd = random.Random(semente)
    f1, f2 = rnd.uniform(3, 6), rnd.uniform(7, 11)

    def topo(x):  # x relativo à área
        u = min(1, max(0, x / w))
        perfil = math.sin(math.pi * u) ** potencia
        ond = 1 + 0.06 * math.sin(u * f1 * math.pi + semente) + 0.03 * math.sin(u * f2 * math.pi)
        return ay + h - (h - 4) * min(1.0, perfil * ond * 0.93)

    pts = [(ax + x, topo(x)) for x in range(0, w + 1, 6)]
    pygame.draw.polygon(s, cor, pts + [(ax + w, ay + h), (ax, ay + h)])
    if textura:  # copas de árvores: bolinhas claras de um lado e escuras do outro
        for _ in range(w * h // 240):
            x, y = rnd.randint(4, w - 4), ay + rnd.randint(0, h)
            if y > topo(x) + 8:
                clara = rnd.random() < (0.65 if x < w * 0.5 else 0.25)
                c = _clarear(cor, 0.13) if clara else _escurecer(cor, 0.14)
                pygame.draw.circle(s, c, (ax + x, y), rnd.randint(3, 8))
    return topo


# ---------------- CENÁRIO: CALÇADÃO DE COPACABANA ----------------
Y_HORIZONTE = 250        # onde o céu encontra o mar
Y_AREIA = 360            # onde o mar encontra a areia
_cache_copa = {}


def _pintar_cristo(s, bx, by):
    cor, sombra = (238, 236, 225), (196, 194, 184)
    pygame.draw.rect(s, sombra, (bx - 6, by - 6, 12, 10))
    pygame.draw.polygon(s, cor, [(bx - 6, by - 6), (bx + 6, by - 6), (bx + 3, by - 34), (bx - 3, by - 34)])
    pygame.draw.rect(s, cor, (bx - 22, by - 34, 44, 5))
    pygame.draw.polygon(s, cor, [(bx - 22, by - 29), (bx - 8, by - 29), (bx - 5, by - 20)])  # mangas
    pygame.draw.polygon(s, cor, [(bx + 22, by - 29), (bx + 8, by - 29), (bx + 5, by - 20)])
    pygame.draw.circle(s, cor, (bx, by - 38), 4)
    pygame.draw.line(s, sombra, (bx, by - 30), (bx, by - 8), 1)


def _morros_copacabana():
    def pao(s):  # dois morros de pedra ligados por um bondinho
        _pintar_morro(s, (58, 112, 82), 3, 0.9, area=(0, 120, 250, 120))
        tx, ty, tw, th = 215, 6, 200, 234
        topo = _pintar_morro(s, (160, 134, 112), 11, 0.42, textura=False, area=(tx, ty, tw, th))
        rnd = random.Random(5)
        for _ in range(26):  # veios da rocha
            x = rnd.randint(20, tw - 20)
            y0 = topo(x) + rnd.randint(8, 60)
            pygame.draw.line(s, (132, 108, 90), (tx + x, y0), (tx + x + rnd.randint(-6, 6), y0 + rnd.randint(20, 70)), 2)
        for _ in range(14):  # faces claras
            x = rnd.randint(20, tw // 2)
            y0 = topo(x) + rnd.randint(10, 80)
            pygame.draw.line(s, (186, 162, 138), (tx + x, y0), (tx + x - 4, y0 + rnd.randint(16, 40)), 3)
        for _ in range(150):  # mata subindo a base
            x = rnd.randint(4, tw - 4)
            y = rnd.randint(int(ty + th * 0.55), ty + th)
            if y > topo(x) + 10 and rnd.random() < (y - ty - th * 0.5) / (th * 0.5) + 0.15:
                pygame.draw.circle(s, rnd.choice([(52, 104, 76), (66, 124, 90), (44, 92, 68)]),
                                   (tx + x, y), rnd.randint(5, 10))
        a, b = (112, 128), (tx + tw // 2, int(topo(tw // 2)) + 3)  # cabo do bondinho
        pts = [(a[0] + (b[0] - a[0]) * i / 12, a[1] + (b[1] - a[1]) * i / 12 + math.sin(math.pi * i / 12) * 8)
               for i in range(13)]
        pygame.draw.lines(s, (70, 70, 70), False, pts, 1)
        cx, cy = pts[7]
        pygame.draw.rect(s, (235, 200, 60), (cx - 6, cy + 2, 12, 8), border_radius=2)
        pygame.draw.rect(s, (60, 80, 100), (cx - 4, cy + 4, 8, 3))
        pygame.draw.rect(s, (200, 200, 200), (a[0] - 5, a[1] - 4, 10, 6))  # estações
        pygame.draw.rect(s, (200, 200, 200), (b[0] - 5, b[1] - 3, 10, 5))

    def corcovado(s):
        _pintar_morro(s, (64, 118, 92), 21, 0.9, area=(0, 130, 330, 110))
        _pintar_morro(s, (70, 124, 96), 8, 0.9, area=(300, 150, 260, 90))
        topo = _pintar_morro(s, (52, 100, 80), 4, 1.7, area=(150, 46, 280, 194))
        px = 150 + 140
        pygame.draw.rect(s, (52, 100, 80), (px - 14, int(topo(140)) - 2, 28, 12))
        _pintar_cristo(s, px, int(topo(140)) + 2)

    def serra(s):  # morros distantes, azulados pela distância
        _pintar_morro(s, (118, 156, 172), 2, 0.8, textura=False, area=(0, 30, 520, 90))
        _pintar_morro(s, (132, 168, 182), 6, 0.8, textura=False, area=(380, 50, 520, 70))
        _pintar_morro(s, (118, 156, 172), 9, 0.9, textura=False, area=(800, 20, 400, 100))

    def orla(s):  # predinhos da orla, bem longe
        rnd = random.Random(12)
        x = 0
        while x < s.get_width() - 20:
            w, h = rnd.randint(12, 24), rnd.randint(10, 26)
            cor = rnd.choice([(238, 236, 228), (226, 214, 196), (214, 222, 228), (236, 216, 204)])
            pygame.draw.rect(s, cor, (x, 30 - h, w, h))
            for jy in range(30 - h + 3, 28, 5):
                pygame.draw.line(s, _escurecer(cor, 0.25), (x + 2, jy), (x + w - 3, jy), 1)
            x += w + rnd.randint(0, 3)

    base = Y_HORIZONTE + 4
    return [(0, _sprite("copa_serra", 1200, 120, serra), base),
            (1250, _sprite("copa_serra", 1200, 120, serra), base),
            (400, _sprite("copa_corcovado", 560, 240, corcovado), base),
            (20, _sprite("copa_pao", 430, 240, pao), base),
            (1000, _sprite("copa_orla", 420, 30, orla), base),
            (1800, _sprite("copa_orla", 420, 30, orla), base)]


def _barcos_copacabana():
    def veleiro(cor):
        def pintar(s):
            pygame.draw.polygon(s, (245, 245, 245), [(4, 34), (52, 34), (44, 42), (10, 42)])
            pygame.draw.line(s, (90, 70, 50), (28, 34), (28, 2), 2)
            pygame.draw.polygon(s, cor, [(30, 4), (30, 31), (50, 31)])
            pygame.draw.polygon(s, (250, 250, 250), [(26, 8), (26, 31), (10, 31)])
        return _sprite(("veleiro", cor), 56, 44, pintar)

    def navio(s):
        pygame.draw.polygon(s, (60, 70, 85), [(0, 14), (110, 14), (102, 24), (8, 24)])
        pygame.draw.rect(s, (225, 225, 225), (80, 2, 18, 12))
        for i, cor in enumerate([(200, 80, 60), (70, 120, 170), (220, 180, 70), (90, 150, 110)]):
            pygame.draw.rect(s, cor, (10 + i * 17, 8, 15, 6))

    def ilha(s):
        _pintar_morro(s, (70, 122, 104), 14, 0.9, area=(0, 0, 150, 34))

    return [(120, _sprite("copa_navio", 112, 26, navio), Y_HORIZONTE + 12),
            (700, _sprite("copa_ilha", 150, 34, ilha), Y_HORIZONTE + 6),
            (420, veleiro((230, 70, 70)), Y_HORIZONTE + 58),
            (1010, veleiro((60, 130, 220)), Y_HORIZONTE + 42)]


def _praia_copacabana():
    """Objetos na areia: (x no ciclo, sprite, y da base), do fundo para a frente."""
    def guarda_sol(cor):
        def pintar(s):
            pygame.draw.ellipse(s, (120, 95, 60, 70), (8, 74, 74, 10))
            pygame.draw.line(s, (240, 240, 240), (45, 78), (45, 18), 3)
            for i in range(6):  # gomos alternados
                x0, x1 = 5 + i * 80 / 6, 5 + (i + 1) * 80 / 6
                pygame.draw.polygon(s, cor if i % 2 == 0 else (250, 250, 250), [(45, 5), (x0, 26), (x1, 26)])
                pygame.draw.circle(s, cor if i % 2 == 0 else (250, 250, 250), (int((x0 + x1) / 2), 26), 7)
            pygame.draw.circle(s, (250, 250, 250), (45, 5), 3)
            pygame.draw.lines(s, (40, 110, 190), False, [(60, 58), (66, 70), (82, 70)], 3)  # cadeira
            pygame.draw.line(s, (200, 200, 200), (68, 70), (64, 80), 2)
            pygame.draw.line(s, (200, 200, 200), (80, 70), (84, 80), 2)
        return _sprite(("guarda_sol", cor), 92, 86, pintar)

    def toalha(cor, pele, roupa):
        def pintar(s):
            pygame.draw.rect(s, cor, (0, 14, 76, 11), border_radius=2)
            for x in range(6, 76, 14):
                pygame.draw.rect(s, (250, 250, 250), (x, 14, 5, 11))
            pygame.draw.rect(s, pele, (16, 8, 46, 9), border_radius=4)
            pygame.draw.rect(s, roupa, (30, 8, 14, 9))
            pygame.draw.circle(s, pele, (11, 12), 6)
            pygame.draw.circle(s, (50, 35, 25), (9, 10), 5, 0, draw_top_left=True, draw_bottom_left=True)
        return _sprite(("toalha", cor, pele, roupa), 78, 26, pintar)

    def rede(s):
        pygame.draw.ellipse(s, (120, 95, 60, 60), (4, 76, 196, 8))
        for x in (10, 192):
            pygame.draw.line(s, (235, 235, 235), (x, 80), (x, 12), 4)
        pygame.draw.rect(s, (255, 255, 255, 110), (10, 18, 182, 24))
        for x in range(10, 193, 13):
            pygame.draw.line(s, (255, 255, 255), (x, 18), (x, 42), 1)
        for y in (18, 26, 34, 42):
            pygame.draw.line(s, (255, 255, 255), (10, y), (192, y), 1 if y not in (18, 42) else 3)
        pygame.draw.circle(s, (250, 220, 60), (130, 8), 7)
        pygame.draw.arc(s, (40, 90, 190), (123, 1, 14, 14), 0.3, 2.6, 2)

    def pranchas(s):
        for x, cor, y in ((8, (240, 240, 235), 0), (30, (250, 190, 60), 10)):
            pygame.draw.ellipse(s, cor, (x, y, 18, 84 - y))
            pygame.draw.line(s, (230, 80, 70), (x + 9, y + 6), (x + 9, 80), 2)
        pygame.draw.ellipse(s, (120, 95, 60, 70), (2, 80, 52, 8))

    def castelo(s):
        cor, sombra = (214, 186, 130), (186, 158, 108)
        pygame.draw.rect(s, cor, (6, 16, 34, 14))
        for x in (4, 18, 32):
            pygame.draw.rect(s, cor, (x, 6, 10, 24))
            pygame.draw.polygon(s, sombra, [(x, 6), (x + 10, 6), (x + 5, 0)])
        pygame.draw.rect(s, sombra, (20, 22, 6, 8))
        pygame.draw.line(s, (220, 60, 60), (23, 0), (23, -6), 1)

    def isopor(s):
        pygame.draw.rect(s, (240, 245, 250), (0, 8, 30, 18), border_radius=2)
        pygame.draw.rect(s, (60, 140, 220), (0, 8, 30, 6))
        pygame.draw.circle(s, (240, 90, 60), (40, 18), 8)   # bola de praia
        pygame.draw.arc(s, (250, 250, 250), (32, 10, 16, 16), 0.5, 2.2, 3)

    a, v, z, l = (230, 60, 60), (40, 150, 90), (40, 120, 220), (250, 190, 40)
    y1, y2, y3 = Y_AREIA + 38, Y_AREIA + 50, Y_AREIA + 64
    return [(40, guarda_sol(a), y1), (330, guarda_sol(l), y1), (720, guarda_sol(z), y1),
            (1100, guarda_sol(v), y1), (1380, guarda_sol(a), y1),
            (470, _sprite("copa_rede", 204, 86, rede), y2),
            (160, toalha(z, (224, 172, 130), a), y2), (880, toalha(l, (150, 100, 70), v), y2),
            (1250, toalha(a, (240, 200, 160), z), y2),
            (220, guarda_sol(v), y3), (610, guarda_sol(a), y3), (960, guarda_sol(l), y3),
            (1460, guarda_sol(z), y3),
            (20, _sprite("copa_castelo", 46, 30, castelo), y3 + 2),
            (780, _sprite("copa_pranchas", 56, 90, pranchas), y3),
            (1180, _sprite("copa_isopor", 50, 28, isopor), y3 + 2),
            (380, toalha(v, (190, 140, 100), l), y3 + 2)]


def _perto_copacabana():
    def coqueiro(semente):
        def pintar(s):
            rnd = random.Random(semente)
            curva = rnd.choice([-1, 1]) * rnd.uniform(18, 30)
            base_x = 75 - curva * 0.5
            pts = [(base_x + curva * (i / 13) ** 1.6, 200 - i * 12) for i in range(14)]
            pygame.draw.ellipse(s, (120, 95, 60, 70), (base_x - 34, 192, 68, 8))
            for i in range(13):
                larg = 11 - i * 0.4
                pygame.draw.line(s, (146, 106, 66), pts[i], pts[i + 1], int(larg))
                pygame.draw.line(s, (112, 80, 50), (pts[i][0] - larg / 2, pts[i][1]),
                                 (pts[i][0] + larg / 2, pts[i][1]), 1)
            tx, ty = pts[-1]
            for ang in (-172, -140, -104, -70, -36, -6, 200, 20):  # folhas caindo em arco
                a = math.radians(ang)
                p1 = (tx + math.cos(a) * 34, ty + math.sin(a) * 30 - 8)
                p2 = (tx + math.cos(a) * 66, ty + math.sin(a) * 36 + 22)
                arco = [((1 - u) ** 2 * tx + 2 * (1 - u) * u * p1[0] + u * u * p2[0],
                         (1 - u) ** 2 * ty + 2 * (1 - u) * u * p1[1] + u * u * p2[1]) for u in
                        [i / 9 for i in range(10)]]
                for i, (x, y) in enumerate(arco[1:], 1):  # folíolos pendurados
                    comp = 13 - abs(i - 5) * 1.6
                    pygame.draw.line(s, (40, 128, 62), (x, y), (x + math.cos(a) * 3, y + comp), 2)
                pygame.draw.lines(s, (34, 110, 54), False, arco, 4)
                pygame.draw.lines(s, (92, 170, 84), False, arco, 1)
            for dx, dy in ((-6, 6), (5, 8), (0, 12)):
                pygame.draw.circle(s, (110, 78, 40), (int(tx + dx), int(ty + dy)), 5)
        return _sprite(("coqueiro", semente), 150, 202, pintar)

    def quiosque(s):
        pygame.draw.ellipse(s, (120, 95, 60, 70), (4, 112, 162, 8))
        pygame.draw.rect(s, (248, 246, 238), (20, 50, 130, 68))
        pygame.draw.rect(s, (150, 104, 62), (20, 92, 130, 26))          # balcão de madeira
        for x in range(20, 150, 13):
            pygame.draw.line(s, (120, 82, 48), (x, 92), (x, 118), 1)
        pygame.draw.rect(s, (46, 56, 66), (30, 58, 110, 30))           # janela do balcão
        for i, x in enumerate(range(38, 132, 16)):                      # cocos e garrafas
            if i % 2 == 0:
                pygame.draw.circle(s, (70, 150, 70), (x, 80), 7)
            else:
                pygame.draw.rect(s, (230, 190, 60), (x - 3, 70, 6, 16), border_radius=2)
        pygame.draw.rect(s, (200, 200, 195), (16, 88, 138, 5))
        for i in range(11):                                             # toldo listrado
            cor = (36, 150, 92) if i % 2 == 0 else (250, 250, 250)
            x0, x1 = 8 + i * 14, 8 + (i + 1) * 14
            t0, t1 = 20 + i * 130 / 11, 20 + (i + 1) * 130 / 11
            pygame.draw.polygon(s, cor, [(t0, 30), (t1, 30), (x1, 50), (x0, 50)])
            pygame.draw.circle(s, cor, (int((x0 + x1) / 2), 50), 7)
        pygame.draw.rect(s, (250, 215, 70), (38, 6, 94, 22), border_radius=4)
        pygame.draw.rect(s, (150, 104, 62), (38, 6, 94, 22), 2, border_radius=4)
        t = _fonte_placa(18).render("COCO GELADO", True, (60, 90, 50))
        s.blit(t, t.get_rect(center=(85, 17)))
        for x in (42, 122):                                             # banquinhos
            pygame.draw.rect(s, (220, 70, 60), (x, 98, 14, 5), border_radius=2)
            pygame.draw.line(s, (90, 90, 90), (x + 7, 103), (x + 7, 118), 2)
        pygame.draw.polygon(s, (60, 60, 60), [(154, 118), (160, 92), (168, 118)])  # cavalete
        pygame.draw.rect(s, (245, 245, 235), (156, 98, 9, 12))

    def posto(s):
        pygame.draw.ellipse(s, (120, 95, 60, 70), (6, 152, 70, 8))
        for x in (20, 56):
            pygame.draw.rect(s, (225, 225, 220), (x, 70, 6, 88))
        pygame.draw.line(s, (200, 200, 195), (22, 150), (60, 78), 3)    # travessas
        pygame.draw.line(s, (200, 200, 195), (60, 150), (22, 78), 3)
        pygame.draw.rect(s, (200, 200, 195), (8, 62, 66, 8))
        pygame.draw.rect(s, (250, 250, 245), (14, 24, 54, 38))
        pygame.draw.rect(s, (240, 120, 40), (14, 24, 54, 9))
        pygame.draw.rect(s, (110, 170, 210), (24, 38, 34, 12))
        pygame.draw.rect(s, (90, 90, 90), (6, 18, 70, 6))
        pygame.draw.line(s, (120, 120, 120), (66, 18), (66, 0), 2)
        pygame.draw.polygon(s, (220, 40, 40), [(66, 0), (80, 4), (66, 9)])
        t = _fonte_placa(14).render("POSTO 6", True, (60, 60, 60))
        s.blit(t, t.get_rect(center=(41, 56)))
        for y in range(76, 156, 12):                                    # escada
            pygame.draw.line(s, (170, 170, 165), (2, y), (12, y), 2)
        pygame.draw.line(s, (170, 170, 165), (2, 70), (2, 156), 2)
        pygame.draw.line(s, (170, 170, 165), (12, 70), (12, 156), 2)

    return [(60, coqueiro(1), Y_CHAO), (290, _sprite("copa_quiosque", 172, 122, quiosque), Y_CHAO),
            (540, coqueiro(2), Y_CHAO), (640, coqueiro(5), Y_CHAO),
            (860, _sprite("copa_posto", 82, 160, posto), Y_CHAO), (1010, coqueiro(3), Y_CHAO),
            (1200, _sprite("copa_quiosque", 172, 122, quiosque), Y_CHAO), (1420, coqueiro(4), Y_CHAO)]


def _props_copacabana():
    def poste(s):
        pygame.draw.rect(s, (70, 90, 84), (33, 20, 5, 150))
        pygame.draw.rect(s, (60, 78, 72), (30, 150, 11, 20))
        pygame.draw.lines(s, (70, 90, 84), False, [(8, 26), (20, 14), (35, 18), (50, 14), (62, 26)], 4)
        halo = _brilho(16, (255, 240, 180), 70)
        for x in (8, 62):
            s.blit(halo, (x - 16, 12))
            pygame.draw.ellipse(s, (255, 244, 200), (x - 6, 24, 12, 8))

    def banco(s):
        for y, cor in ((2, (170, 118, 70)), (9, (150, 102, 60)), (20, (170, 118, 70))):
            pygame.draw.rect(s, cor, (2, y, 60, 5), border_radius=2)
        for x in (8, 54):
            pygame.draw.line(s, (60, 60, 60), (x, 2), (x, 34), 3)
        pygame.draw.line(s, (60, 60, 60), (4, 26), (60, 26), 2)

    def lixeira(s):
        pygame.draw.line(s, (90, 90, 90), (11, 0), (11, 38), 3)
        pygame.draw.rect(s, (240, 130, 40), (2, 6, 18, 22), border_radius=4)
        pygame.draw.rect(s, (200, 100, 30), (2, 6, 18, 5), border_radius=3)

    def bicicleta(s):
        for x in (12, 44):
            pygame.draw.circle(s, (40, 40, 40), (x, 26), 11, 2)
        pygame.draw.lines(s, (240, 130, 40), False, [(12, 26), (24, 10), (40, 10), (44, 26), (28, 26), (24, 10)], 3)
        pygame.draw.line(s, (40, 40, 40), (20, 6), (28, 6), 3)
        pygame.draw.line(s, (40, 40, 40), (40, 10), (38, 2), 2)

    return [_sprite("copa_poste", 70, 170, poste), _sprite("copa_banco", 64, 36, banco),
            _sprite("copa_poste", 70, 170, poste), _sprite("copa_lixeira", 22, 38, lixeira),
            _sprite("copa_poste", 70, 170, poste), _sprite("copa_bike", 58, 38, bicicleta)]


def _superficies_copacabana():
    """Cria (uma vez só) céu, mar, ladrilhos e as listas de objetos de Copacabana."""
    if _cache_copa:
        return _cache_copa
    c = _cache_copa
    c["ceu"] = _degrade(LARGURA, Y_HORIZONTE, [(0, (46, 132, 222)), (0.65, (132, 196, 240)), (1, (222, 236, 244))])
    c["mar"] = _degrade(LARGURA, Y_AREIA - Y_HORIZONTE,
                        [(0, (18, 84, 156)), (0.45, (26, 132, 190)), (1, (96, 204, 212))])

    # calçadão: faixas onduladas pretas sobre pedra branca.
    # O período da onda é igual a TILE, então os ladrilhos emendam sem costura.
    piso = pygame.Surface((TILE, TILE))
    piso.fill((245, 242, 232))
    for faixa in range(-1, 3):
        base = faixa * TILE / 2 + TILE / 4
        cima = [(x, base + math.sin(2 * math.pi * x / TILE) * TILE / 6) for x in range(TILE + 1)]
        baixo = [(x, y + TILE / 4) for x, y in reversed(cima)]
        pygame.draw.polygon(piso, (30, 30, 30), cima + baixo)
    rnd = random.Random(1)
    for _ in range(26):  # pedrinhas portuguesas
        x, y = rnd.randint(0, TILE - 2), rnd.randint(4, TILE - 2)
        cor = piso.get_at((x, y))[:3]
        piso.set_at((x, y), _escurecer(cor, 0.12) if cor[0] > 100 else _clarear(cor, 0.18))
    pygame.draw.rect(piso, (206, 200, 186), (0, 0, TILE, 4))  # meio-fio
    pygame.draw.line(piso, (168, 162, 150), (0, 4), (TILE, 4), 1)
    c["piso"] = piso

    terra = pygame.Surface((TILE, TILE))
    terra.fill((120, 95, 70))
    for _ in range(14):
        pygame.draw.circle(terra, rnd.choice([(100, 78, 58), (134, 108, 80)]),
                           (rnd.randint(2, TILE - 3), rnd.randint(2, TILE - 3)), rnd.randint(1, 3))
    c["terra"] = terra

    def textura_areia(s):
        rnd2 = random.Random(3)
        for _ in range(900):
            x, y = rnd2.randint(0, s.get_width() - 1), rnd2.randint(0, s.get_height() - 1)
            s.set_at((x, y), rnd2.choice([(250, 232, 186, 255), (220, 194, 140, 255)]))
        for i in range(14):  # pegadas
            x, y = 80 + i * 22, 30 + (i % 2) * 7 + int(math.sin(i / 3) * 8)
            pygame.draw.ellipse(s, (214, 188, 136), (x, y, 8, 4))
        for x in range(0, s.get_width(), 130):  # ondulações da areia
            pygame.draw.arc(s, (226, 200, 146), (x, 10 + (x // 130 % 3) * 16, 90, 14), 0.2, 2.9, 1)

    c["areia"] = [(0, _sprite("copa_areia", 1040, Y_CHAO - Y_AREIA, textura_areia), Y_CHAO)]
    c["morros"] = _morros_copacabana()
    c["barcos"] = _barcos_copacabana()
    c["praia"] = _praia_copacabana()
    c["perto"] = _perto_copacabana()
    c["props"] = _props_copacabana()
    c["nuvens"] = _camada_nuvens("nuvens_copa", (255, 255, 255), 230, 60, 170)
    return c


def desenhar_mar(tela, cam_x, t, sup):
    tela.blit(sup["mar"], (0, Y_HORIZONTE))
    desenhar_camada(tela, cam_x, 0.12, 1300, sup["barcos"], desloc=t * 0.004)
    sol_x = LARGURA - 140
    for i in range(34):  # reflexo do sol cintilando na água
        if math.sin(t / 180 + i * 1.7) > 0.1:
            y = Y_HORIZONTE + 3 + (i * 17) % 96
            abre = 0.3 + (y - Y_HORIZONTE) / 90
            x = sol_x + ((i * 37) % 120 - 60) * abre
            pygame.draw.line(tela, (255, 246, 200), (x, y), (x + 6 + i % 9, y), 2)
    for i, y in enumerate(range(Y_HORIZONTE + 14, Y_AREIA - 10, 22)):  # cristas das ondas
        for x in _repetir(cam_x, 0.15 + 0.05 * i, 120):
            dx = x + math.sin(t / 700 + i) * 20
            pygame.draw.arc(tela, (224, 242, 250), (dx, y, 40 + i * 4, 12), 0, math.pi, 2)
    # areia molhada e espuma que vai e vem
    vai_vem = math.sin(t / 900) * 6
    pygame.draw.rect(tela, (206, 184, 138), (0, Y_AREIA - 4, LARGURA, 20))
    borda = [(x, Y_AREIA - 6 + vai_vem + math.sin(x / 38 + t / 500) * 4) for x in range(0, LARGURA + 25, 24)]
    pygame.draw.polygon(tela, (96, 204, 212), [(0, Y_AREIA - 14)] + borda + [(LARGURA, Y_AREIA - 14)])
    pygame.draw.lines(tela, (244, 252, 252), False, borda, 5)
    pygame.draw.lines(tela, (214, 240, 244), False, [(x, y - 7) for x, y in borda], 2)


def desenhar_fundo_copacabana(tela, cam_x, nivel=None):
    sup = _superficies_copacabana()
    t = pygame.time.get_ticks()
    tela.blit(sup["ceu"], (0, 0))
    sol = (LARGURA - 140, 80)
    halo = _brilho(110, (255, 244, 190), 120)
    tela.blit(halo, (sol[0] - 110, sol[1] - 110))
    pygame.draw.circle(tela, (255, 240, 170), sol, 36)
    pygame.draw.circle(tela, (255, 250, 215), sol, 28)
    desenhar_camada(tela, cam_x, 0.04, 1700, sup["nuvens"], desloc=t * 0.006)
    desenhar_passaros(tela, t, 5, (70, 80, 95), 60)
    desenhar_camada(tela, cam_x, 0.08, 2500, sup["morros"])
    desenhar_mar(tela, cam_x, t, sup)
    pygame.draw.rect(tela, (238, 214, 160), (0, Y_AREIA + 14, LARGURA, Y_CHAO - Y_AREIA - 14))
    desenhar_camada(tela, cam_x, 0.5, 1040, sup["areia"])
    desenhar_camada(tela, cam_x, 0.5, 1560, sup["praia"])
    desenhar_camada(tela, cam_x, 0.7, 1560, sup["perto"])
    pygame.draw.rect(tela, (60, 45, 35), (0, Y_CHAO, LARGURA, ALTURA - Y_CHAO))  # fundo dos buracos
    desenhar_props_chao(tela, nivel, cam_x, 4, sup["props"])


# ---------------- CENÁRIO: AVENIDA PAULISTA (SÃO PAULO) ----------------
Y_RUA = 392              # topo do asfalto (atrás da calçada)
CICLO_SP = 1600          # largura das camadas de prédios, que se repetem
_cache_sp = {}


def _pintar_predios(s, semente, alt_min, alt_max, paleta, detalhado):
    """Enche s com uma fileira de prédios. detalhado=True põe janelas, letreiros, lojas etc."""
    rnd = random.Random(semente)
    largura, base = s.get_size()
    x = 0
    while x < largura - 40:
        w = min(rnd.randint(60, 130), largura - x)
        h = rnd.randint(alt_min, alt_max)
        topo = base - h
        cor = rnd.choice(paleta)
        corpo = pygame.Rect(x, topo, w - 6, h)
        vidro = detalhado and rnd.random() < 0.22
        if vidro:  # torre espelhada
            for i in range(h):
                k = i / h
                s.fill((int(70 + 40 * k), int(105 + 40 * k), int(140 + 30 * k)), (x, topo + i, w - 6, 1))
            for jx in range(x + 10, x + w - 8, 12):
                pygame.draw.line(s, (130, 165, 190), (jx, topo), (jx, base), 1)
            for jy in range(topo + 14, base, 14):
                pygame.draw.line(s, (130, 165, 190), (x, jy), (x + w - 7, jy), 1)
            pygame.draw.polygon(s, (170, 200, 220, 70), [(x + 4, topo + 6), (x + 18, topo + 6), (x + 4, topo + 60)])
        else:
            pygame.draw.rect(s, cor, corpo)
            pygame.draw.rect(s, _escurecer(cor, 0.16), (corpo.right - 7, topo, 7, h))  # lado na sombra
            if detalhado:
                apagada = _escurecer(cor, 0.30)
                for jy in range(topo + 10, base - 26, 17):
                    for jx in range(x + 8, corpo.right - 14, 13):
                        sorte = rnd.random()
                        jan = (252, 222, 130) if sorte < 0.20 else (190, 225, 255) if sorte < 0.25 else apagada
                        pygame.draw.rect(s, jan, (jx, jy, 7, 10))
                    pygame.draw.line(s, _clarear(cor, 0.10), (x, jy + 12), (corpo.right - 8, jy + 12), 1)
            else:
                for jy in range(topo + 8, base, 9):  # só o desenho dos andares, bem de leve
                    pygame.draw.line(s, _clarear(cor, 0.08), (x + 3, jy), (corpo.right - 4, jy), 1)

        # --- telhado
        sorte = rnd.random()
        meio = x + (w - 6) // 2
        if sorte < 0.25:      # recuo no topo
            pygame.draw.rect(s, cor, (x + 10, topo - 14, w - 26, 14))
        elif sorte < 0.42:    # antena
            pygame.draw.line(s, _escurecer(cor, 0.2), (meio, topo), (meio, topo - 30), 2)
            if detalhado:
                pygame.draw.circle(s, (255, 70, 60), (meio, topo - 30), 2)
        elif sorte < 0.60 and detalhado:  # caixa d'água
            pygame.draw.rect(s, _escurecer(cor, 0.25), (meio - 12, topo - 16, 24, 12))
            for px in (meio - 9, meio + 8):
                pygame.draw.line(s, _escurecer(cor, 0.35), (px, topo - 4), (px, topo), 2)
        elif sorte < 0.72 and detalhado and w > 80:  # outdoor
            cor_out = rnd.choice([(230, 70, 80), (250, 200, 60), (60, 170, 220), (120, 200, 120)])
            for px in (meio - 20, meio + 20):
                pygame.draw.line(s, (60, 60, 65), (px, topo), (px, topo - 10), 2)
            pygame.draw.rect(s, cor_out, (meio - 30, topo - 36, 60, 26))
            pygame.draw.rect(s, (250, 250, 250), (meio - 30, topo - 36, 60, 26), 2)
            pygame.draw.circle(s, (255, 255, 255), (meio - 14, topo - 23), 7)
            pygame.draw.rect(s, (255, 255, 255), (meio, topo - 28, 22, 4))
            pygame.draw.rect(s, (255, 255, 255), (meio, topo - 20, 16, 4))

        if detalhado and not vidro:
            if rnd.random() < 0.30 and h > 120:  # letreiro luminoso vertical
                palavra = rnd.choice(["HOTEL", "BAR", "CINE", "CAFE"])
                cor_l = rnd.choice([(255, 90, 160), (90, 230, 255), (255, 210, 80)])
                lx = corpo.right - 22
                halo = _brilho(22, cor_l, 60)
                fonte = _fonte_placa(15)
                pygame.draw.rect(s, (30, 30, 40), (lx, topo + 18, 13, len(palavra) * 12 + 6))
                for i, letra in enumerate(palavra):
                    s.blit(halo, (lx - 16, topo + 6 + i * 12))
                    img = fonte.render(letra, True, cor_l)
                    s.blit(img, img.get_rect(center=(lx + 6, topo + 27 + i * 12)))
            if rnd.random() < 0.55:  # loja no térreo com toldo
                cor_t = rnd.choice([(190, 50, 50), (40, 110, 80), (40, 80, 150), (210, 140, 40)])
                pygame.draw.rect(s, (252, 226, 160), (x + 6, base - 20, w - 18, 20))
                for vx in range(x + 14, corpo.right - 10, 16):
                    pygame.draw.line(s, (120, 100, 70), (vx, base - 20), (vx, base), 1)
                pygame.draw.rect(s, cor_t, (x + 2, base - 27, w - 10, 8))
        x += w


def _desenhar_torre_tv(sup, x, base):
    """Torre de transmissão treliçada, listrada de vermelho e branco."""
    altura = 300
    for i in range(10):
        y0, y1 = base - i * altura // 10, base - (i + 1) * altura // 10
        l0, l1 = 22 - i * 2, 22 - (i + 1) * 2
        cor = (210, 60, 50) if i % 2 == 0 else (235, 235, 235)
        pygame.draw.polygon(sup, cor, [(x - l0, y0), (x + l0, y0), (x + l1, y1), (x - l1, y1)], 3)
        pygame.draw.line(sup, cor, (x - l0, y0), (x + l1, y1), 2)
        pygame.draw.line(sup, cor, (x + l0, y0), (x - l1, y1), 2)
    pygame.draw.line(sup, (200, 60, 50), (x, base - altura), (x, base - altura - 44), 3)
    sup.blit(_brilho(10, (255, 60, 50), 160), (x - 10, base - altura - 54))


def _veiculos_sp():
    def carro(cor):
        def pintar(s):
            pygame.draw.rect(s, cor, (0, 14, 84, 15), border_radius=5)
            pygame.draw.polygon(s, cor, [(16, 15), (26, 2), (56, 2), (68, 15)])
            pygame.draw.polygon(s, (150, 195, 225), [(21, 14), (28, 5), (40, 5), (40, 14)])
            pygame.draw.polygon(s, (150, 195, 225), [(44, 14), (44, 5), (54, 5), (62, 14)])
            pygame.draw.rect(s, _escurecer(cor, 0.25), (0, 24, 84, 5), border_radius=3)
            pygame.draw.rect(s, (255, 240, 170), (78, 16, 6, 5), border_radius=2)   # farol
            pygame.draw.rect(s, (220, 40, 40), (0, 16, 4, 5), border_radius=2)       # lanterna
            for rx in (18, 64):
                pygame.draw.circle(s, (25, 25, 28), (rx, 29), 7)
                pygame.draw.circle(s, (170, 170, 175), (rx, 29), 3)
        return _sprite(("sp_carro", cor), 84, 37, pintar)

    def onibus(s):
        pygame.draw.rect(s, (236, 236, 240), (0, 2, 170, 36), border_radius=6)
        pygame.draw.rect(s, (200, 40, 50), (0, 24, 170, 10))
        pygame.draw.rect(s, (60, 60, 70), (0, 34, 170, 5), border_radius=3)
        for x in range(8, 150, 22):
            pygame.draw.rect(s, (120, 170, 205), (x, 7, 18, 13), border_radius=2)
        pygame.draw.rect(s, (90, 130, 160), (150, 7, 16, 18), border_radius=2)       # para-brisa
        pygame.draw.rect(s, (255, 190, 60), (128, 3, 34, 4))                         # letreiro
        pygame.draw.rect(s, (255, 240, 170), (165, 28, 5, 5))
        for rx in (30, 136):
            pygame.draw.circle(s, (25, 25, 28), (rx, 39), 8)
            pygame.draw.circle(s, (170, 170, 175), (rx, 39), 3)

    def moto(s):
        for rx in (8, 38):
            pygame.draw.circle(s, (25, 25, 28), (rx, 24), 7)
        pygame.draw.lines(s, (40, 40, 45), False, [(8, 24), (20, 14), (34, 14), (38, 24)], 4)
        pygame.draw.rect(s, (230, 60, 50), (16, 2, 12, 12), border_radius=3)         # baú de entrega
        pygame.draw.circle(s, (240, 200, 60), (30, 4), 5)                             # capacete
        pygame.draw.line(s, (40, 60, 120), (30, 8), (26, 16), 5)

    def com_reflexo(img):  # o asfalto molhado espelha o veículo
        ref = pygame.transform.flip(img, False, True)
        ref = pygame.transform.scale(ref, (img.get_width(), 9))
        ref.set_alpha(60)
        return img, pygame.transform.flip(img, True, False), ref

    cores = [(200, 50, 50), (240, 240, 240), (50, 90, 180), (240, 200, 40), (60, 60, 66), (30, 130, 110)]
    frota = [com_reflexo(carro(c)) for c in cores]
    frota.append(com_reflexo(_sprite("sp_onibus", 170, 48, onibus)))
    frota.append(com_reflexo(_sprite("sp_moto", 46, 32, moto)))
    # (índice do veículo, pista 0=de trás/1=da frente, posição inicial, velocidade)
    return frota, [(0, 1, 0, 0.13), (6, 0, 300, 0.07), (1, 0, 760, 0.10), (2, 1, 520, 0.11),
                   (7, 1, 900, 0.19), (3, 0, 1150, 0.09), (4, 1, 1240, 0.12), (5, 0, 80, 0.11)]


def _perto_sp():
    def museu(s):  # museu vermelho suspenso por dois pórticos, com o vão livre embaixo
        v, vs = (204, 44, 44), (160, 30, 34)
        pygame.draw.rect(s, (150, 150, 152), (0, 150, 340, 10))                       # esplanada
        for px in (8, 310):
            pygame.draw.rect(s, v, (px, 0, 22, 152))
            pygame.draw.rect(s, vs, (px + 16, 0, 6, 152))
        pygame.draw.rect(s, v, (8, 0, 324, 18))
        pygame.draw.rect(s, vs, (8, 14, 324, 4))
        for i in range(58):                                                           # caixa de vidro
            k = i / 58
            s.fill((int(52 + 30 * k), int(64 + 36 * k), int(80 + 40 * k)), (30, 20 + i, 280, 1))
        for jx in range(30, 311, 20):
            pygame.draw.line(s, (120, 132, 148), (jx, 20), (jx, 78), 2)
        pygame.draw.line(s, (120, 132, 148), (30, 48), (310, 48), 2)
        pygame.draw.polygon(s, (190, 210, 225, 60), [(40, 22), (90, 22), (50, 76), (40, 76)])
        pygame.draw.rect(s, v, (8, 78, 324, 9))
        rnd = random.Random(9)
        for i in range(9):                                                            # gente no vão livre
            x = 50 + i * 28 + rnd.randint(-6, 6)
            cor = rnd.choice([(60, 70, 90), (120, 60, 60), (70, 100, 80), (90, 80, 110)])
            pygame.draw.rect(s, cor, (x, 136, 6, 12), border_radius=2)
            pygame.draw.circle(s, (220, 180, 150), (x + 3, 132), 3)

    def arvore(semente):
        def pintar(s):
            rnd = random.Random(semente)
            pygame.draw.rect(s, (110, 110, 112), (38, 128, 44, 6))                    # canteiro
            pygame.draw.rect(s, (86, 62, 44), (55, 60, 9, 70))
            pygame.draw.line(s, (86, 62, 44), (59, 80), (40, 56), 5)
            pygame.draw.line(s, (86, 62, 44), (60, 74), (82, 52), 5)
            for cor, n, raio in (((36, 92, 52), 14, 22), ((54, 122, 62), 12, 18), ((84, 150, 78), 8, 11)):
                for _ in range(n):
                    pygame.draw.circle(s, cor, (rnd.randint(26, 94), rnd.randint(18, 66)), raio - rnd.randint(0, 5))
        return _sprite(("sp_arvore", semente), 120, 134, pintar)

    def ponto_onibus(s):
        pygame.draw.rect(s, (70, 76, 84), (0, 6, 130, 6), border_radius=3)            # cobertura
        for x in (6, 120):
            pygame.draw.rect(s, (70, 76, 84), (x, 10, 4, 74))
        pygame.draw.rect(s, (170, 205, 225, 90), (10, 14, 72, 52))                    # vidro
        pygame.draw.rect(s, (70, 76, 84), (10, 14, 72, 52), 2)
        pygame.draw.rect(s, (252, 240, 200), (88, 14, 30, 56))                        # painel aceso
        pygame.draw.rect(s, (220, 70, 80), (92, 18, 22, 20))
        pygame.draw.rect(s, (60, 60, 70), (92, 44, 22, 4))
        pygame.draw.rect(s, (60, 60, 70), (92, 52, 16, 4))
        pygame.draw.rect(s, (90, 96, 104), (16, 62, 60, 5))                           # banco
        pygame.draw.rect(s, (40, 90, 180), (56, 0, 30, 8), border_radius=2)
        for x, cor in ((24, (120, 60, 70)), (44, (60, 80, 110))):                     # gente esperando
            pygame.draw.rect(s, cor, (x, 44, 9, 20), border_radius=3)
            pygame.draw.circle(s, (224, 184, 150), (x + 4, 39), 5)

    def banca(s):
        pygame.draw.rect(s, (40, 110, 80), (6, 22, 90, 56))
        pygame.draw.rect(s, (30, 86, 62), (0, 14, 102, 10), border_radius=3)
        pygame.draw.rect(s, (46, 52, 60), (12, 28, 78, 34))
        rnd = random.Random(4)
        for linha in range(3):                                                        # revistas
            for x in range(14, 86, 9):
                cor = rnd.choice([(230, 70, 70), (250, 210, 70), (70, 150, 230), (240, 240, 240), (120, 200, 120)])
                pygame.draw.rect(s, cor, (x, 30 + linha * 11, 7, 9))
        t = _fonte_placa(15).render("JORNAIS", True, (240, 240, 230))
        s.blit(t, t.get_rect(center=(51, 19)))

    def orelhao(s):
        pygame.draw.rect(s, (90, 90, 96), (13, 26, 4, 40))
        pygame.draw.ellipse(s, (240, 130, 30), (0, 0, 30, 34))
        pygame.draw.ellipse(s, (60, 110, 190), (4, 8, 22, 26))
        pygame.draw.rect(s, (50, 50, 56), (10, 14, 10, 14), border_radius=2)

    def semaforo(s):
        pygame.draw.rect(s, (60, 62, 68), (10, 20, 5, 110))
        pygame.draw.rect(s, (30, 30, 34), (4, 0, 17, 44), border_radius=4)
        s.blit(_brilho(14, (80, 255, 120), 90), (-2, 20))
        for y, cor in ((8, (90, 30, 30)), (21, (90, 80, 30)), (34, (80, 255, 120))):
            pygame.draw.circle(s, cor, (12, y), 5)

    def placa_rua(s):
        pygame.draw.rect(s, (90, 90, 96), (58, 20, 4, 90))
        pygame.draw.rect(s, (30, 70, 160), (0, 0, 120, 24), border_radius=4)
        pygame.draw.rect(s, (255, 255, 255), (2, 2, 116, 20), 1, border_radius=3)
        t = _fonte_placa(18).render("AV. PAULISTA", True, (255, 255, 255))
        s.blit(t, t.get_rect(center=(60, 12)))

    def poste(s):
        s.blit(_brilho(34, (255, 232, 160), 90), (20, -10))
        pygame.draw.rect(s, (52, 54, 60), (10, 24, 5, 116))
        pygame.draw.lines(s, (52, 54, 60), False, [(12, 30), (20, 22), (52, 22)], 4)
        pygame.draw.ellipse(s, (255, 240, 190), (42, 20, 22, 9))

    return [(40, arvore(1), Y_RUA), (190, _sprite("sp_poste", 74, 140, poste), Y_RUA),
            (270, _sprite("sp_banca", 102, 78, banca), Y_RUA), (410, arvore(2), Y_RUA),
            (560, _sprite("sp_museu", 340, 160, museu), Y_RUA),
            (930, _sprite("sp_semaforo", 26, 130, semaforo), Y_RUA),
            (980, _sprite("sp_placa", 120, 110, placa_rua), Y_RUA), (1090, arvore(3), Y_RUA),
            (1230, _sprite("sp_ponto", 130, 84, ponto_onibus), Y_RUA),
            (1390, _sprite("sp_poste", 74, 140, poste), Y_RUA),
            (1470, _sprite("sp_orelhao", 30, 66, orelhao), Y_RUA), (1540, arvore(4), Y_RUA)]


def _props_sp():
    def lixeira(s):
        pygame.draw.rect(s, (70, 76, 84), (2, 6, 20, 26), border_radius=3)
        pygame.draw.rect(s, (50, 56, 64), (0, 2, 24, 6), border_radius=2)
        for x in (7, 12, 17):
            pygame.draw.line(s, (100, 106, 114), (x, 12), (x, 28), 1)

    def hidrante(s):
        pygame.draw.rect(s, (210, 50, 44), (5, 8, 12, 22), border_radius=3)
        pygame.draw.circle(s, (210, 50, 44), (11, 8), 6)
        pygame.draw.rect(s, (170, 36, 32), (0, 14, 22, 5), border_radius=2)
        pygame.draw.rect(s, (170, 36, 32), (3, 28, 16, 4))

    def canteiro(s):
        pygame.draw.rect(s, (128, 128, 126), (0, 22, 60, 14), border_radius=2)
        for x, cor in ((12, (52, 120, 62)), (30, (40, 100, 54)), (46, (70, 140, 74))):
            pygame.draw.circle(s, cor, (x, 16), 12)
        for x, cor in ((10, (250, 210, 70)), (26, (240, 110, 130)), (40, (250, 250, 250)), (50, (250, 210, 70))):
            pygame.draw.circle(s, cor, (x, 12), 3)

    def cone(s):
        pygame.draw.polygon(s, (240, 120, 40), [(4, 26), (18, 26), (12, 2), (10, 2)])
        pygame.draw.rect(s, (250, 250, 250), (7, 12, 8, 4))
        pygame.draw.rect(s, (60, 60, 60), (0, 26, 22, 4))

    def poste_placa(s):
        pygame.draw.rect(s, (90, 92, 98), (12, 14, 4, 86))
        pygame.draw.circle(s, (250, 250, 250), (14, 14), 13)
        pygame.draw.circle(s, (220, 40, 40), (14, 14), 13, 4)
        t = _fonte_placa(18).render("E", True, (30, 30, 30))
        s.blit(t, t.get_rect(center=(14, 15)))
        pygame.draw.line(s, (220, 40, 40), (5, 5), (23, 23), 3)

    return [_sprite("sp_lixeira", 24, 32, lixeira), _sprite("sp_canteiro", 60, 36, canteiro),
            _sprite("sp_hidrante", 22, 32, hidrante), _sprite("sp_poste_placa", 28, 100, poste_placa),
            _sprite("sp_canteiro", 60, 36, canteiro), _sprite("sp_cone", 22, 30, cone)]


def _superficies_sp():
    if _cache_sp:
        return _cache_sp
    c = _cache_sp
    c["ceu"] = _degrade(LARGURA, Y_RUA, [(0, (96, 106, 126)), (0.55, (156, 162, 176)), (1, (214, 200, 186))])

    def longe(s):
        _pintar_predios(s, 7, 140, 300, [(146, 152, 168), (156, 160, 174), (138, 146, 164)], False)
        _desenhar_torre_tv(s, 1150, Y_RUA)

    def meio(s):
        _pintar_predios(s, 21, 90, 240, [(92, 98, 114), (112, 100, 96), (86, 104, 108), (104, 104, 120),
                                         (120, 112, 100)], True)

    def nevoa(s):  # poluição clara perto do chão, entre as camadas de prédios
        for y in range(s.get_height()):
            s.fill((220, 214, 206, int(120 * (y / s.get_height()) ** 2)), (0, y, s.get_width(), 1))

    c["longe"] = [(0, _sprite("sp_longe", CICLO_SP, Y_RUA, longe), Y_RUA)]
    c["meio"] = [(0, _sprite("sp_meio", CICLO_SP, Y_RUA, meio), Y_RUA)]
    c["nevoa"] = _sprite("sp_nevoa", LARGURA, 220, nevoa)
    c["nuvens"] = _camada_nuvens("nuvens_sp", (176, 180, 190), 200, 50, 150, n=9)
    c["perto"] = _perto_sp()
    c["props"] = _props_sp()
    c["frota"], c["transito"] = _veiculos_sp()

    def asfalto(s):
        s.fill((58, 58, 64))
        rnd = random.Random(2)
        for _ in range(60):  # brilho do asfalto molhado
            x, y = rnd.randint(0, s.get_width() - 40), rnd.randint(4, s.get_height() - 3)
            pygame.draw.line(s, (78, 80, 90), (x, y), (x + rnd.randint(10, 40), y), 1)
        for x in range(430, 500, 13):  # faixa de pedestres
            pygame.draw.rect(s, (226, 226, 226), (x, 3, 8, s.get_height() - 6))
        for x in range(0, s.get_width(), 80):  # faixa amarela tracejada
            if not 400 < x < 500:
                pygame.draw.rect(s, (230, 200, 60), (x, 19, 40, 3))
        pygame.draw.circle(s, (44, 44, 50), (760, 30), 7)  # bueiro
        pygame.draw.circle(s, (70, 70, 76), (760, 30), 7, 1)
        pygame.draw.rect(s, (120, 120, 124), (0, 0, s.get_width(), 3))  # guia do outro lado

    c["rua"] = [(0, _sprite("sp_rua", 960, Y_CHAO - Y_RUA, asfalto), Y_CHAO)]

    calcada = pygame.Surface((TILE, TILE))  # placas de concreto com detalhe preto
    calcada.fill((178, 178, 172))
    for i in range(0, TILE, TILE // 2):
        pygame.draw.line(calcada, (140, 140, 135), (i, 0), (i, TILE), 2)
        pygame.draw.line(calcada, (140, 140, 135), (0, i), (TILE, i), 2)
    meio_t = TILE // 2
    pygame.draw.polygon(calcada, (60, 60, 60), [(meio_t, 8), (TILE - 8, meio_t), (meio_t, TILE - 8), (8, meio_t)])
    pygame.draw.polygon(calcada, (236, 236, 230), [(meio_t, 16), (TILE - 16, meio_t), (meio_t, TILE - 16), (16, meio_t)])
    pygame.draw.rect(calcada, (120, 120, 118), (0, 0, TILE, 5))  # meio-fio
    pygame.draw.line(calcada, (96, 96, 94), (0, 5), (TILE, 5), 1)
    c["calcada"] = calcada

    subsolo = pygame.Surface((TILE, TILE))
    subsolo.fill((80, 80, 86))
    rnd = random.Random(6)
    for _ in range(12):
        pygame.draw.circle(subsolo, rnd.choice([(66, 66, 72), (92, 92, 98)]),
                           (rnd.randint(3, TILE - 4), rnd.randint(3, TILE - 4)), rnd.randint(1, 3))
    pygame.draw.line(subsolo, (60, 60, 66), (0, 30), (TILE, 30), 3)  # cano
    c["subsolo"] = subsolo

    fachada = pygame.Surface((TILE, TILE))  # concreto com uma janela de vidro
    fachada.fill((150, 150, 156))
    pygame.draw.rect(fachada, (85, 110, 135), (10, 10, TILE - 20, TILE - 20))
    pygame.draw.rect(fachada, (170, 200, 220), (12, 12, 8, TILE - 24))
    pygame.draw.line(fachada, (60, 80, 100), (TILE // 2, 10), (TILE // 2, TILE - 10), 2)
    pygame.draw.rect(fachada, (176, 176, 182), (8, TILE - 11, TILE - 16, 3))  # peitoril
    pygame.draw.rect(fachada, (110, 110, 116), (0, 0, TILE, TILE), 2)
    c["fachada"] = fachada
    return c


def desenhar_rua(tela, cam_x, t, sup):
    desenhar_camada(tela, cam_x, 0.9, 960, sup["rua"])
    pista = LARGURA + 500
    farol = _brilho(26, (255, 240, 180), 110)
    for faixa in (0, 1):  # primeiro a pista de trás, depois a da frente
        for idx, pista_v, x0, vel in sup["transito"]:
            if pista_v != faixa:
                continue
            direita, esquerda, reflexo = sup["frota"][idx]
            sentido = 1 if faixa == 1 else -1
            x = (x0 + sentido * t * vel - cam_x * 0.9) % pista - 250
            base = Y_RUA + (38 if faixa == 1 else 20)
            img = direita if sentido > 0 else esquerda
            tela.blit(reflexo, (x, base - 2))
            tela.blit(img, (x, base - img.get_height()))
            fx = x + img.get_width() - 4 if sentido > 0 else x + 4
            tela.blit(farol, (fx - 26 + sentido * 16, base - 44))


def desenhar_helicoptero(tela, t):
    x = (t * 0.06) % (LARGURA + 600) - 200
    y = 70 + math.sin(t / 900) * 12
    pygame.draw.ellipse(tela, (50, 56, 70), (x, y, 34, 14))
    pygame.draw.polygon(tela, (50, 56, 70), [(x + 4, y + 5), (x - 22, y + 2), (x - 22, y + 6)])
    pygame.draw.rect(tela, (150, 190, 220), (x + 22, y + 3, 9, 6), border_radius=3)
    giro = math.sin(t / 30) * 24
    pygame.draw.line(tela, (30, 30, 36), (x + 17 - giro, y - 3), (x + 17 + giro, y - 3), 2)
    pygame.draw.line(tela, (30, 30, 36), (x + 17, y), (x + 17, y - 3), 2)
    pygame.draw.line(tela, (30, 30, 36), (x + 6, y + 16), (x + 28, y + 16), 2)
    if (t // 400) % 2:
        tela.blit(_brilho(8, (255, 60, 60), 200), (x - 30, y - 4))


def desenhar_garoa(tela, t):
    for i in range(110):
        x = (i * 131 - t * 0.05) % LARGURA
        y = (i * 57 + t * 0.4) % ALTURA
        pygame.draw.line(tela, (215, 220, 230), (x, y), (x - 3, y + 9), 1)
    for i in range(14):  # pingos estourando na calçada
        fase = (t // 70 + i * 5) % 12
        if fase < 4:
            x = (i * 173 + (t // 840) * 97 * (i + 1)) % LARGURA
            pygame.draw.line(tela, (225, 230, 238), (x - 2 - fase, Y_CHAO - 1 - fase), (x - 4 - fase, Y_CHAO - 3 - fase), 1)
            pygame.draw.line(tela, (225, 230, 238), (x + 2 + fase, Y_CHAO - 1 - fase), (x + 4 + fase, Y_CHAO - 3 - fase), 1)


def desenhar_fundo_saopaulo(tela, cam_x, nivel=None):
    sup = _superficies_sp()
    t = pygame.time.get_ticks()
    tela.blit(sup["ceu"], (0, 0))
    desenhar_camada(tela, cam_x, 0.03, 1700, sup["nuvens"], desloc=t * 0.004)
    desenhar_camada(tela, cam_x, 0.1, CICLO_SP, sup["longe"])
    tela.blit(sup["nevoa"], (0, Y_RUA - 220))
    desenhar_helicoptero(tela, t)
    desenhar_camada(tela, cam_x, 0.3, CICLO_SP, sup["meio"])
    desenhar_camada(tela, cam_x, 0.6, 1700, sup["perto"])
    desenhar_rua(tela, cam_x, t, sup)
    pygame.draw.rect(tela, (40, 40, 45), (0, Y_CHAO, LARGURA, ALTURA - Y_CHAO))  # fundo dos buracos
    desenhar_props_chao(tela, nivel, cam_x, 3, sup["props"], fase=1)
    desenhar_garoa(tela, t)


# ---------------- CENÁRIO: CURITIBA E A PONTE DA FRONTEIRA ----------------
# A fase começa num parque de Curitiba e, a partir da coluna "ponte_inicio",
# vira a ponte internacional sobre o rio, que termina na aduana da Argentina.
Y_RIO = 300              # topo da água do rio
_cache_cwb = {}


def _araucaria(escala, copa, tronco=(84, 62, 46)):
    """Pinheiro-do-paraná: tronco reto e galhos em taça, com tufos nas pontas."""
    w, h = int(170 * escala), int(200 * escala)

    def pintar(s):
        cx = w // 2
        e = escala
        pygame.draw.polygon(s, tronco, [(cx - 5 * e, h), (cx + 5 * e, h), (cx + 2 * e, h * 0.16), (cx - 2 * e, h * 0.16)])
        pygame.draw.line(s, _escurecer(tronco, 0.25), (cx + 2 * e, h), (cx + 1 * e, h * 0.2), max(1, int(2 * e)))
        clara, escura = _clarear(copa, 0.16), _escurecer(copa, 0.18)
        for i in range(4):  # andares de galhos: o de cima é o mais largo
            vao = w * (0.47 - i * 0.085)
            ya = h * (0.20 + i * 0.075)
            for lado in (-1, 1):
                galho = [(cx, ya + 20 * e), (cx + lado * vao * 0.55, ya + 14 * e), (cx + lado * vao, ya - 2 * e)]
                pygame.draw.lines(s, tronco, False, galho, max(1, int(3 * e)))
                for k in (0.5, 0.75, 1.0):  # tufos ao longo da ponta do galho
                    tx, ty = cx + lado * vao * k, ya + (12 - 14 * k) * e
                    pygame.draw.circle(s, escura, (tx, ty + 2 * e), 11 * e)
                    pygame.draw.circle(s, copa, (tx, ty - 1 * e), 10 * e)
                    pygame.draw.circle(s, clara, (tx - 3 * e, ty - 4 * e), 4 * e)
        pygame.draw.ellipse(s, copa, (cx - 26 * e, h * 0.10, 52 * e, 22 * e))
        pygame.draw.ellipse(s, clara, (cx - 18 * e, h * 0.105, 26 * e, 9 * e))
    return _sprite(("araucaria", escala, copa), w, h, pintar)


def _parque_cwb():
    def estufa(s):  # estufa de ferro e vidro com três cúpulas
        vidro, ferro, reflexo = (198, 226, 232), (250, 250, 250), (232, 244, 246)
        base = 190
        pygame.draw.rect(s, (214, 208, 196), (0, base - 12, 320, 12))                 # mureta
        for x0, larg, alt in ((10, 96, 84), (214, 96, 84), (104, 112, 150)):          # alas e cúpula central
            pygame.draw.rect(s, vidro, (x0, base - 12 - alt * 0.45, larg, alt * 0.45))
            pygame.draw.ellipse(s, vidro, (x0, base - 12 - alt, larg, alt * 1.1))
            pygame.draw.rect(s, vidro, (x0, base - 12 - alt * 0.45, larg, alt * 0.45))
            pygame.draw.polygon(s, reflexo, [(x0 + 10, base - 16), (x0 + 24, base - 16),
                                             (x0 + 40, base - alt * 0.8), (x0 + 30, base - alt * 0.8)])
            pygame.draw.arc(s, ferro, (x0, base - 12 - alt, larg, alt * 1.1), 0, math.pi, 3)
            pygame.draw.arc(s, ferro, (x0 + larg * 0.2, base - 12 - alt, larg * 0.6, alt * 1.1), 0, math.pi, 2)
            for vx in range(int(x0), int(x0 + larg) + 1, 16):
                pygame.draw.line(s, ferro, (vx, base - 12 - alt * 0.45), (vx, base - 12), 2)
            pygame.draw.line(s, ferro, (x0, base - 12 - alt * 0.45), (x0 + larg, base - 12 - alt * 0.45), 3)
            pygame.draw.line(s, ferro, (x0, base - 12 - alt * 0.22), (x0 + larg, base - 12 - alt * 0.22), 1)
            pygame.draw.line(s, ferro, (x0 + larg / 2, base - 12 - alt), (x0 + larg / 2, base - 26 - alt), 3)
            pygame.draw.circle(s, ferro, (int(x0 + larg / 2), int(base - 28 - alt)), 3)
        pygame.draw.rect(s, (120, 150, 160), (150, base - 46, 20, 34))                # porta
        pygame.draw.rect(s, ferro, (150, base - 46, 20, 34), 2)
        for i in range(3):                                                            # escada
            pygame.draw.rect(s, (226, 220, 208), (138 - i * 6, base - 12 + i * 4, 44 + i * 12, 4))

    def jardim(s):  # canteiros geométricos na frente da estufa
        for x in range(0, 320, 80):
            pygame.draw.ellipse(s, (60, 124, 70), (x + 4, 6, 72, 26))
            pygame.draw.ellipse(s, (124, 166, 100), (x + 12, 10, 56, 18))
            cor = ((236, 80, 100), (250, 210, 60), (170, 100, 200), (250, 250, 250))[x // 80]
            for i in range(9):
                a = i * 0.7
                pygame.draw.circle(s, cor, (x + 40 + math.cos(a) * 22, 19 + math.sin(a) * 6), 3)
            pygame.draw.circle(s, (250, 250, 250), (x + 40, 19), 3)

    def lago(s):
        pygame.draw.ellipse(s, (74, 118, 80), (0, 4, 280, 50))
        pygame.draw.ellipse(s, (96, 150, 170), (6, 8, 268, 40))
        pygame.draw.ellipse(s, (130, 180, 196), (30, 14, 120, 12))
        for x, y in ((70, 34), (180, 22), (220, 36)):
            pygame.draw.ellipse(s, (60, 130, 80), (x, y, 16, 7))                       # vitórias-régias
        for x, y in ((120, 26), (146, 32), (96, 34)):                                  # patos
            pygame.draw.ellipse(s, (250, 250, 250), (x, y, 14, 8))
            pygame.draw.circle(s, (250, 250, 250), (x + 13, y), 4)
            pygame.draw.line(s, (240, 150, 40), (x + 16, y), (x + 20, y), 2)
        for x in (10, 250, 262):                                                       # taboas na margem
            pygame.draw.line(s, (60, 110, 60), (x, 30), (x + 2, 6), 2)
            pygame.draw.ellipse(s, (110, 76, 48), (x, 2, 5, 10))

    def tubo(s):  # estação de ônibus em tubo de vidro
        pygame.draw.rect(s, (150, 150, 152), (0, 74, 200, 16))
        pygame.draw.rect(s, (120, 120, 124), (0, 74, 200, 4))
        pygame.draw.rect(s, (190, 222, 236, 150), (12, 12, 176, 62), border_radius=31)
        pygame.draw.rect(s, (236, 246, 250, 120), (30, 18, 140, 10), border_radius=5)
        for x in range(26, 180, 22):
            pygame.draw.arc(s, (90, 96, 106), (x - 8, 12, 16, 62), -math.pi / 2, math.pi / 2, 2)
            pygame.draw.line(s, (90, 96, 106), (x, 12), (x, 74), 2)
        pygame.draw.rect(s, (90, 96, 106), (12, 12, 176, 62), 3, border_radius=31)
        for x, cor in ((60, (120, 60, 70)), (96, (60, 90, 120)), (130, (90, 110, 70))):  # passageiros
            pygame.draw.rect(s, cor, (x, 50, 9, 22), border_radius=3)
            pygame.draw.circle(s, (224, 184, 150), (x + 4, 45), 5)
        pygame.draw.rect(s, (30, 80, 160), (80, 0, 40, 12), border_radius=3)
        t = _fonte_placa(14).render("TUBO", True, (255, 255, 255))
        s.blit(t, t.get_rect(center=(100, 6)))

    def ipe(s):  # ipê-amarelo florido
        rnd = random.Random(8)
        pygame.draw.rect(s, (70, 52, 40), (56, 70, 8, 70))
        pygame.draw.line(s, (70, 52, 40), (60, 90), (38, 60), 5)
        pygame.draw.line(s, (70, 52, 40), (60, 84), (86, 56), 5)
        for cor, n, raio in (((214, 170, 30), 16, 20), ((246, 206, 50), 16, 16), ((255, 236, 120), 10, 8)):
            for _ in range(n):
                pygame.draw.circle(s, cor, (rnd.randint(22, 98), rnd.randint(18, 70)), raio - rnd.randint(0, 5))
        for _ in range(16):  # pétalas no chão
            pygame.draw.circle(s, (246, 206, 50), (rnd.randint(14, 106), rnd.randint(134, 139)), 2)

    def capivaras(s):
        for x, y, e in ((0, 6, 1.0), (40, 10, 0.85), (72, 18, 0.5)):
            cor = (140, 100, 66)
            pygame.draw.ellipse(s, cor, (x, y + 4 * e, 30 * e, 18 * e))
            pygame.draw.ellipse(s, cor, (x + 20 * e, y, 16 * e, 13 * e))
            pygame.draw.rect(s, _escurecer(cor, 0.2), (x + 31 * e, y + 3 * e, 5 * e, 8 * e), border_radius=2)
            pygame.draw.circle(s, (30, 24, 20), (x + 27 * e, y + 4 * e), max(1, 1.5 * e))
            pygame.draw.circle(s, _escurecer(cor, 0.3), (x + 22 * e, y + 1 * e), 2 * e)
            for px in (5, 22):
                pygame.draw.rect(s, _escurecer(cor, 0.25), (x + px * e, y + 19 * e, 4 * e, 6 * e))

    def lampiao(s):  # poste antigo com banco de praça
        s.blit(_brilho(22, (255, 236, 170), 90), (4, 0))
        pygame.draw.rect(s, (36, 40, 44), (24, 30, 4, 80))
        pygame.draw.rect(s, (36, 40, 44), (20, 100, 12, 10))
        pygame.draw.polygon(s, (36, 40, 44), [(18, 14), (34, 14), (30, 8), (22, 8)])
        pygame.draw.rect(s, (255, 240, 190), (20, 14, 12, 14))
        pygame.draw.rect(s, (36, 40, 44), (20, 14, 12, 14), 2)
        for y in (86, 93, 102):
            pygame.draw.rect(s, (56, 110, 70), (42, y, 50, 4), border_radius=2)
        for x in (46, 86):
            pygame.draw.line(s, (36, 40, 44), (x, 84), (x, 110), 3)

    y = 404
    return [(60, _sprite("cwb_ipe", 120, 142, ipe), y - 4), (220, _sprite("cwb_lampiao", 96, 110, lampiao), y + 6),
            (420, _sprite("cwb_estufa", 320, 190, estufa), y), (420, _sprite("cwb_jardim", 320, 36, jardim), y + 22),
            (830, _sprite("cwb_lago", 280, 56, lago), y + 16), (1160, _sprite("cwb_ipe", 120, 142, ipe), y - 2),
            (1330, _sprite("cwb_tubo", 200, 90, tubo), y + 4), (1590, _sprite("cwb_lampiao", 96, 110, lampiao), y + 6),
            (1120, _sprite("cwb_capivaras", 96, 34, capivaras), y + 22),
            (1750, _sprite("cwb_capivaras", 96, 34, capivaras), y + 18)]


def _serra_cwb():
    def faixa(cor, semente, pinheiros):
        def pintar(s):
            rnd = random.Random(semente)
            w, h = s.get_size()
            x = -100
            while x < w:
                larg, alt = rnd.randint(300, 520), rnd.randint(h // 2, h)
                _pintar_morro(s, cor, rnd.randint(0, 99), 0.85, textura=False, area=(x, h - alt, larg, alt))
                x += larg - rnd.randint(120, 200)
            if pinheiros:  # pinheirinhos na crista da serra mais próxima
                # mede a crista antes de desenhar, para um pinheiro não "subir" no outro
                pontos = []
                for _ in range(40):
                    px = rnd.randint(10, w - 10)
                    pontos.append((px, next((yy for yy in range(h) if s.get_at((px, yy))[3] > 0), h)))
                for px, py in pontos:
                    if py < h - 6:
                        pygame.draw.line(s, _escurecer(cor, 0.25), (px, py + 2), (px, py - 9), 1)
                        pygame.draw.line(s, _escurecer(cor, 0.25), (px - 5, py - 9), (px + 5, py - 9), 2)
        return _sprite(("cwb_serra", cor, semente), 1500, 130, pintar)
    return [(0.04, faixa((158, 178, 196), 1, False), Y_RIO - 36),
            (0.07, faixa((132, 156, 172), 2, False), Y_RIO - 22),
            (0.11, faixa((104, 136, 142), 3, True), Y_RIO - 12)]


def _mata_cwb(s):
    """Linha de mata ao longe (é a margem argentina quando aparece o rio)."""
    rnd = random.Random(15)
    w, h = s.get_size()
    pygame.draw.rect(s, (62, 110, 76), (0, 24, w, h - 24))
    for camada, cor in enumerate([(48, 94, 64), (58, 112, 74), (74, 130, 84)]):
        for x in range(-10, w, 14):
            r = rnd.randint(10, 18)
            pygame.draw.circle(s, cor, (x + rnd.randint(0, 8), 26 + camada * 8 + rnd.randint(-5, 5)), r)
    for _ in range(9):  # araucárias e ipês espetados na mata
        x = rnd.randint(20, w - 20)
        if rnd.random() < 0.6:
            pygame.draw.line(s, (60, 50, 44), (x, 30), (x, 6), 2)
            pygame.draw.ellipse(s, (40, 84, 60), (x - 12, 2, 24, 8))
            pygame.draw.ellipse(s, (40, 84, 60), (x - 8, 10, 16, 6))
        else:
            pygame.draw.circle(s, rnd.choice([(240, 200, 60), (226, 130, 170)]), (x, 20), 9)


def _superficies_cwb():
    if "ceu" in _cache_cwb:
        return _cache_cwb
    c = _cache_cwb
    c["ceu"] = _degrade(LARGURA, Y_CHAO, [(0, (98, 136, 186)), (0.5, (170, 198, 224)), (0.72, (218, 228, 234)),
                                          (1, (218, 228, 234))])
    c["rio"] = _degrade(LARGURA, ALTURA - Y_RIO, [(0, (52, 96, 112)), (0.25, (70, 122, 140)), (1, (92, 148, 158))])
    c["nuvens"] = _camada_nuvens("nuvens_cwb", (240, 244, 248), 215, 40, 150, n=8)
    c["serra"] = _serra_cwb()
    c["mata"] = [(0, _sprite("cwb_mata", 900, 60, _mata_cwb), Y_RIO + 2)]
    longe = _araucaria(0.5, (52, 92, 78), (70, 66, 60))
    c["araucarias_longe"] = [(x, longe, Y_RIO + 10) for x in (20, 150, 250, 420, 560, 640, 800, 930)]
    c["araucarias"] = [(40, _araucaria(1.0, (36, 98, 58)), Y_CHAO), (430, _araucaria(0.8, (44, 108, 64)), Y_CHAO),
                       (760, _araucaria(1.1, (32, 90, 54)), Y_CHAO), (1090, _araucaria(0.9, (40, 102, 60)), Y_CHAO)]
    c["parque"] = _parque_cwb()

    def gramado(s):  # faixas de grama cortada e florzinhas
        s.fill((104, 146, 88))
        for i, y in enumerate(range(0, s.get_height(), 22)):
            if i % 2:
                pygame.draw.rect(s, (112, 154, 94), (0, y, s.get_width(), 22))
        rnd = random.Random(31)
        for _ in range(260):
            x, y = rnd.randint(0, s.get_width() - 2), rnd.randint(8, s.get_height() - 2)
            pygame.draw.line(s, (84, 126, 72), (x, y), (x + 1, y - 4), 1)
        for _ in range(60):
            s.set_at((rnd.randint(0, s.get_width() - 1), rnd.randint(10, s.get_height() - 1)),
                     rnd.choice([(250, 250, 250, 255), (250, 220, 90, 255), (240, 150, 170, 255)]))
        pygame.draw.rect(s, (214, 200, 170), (0, 78, s.get_width(), 12))               # caminho de saibro
        pygame.draw.line(s, (190, 176, 146), (0, 78), (s.get_width(), 78), 1)

    c["gramado"] = [(0, _sprite("cwb_gramado", 960, Y_CHAO - Y_RIO, gramado), Y_CHAO)]

    neblina = pygame.Surface((LARGURA, 90), pygame.SRCALPHA)
    for y in range(90):
        neblina.fill((235, 240, 245, int(110 * (1 - abs(y - 45) / 45))), (0, y, LARGURA, 1))
    c["neblina"] = neblina

    def canoa(s):  # pescador no rio
        pygame.draw.polygon(s, (120, 84, 54), [(0, 24), (84, 24), (72, 34), (10, 34)])
        pygame.draw.line(s, (90, 62, 40), (4, 26), (80, 26), 2)
        pygame.draw.rect(s, (60, 90, 120), (34, 10, 10, 15), border_radius=3)
        pygame.draw.circle(s, (224, 184, 150), (39, 7), 5)
        pygame.draw.ellipse(s, (226, 206, 150), (30, 1, 18, 6))
        pygame.draw.line(s, (70, 56, 40), (42, 14), (76, 0), 2)
        pygame.draw.line(s, (220, 230, 235), (76, 0), (80, 24), 1)

    c["barcos"] = [(300, _sprite("cwb_canoa", 86, 36, canoa), Y_RIO + 70)]

    def tile(cor_fundo, desenho):
        s = pygame.Surface((TILE, TILE))
        s.fill(cor_fundo)
        desenho(s)
        return s

    def paralelepipedo(s):  # pedras retangulares desencontradas
        rnd = random.Random(40)
        for linha, y in enumerate(range(0, TILE, 12)):
            desloc = 0 if linha % 2 == 0 else 12
            for x in range(-desloc, TILE, 24):
                tom = rnd.randint(-8, 8)
                pygame.draw.rect(s, (128 + tom, 124 + tom, 118 + tom), (x + 1, y + 1, 22, 10), border_radius=3)
                pygame.draw.line(s, (150 + tom, 146 + tom, 140 + tom), (x + 3, y + 2), (x + 19, y + 2), 1)
        pygame.draw.rect(s, (95, 130, 74), (0, 0, TILE, 4))  # beirada de grama
        for x in range(2, TILE, 7):
            pygame.draw.line(s, (112, 150, 86), (x, 4), (x + 1, 0), 1)

    def terra(s):
        rnd = random.Random(41)
        for _ in range(14):
            pygame.draw.circle(s, rnd.choice([(92, 70, 52), (126, 98, 72)]),
                               (rnd.randint(3, TILE - 4), rnd.randint(3, TILE - 4)), rnd.randint(1, 3))
        pygame.draw.line(s, (140, 120, 96), (10, 14), (18, 24), 1)  # raiz

    def pedra(s):  # muro de pedra para plataformas
        for y in range(0, TILE, 16):
            for x in range(-8 if (y // 16) % 2 else 0, TILE, 24):
                pygame.draw.rect(s, (150, 145, 135), (x + 1, y + 1, 22, 14), border_radius=2)
                pygame.draw.line(s, (170, 166, 156), (x + 3, y + 2), (x + 19, y + 2), 1)
        pygame.draw.circle(s, (96, 130, 84), (8, 40), 4)  # musgo
        pygame.draw.circle(s, (96, 130, 84), (36, 10), 3)

    def pista(s):  # asfalto da ponte
        pygame.draw.rect(s, (200, 200, 195), (0, 0, TILE, 6))      # calçada da ponte
        pygame.draw.line(s, (160, 160, 156), (0, 6), (TILE, 6), 1)
        pygame.draw.rect(s, (230, 200, 60), (6, 26, 24, 4))         # faixa amarela
        for x, y in ((10, 14), (30, 38), (40, 16), (20, 42)):
            s.set_at((x, y), (92, 92, 98))

    def estrutura(s):  # concreto da estrutura da ponte
        pygame.draw.line(s, (120, 120, 118), (0, 8), (TILE, 8), 2)
        pygame.draw.line(s, (172, 172, 168), (0, 11), (TILE, 11), 1)
        for x in (8, 40):
            pygame.draw.circle(s, (115, 115, 112), (x, 30), 3)
        pygame.draw.line(s, (130, 130, 126), (24, 12), (24, TILE), 1)

    c["chao"] = tile((100, 98, 94), paralelepipedo)
    c["terra"] = tile((110, 85, 62), terra)
    c["pedra"] = tile((115, 110, 102), pedra)
    c["pista"] = tile((70, 70, 74), pista)
    c["estrutura"] = tile((150, 150, 146), estrutura)

    # --- objetos presos ao chão
    def lampiao(s):
        s.blit(_brilho(22, (255, 236, 170), 90), (-8, -8))
        pygame.draw.rect(s, (36, 40, 44), (12, 22, 4, 100))
        pygame.draw.rect(s, (36, 40, 44), (8, 112, 12, 10))
        pygame.draw.polygon(s, (36, 40, 44), [(6, 8), (22, 8), (18, 2), (10, 2)])
        pygame.draw.rect(s, (255, 240, 190), (8, 8, 12, 14))
        pygame.draw.rect(s, (36, 40, 44), (8, 8, 12, 14), 2)

    def banco(s):
        for y in (2, 9, 20):
            pygame.draw.rect(s, (56, 110, 70), (2, y, 60, 5), border_radius=2)
        for x in (8, 54):
            pygame.draw.line(s, (36, 40, 44), (x, 2), (x, 34), 3)

    def floreira(s):
        pygame.draw.rect(s, (150, 104, 62), (0, 16, 52, 14), border_radius=2)
        for x, cor in ((8, (236, 80, 100)), (20, (250, 210, 60)), (32, (170, 100, 200)), (44, (236, 80, 100))):
            pygame.draw.line(s, (60, 124, 70), (x, 16), (x, 8), 2)
            pygame.draw.circle(s, cor, (x, 6), 5)
            pygame.draw.circle(s, (255, 240, 180), (x, 6), 2)

    def poste_ponte(s):
        s.blit(_brilho(26, (255, 240, 190), 100), (-12, -8))
        s.blit(_brilho(26, (255, 240, 190), 100), (40, -8))
        pygame.draw.rect(s, (120, 124, 130), (38, 16, 5, 144))
        pygame.draw.rect(s, (100, 104, 110), (34, 140, 13, 20))
        pygame.draw.lines(s, (120, 124, 130), False, [(14, 20), (26, 12), (40, 16), (54, 12), (66, 20)], 4)
        for x in (14, 66):
            pygame.draw.ellipse(s, (255, 244, 200), (x - 8, 18, 16, 8))

    c["props_cidade"] = [_sprite("cwb_prop_lampiao", 28, 122, lampiao), _sprite("cwb_prop_banco", 64, 36, banco),
                         _sprite("cwb_prop_floreira", 52, 30, floreira)]
    c["props_ponte"] = [_sprite("cwb_poste_ponte", 80, 160, poste_ponte)]

    def aduana(s):  # posto de fronteira
        pygame.draw.rect(s, (236, 230, 218), (20, 62, 130, 98))                        # prédio
        pygame.draw.rect(s, (206, 198, 184), (20, 150, 130, 10))
        for x in (32, 78):
            pygame.draw.rect(s, (110, 160, 200), (x, 78, 34, 30))
            pygame.draw.rect(s, (250, 250, 250), (x, 78, 34, 30), 2)
            pygame.draw.line(s, (250, 250, 250), (x + 17, 78), (x + 17, 108), 2)
        pygame.draw.rect(s, (90, 70, 56), (120, 112, 22, 48))
        for x in (170, 300, 372):                                                      # pilares da cobertura
            pygame.draw.rect(s, (226, 226, 228), (x, 40, 8, 120))
        pygame.draw.rect(s, (60, 64, 76), (0, 22, 400, 22))                            # cobertura
        pygame.draw.rect(s, (250, 250, 250), (0, 40, 400, 5))
        t = _fonte_placa(20).render("ADUANA  -  MIGRACIONES", True, (255, 255, 255))
        s.blit(t, t.get_rect(center=(200, 32)))
        pygame.draw.rect(s, (170, 205, 225, 150), (196, 96, 46, 64))                   # guarita de vidro
        pygame.draw.rect(s, (70, 76, 84), (196, 96, 46, 64), 3)
        pygame.draw.rect(s, (70, 76, 84), (190, 90, 58, 8))
        pygame.draw.rect(s, (40, 60, 110), (212, 122, 12, 30), border_radius=3)        # agente
        pygame.draw.circle(s, (224, 184, 150), (218, 116), 6)
        pygame.draw.rect(s, (40, 60, 110), (211, 108, 14, 4))
        pygame.draw.rect(s, (60, 60, 60), (256, 116, 10, 44))                          # cancela
        for i in range(6):
            pygame.draw.rect(s, (220, 40, 40) if i % 2 == 0 else (250, 250, 250), (266 + i * 18, 120, 18, 7))
        for x in (330, 352):                                                           # cones
            pygame.draw.polygon(s, (240, 120, 40), [(x, 160), (x + 14, 160), (x + 8, 138), (x + 6, 138)])
            pygame.draw.rect(s, (250, 250, 250), (x + 3, 147, 8, 4))
        pygame.draw.line(s, (120, 120, 120), (40, 22), (40, 0), 2)                     # bandeira no telhado
        for i, cor in enumerate(((115, 175, 225), (255, 255, 255), (115, 175, 225))):
            pygame.draw.rect(s, cor, (42, i * 5, 24, 5))
        pygame.draw.circle(s, (245, 190, 40), (54, 7), 2)

    c["aduana"] = _sprite("cwb_aduana", 400, 160, aduana)

    def bandeira(brasil):
        def pintar(s):
            pygame.draw.line(s, (90, 90, 90), (2, 0), (2, 96), 3)
            pygame.draw.circle(s, (230, 200, 80), (2, 2), 3)
            if brasil:
                pygame.draw.polygon(s, (0, 150, 70), [(4, 4), (60, 6), (60, 40), (4, 42)])
                pygame.draw.polygon(s, (250, 210, 0), [(32, 8), (55, 23), (32, 38), (9, 23)])
                pygame.draw.circle(s, (30, 60, 150), (32, 23), 9)
                pygame.draw.arc(s, (250, 250, 250), (20, 18, 26, 16), 0.4, 2.6, 2)
            else:
                for i, cor in enumerate(((115, 175, 225), (255, 255, 255), (115, 175, 225))):
                    pygame.draw.polygon(s, cor, [(4, 4 + i * 12), (60, 6 + i * 12), (60, 18 + i * 12), (4, 16 + i * 12)])
                pygame.draw.circle(s, (245, 190, 40), (32, 23), 5)
        return _sprite(("cwb_bandeira", brasil), 62, 96, pintar)

    c["bandeira_br"], c["bandeira_ar"] = bandeira(True), bandeira(False)
    return c


def desenhar_placa(tela, x, base, linhas, cor=(20, 110, 60)):
    fonte = _fonte_placa(24)
    textos = [fonte.render(l, True, (255, 255, 255)) for l in linhas]
    w = max(t.get_width() for t in textos) + 20
    h = len(textos) * 20 + 12
    caixa = pygame.Rect(x - w // 2, base - 96 - h, w, h)
    for px in (caixa.x + 12, caixa.right - 12):
        pygame.draw.line(tela, (90, 90, 90), (px, caixa.bottom), (px, base), 4)
    pygame.draw.rect(tela, cor, caixa, border_radius=4)
    pygame.draw.rect(tela, (255, 255, 255), caixa.inflate(-6, -6), 2, border_radius=3)
    for i, t in enumerate(textos):
        tela.blit(t, t.get_rect(midtop=(caixa.centerx, caixa.y + 8 + i * 20)))


def margem_do_rio(nivel):
    """Coluna onde a terra de Curitiba acaba antes da ponte (início da água).
    Procura, da ponte para trás, o último chão '#' da linha 9 do mapa."""
    if "_margem" not in nivel:
        mapa = nivel["fase"]["mapa"]
        linha = mapa[9] if len(mapa) > 9 else ""
        col = nivel["fase"].get("ponte_inicio", 0) - 1
        while col > 0 and (col >= len(linha) or linha[col] != "#"):
            col -= 1
        nivel["_margem"] = col + 1
    return nivel["_margem"]


def _curva_barranco(x0, x1, y0, y1, passos=14):
    """Pontos de uma curva suave (meia senoide) de (x0, y0) até (x1, y1)."""
    return [(x0 + (x1 - x0) * i / passos,
             y0 + (y1 - y0) * (1 - math.cos(math.pi * i / passos)) / 2) for i in range(passos + 1)]


def desenhar_fundo_curitiba(tela, cam_x, nivel=None):
    sup = _superficies_cwb()
    t = pygame.time.get_ticks()
    largura_mapa = nivel["largura"] if nivel else 100 * TILE
    col_ponte = nivel["fase"].get("ponte_inicio", 10 ** 6) if nivel else 10 ** 6
    ponte_ini = col_ponte * TILE
    tem_ponte = nivel is not None and ponte_ini < largura_mapa
    # A água aparece a partir da margem, e a encosta começa a descer 4 tiles antes dela.
    col_margem = margem_do_rio(nivel) if tem_ponte else 10 ** 6
    margem = col_margem * TILE - cam_x
    encosta = margem - 4 * TILE           # na tela: onde o gramado começa a descer
    grama, barro = (104, 146, 88), (120, 92, 66)

    # --- fundo comum às duas partes (sem emenda no céu)
    tela.blit(sup["ceu"], (0, 0))
    tela.blit(_brilho(90, (255, 250, 225), 110), (70, 0))        # sol fraco atrás da névoa
    pygame.draw.circle(tela, (252, 250, 236), (160, 90), 24)
    desenhar_camada(tela, cam_x, 0.03, 1700, sup["nuvens"], desloc=t * 0.005)
    for fator, serra, base in sup["serra"]:
        desenhar_camada(tela, cam_x, fator, 1500, [(0, serra, base)])
    desenhar_passaros(tela, t, 4, (70, 84, 96), 90, 0.02)
    desenhar_camada(tela, cam_x, 0.3, 900, sup["mata"])
    desenhar_camada(tela, cam_x, 0.25, 1040, sup["araucarias_longe"], limite_x=encosta + 2 * TILE)

    # --- rio (atrás da encosta, então pode começar antes dela)
    if encosta < LARGURA:
        ax = max(0, int(encosta))
        tela.set_clip(pygame.Rect(ax, 0, LARGURA - ax, ALTURA))
        tela.blit(sup["rio"], (0, Y_RIO))
        for x in _repetir(cam_x, 0.3, 60):  # reflexo escuro da mata na água
            pygame.draw.line(tela, (46, 88, 92), (x + 10, Y_RIO + 4 + (int(x) % 3) * 3), (x + 44, Y_RIO + 4 + (int(x) % 3) * 3), 2)
        for i, y in enumerate(range(Y_RIO + 16, ALTURA, 18)):
            for x in _repetir(cam_x, 0.4 + 0.1 * i, 110):
                dx = x + math.sin(t / 800 + i) * 14
                pygame.draw.line(tela, (136, 182, 194), (dx, y), (dx + 22 + i * 3, y), 2)
        desenhar_camada(tela, cam_x, 0.45, 1300, sup["barcos"], desloc=-t * 0.008)
        tela.set_clip(None)

    # --- parque de Curitiba, terminando numa encosta curva até a água
    if encosta > 0:
        tela.set_clip(pygame.Rect(0, 0, max(0, int(encosta)) + 1, ALTURA))
        desenhar_camada(tela, cam_x, 0.5, 960, sup["gramado"])
        tela.set_clip(None)
        if encosta < LARGURA:
            curva = _curva_barranco(encosta, margem, Y_RIO, Y_CHAO)
            fundo_curva = [(margem, ALTURA), (encosta, ALTURA)]
            pygame.draw.polygon(tela, barro, curva + fundo_curva)                       # barranco
            pygame.draw.polygon(tela, grama, [(x - 16, y) for x, y in curva] + fundo_curva)
            for i, (x, y) in enumerate(curva[2:-1]):                                    # capim na beira
                for dx in (-4, 0, 4):
                    pygame.draw.line(tela, (70, 118, 66), (x - 10, y + 2), (x - 10 + dx, y - 10 + abs(dx)), 2)
        desenhar_camada(tela, cam_x, 0.5, 2000, sup["parque"], limite_x=encosta)
        desenhar_camada(tela, cam_x, 0.65, 1320, sup["araucarias"], limite_x=encosta)
        # buracos da cidade: terra escura
        pygame.draw.rect(tela, (45, 38, 32), (0, Y_CHAO, max(0, encosta), ALTURA - Y_CHAO))
        desenhar_props_chao(tela, nivel, cam_x, 4, sup["props_cidade"], fim_col=col_margem - 2)

    tela.blit(sup["neblina"], (0, 200))

    # --- cabeceira da ponte: pilar dentro d'água e poste de concreto no começo
    if tem_ponte:
        px = ponte_ini - cam_x
        if -60 < px < LARGURA + 60:
            pygame.draw.rect(tela, (150, 150, 146), (px - 16, Y_CHAO, 16, ALTURA - Y_CHAO))   # pilar
            pygame.draw.rect(tela, (120, 120, 116), (px - 16, Y_CHAO, 4, ALTURA - Y_CHAO))
            onda = math.sin(t / 300) * 3
            pygame.draw.line(tela, (200, 225, 235), (px - 26, ALTURA - 40 + onda), (px - 16, ALTURA - 40 + onda), 2)
            pygame.draw.rect(tela, (175, 175, 170), (px - 4, Y_CHAO - 56, 14, 56))           # poste da cabeceira
            pygame.draw.rect(tela, (140, 140, 136), (px - 8, Y_CHAO - 60, 22, 6))
            tela.blit(_brilho(14, (255, 236, 170), 120), (px - 11, Y_CHAO - 80))
            pygame.draw.circle(tela, (255, 235, 160), (px + 3, Y_CHAO - 66), 6)

    # --- objetos da ponte, presos ao mundo (andam junto com o chão)
    if tem_ponte:
        meio = (ponte_ini + largura_mapa) // 2
        desenhar_props_chao(tela, nivel, cam_x, 6, sup["props_ponte"], inicio_col=col_ponte + 4)
        desenhar_placa(tela, ponte_ini + 80 - cam_x, Y_CHAO, ["PONTE INTERNACIONAL", "ARGENTINA  >"])
        x0 = max(ponte_ini, (cam_x // 24) * 24)
        for wx in range(x0, min(largura_mapa, cam_x + LARGURA + 24), 24):  # guarda-corpo
            brasil = wx < meio
            cores = ((0, 150, 70), (250, 210, 0)) if brasil else ((115, 175, 225), (255, 255, 255))
            cor = cores[(wx // 24) % 2]
            sx = wx - cam_x
            pygame.draw.rect(tela, cor, (sx, Y_CHAO - 34, 6, 34))
            pygame.draw.rect(tela, cor, (sx, Y_CHAO - 36, 24, 5))
            pygame.draw.rect(tela, _escurecer(cor, 0.2), (sx, Y_CHAO - 20, 24, 3))
        mx = meio - cam_x  # marco da divisa no meio da ponte
        if -200 < mx < LARGURA + 200:
            pygame.draw.rect(tela, (240, 240, 240), (mx - 6, Y_CHAO - 62, 12, 62))
            pygame.draw.rect(tela, (200, 200, 200), (mx - 10, Y_CHAO - 8, 20, 8))
            t1 = _fonte_placa(20).render("BRASIL | ARGENTINA", True, (30, 30, 30))
            fundo = t1.get_rect(midbottom=(mx, Y_CHAO - 64)).inflate(12, 8)
            pygame.draw.rect(tela, (245, 245, 235), fundo, border_radius=3)
            pygame.draw.rect(tela, (120, 120, 120), fundo, 1, border_radius=3)
            tela.blit(t1, t1.get_rect(center=fundo.center))
            tela.blit(sup["bandeira_br"], (fundo.left - 74, Y_CHAO - 96))
            tela.blit(sup["bandeira_ar"], (fundo.right + 12, Y_CHAO - 96))
        van = nivel.get("van")
        if van:
            vx = van.x - cam_x
            if vx < LARGURA + 700:
                tela.blit(sup["aduana"], (vx - 440, Y_CHAO - 160))
                desenhar_placa(tela, vx - 560, Y_CHAO, ["BIENVENIDOS A", "ARGENTINA"], (60, 120, 190))
                tela.blit(sup["bandeira_ar"], (vx + 126, Y_CHAO - 96))


def tile_do_tema(tema, b, nivel=None):
    """Imagem do bloco '#' para fases com tema próprio (ou None para usar o padrão)."""
    if tema == "curitiba":
        sup = _superficies_cwb()
        inicio = (nivel["fase"].get("ponte_inicio", 10 ** 6) if nivel else 10 ** 6) * TILE
        if b.rect.y < Y_CHAO:
            return sup["pedra"]
        if b.rect.x >= inicio:
            return sup["pista"] if b.rect.y == Y_CHAO else sup["estrutura"]
        return sup["chao"] if b.rect.y == Y_CHAO else sup["terra"]
    if tema == "copacabana":
        sup = _superficies_copacabana()
        return sup["piso"] if b.rect.y <= Y_CHAO else sup["terra"]
    if tema == "saopaulo":
        sup = _superficies_sp()
        if b.rect.y < Y_CHAO:
            return sup["fachada"]
        return sup["calcada"] if b.rect.y == Y_CHAO else sup["subsolo"]
    return None


FUNDOS = {"copacabana": desenhar_fundo_copacabana, "saopaulo": desenhar_fundo_saopaulo,
          "curitiba": desenhar_fundo_curitiba}


def desenhar_cenario(tela, nivel, cam_x, tiles):
    cores = nivel["fase"]["cores"]
    tema = nivel["fase"].get("tema")
    if tema in FUNDOS:
        FUNDOS[tema](tela, cam_x, nivel)
    else:
        tela.fill(cores["ceu"])
        for x, h, w in nivel["predios"]:
            px = x - cam_x * 0.4
            if -w < px < LARGURA:
                pygame.draw.rect(tela, cores["predios"], (px, ALTURA - h - TILE, w, h))
    for b in nivel["blocos"]:
        r = b.rect.move(-cam_x, 0)
        if r.right < 0 or r.left > LARGURA:
            continue
        img = tile_do_tema(tema, b, nivel) if b.tipo == "#" else None
        if img:
            tela.blit(img, r)
        elif b.tipo == "B" and "bloco" in tiles:
            tela.blit(tiles["bloco"], r)
        elif b.tipo == "#" and "chao" in tiles:
            tile = tiles["chao"] if b.rect.y <= 9 * TILE else tiles.get("subsolo", tiles["chao"])
            tela.blit(tile, r)
        else:
            pygame.draw.rect(tela, cores["chao"] if b.tipo == "#" else cores["bloco"], r)
            pygame.draw.rect(tela, (0, 0, 0), r, 1)


def texto_central(tela, fonte, msg, y, cor=(255, 255, 255)):
    s, sombra = fonte.render(msg, True, cor), fonte.render(msg, True, (0, 0, 0))
    x = LARGURA // 2 - s.get_width() // 2
    tela.blit(sombra, (x + 2, y + 2))
    tela.blit(s, (x, y))


def escurecer(tela, alfa=150):
    """Camada preta semitransparente por cima de tudo (título, pausa)."""
    veu = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
    veu.fill((0, 0, 0, alfa))
    tela.blit(veu, (0, 0))


# ---------------- EFEITOS: PARTÍCULAS E TEXTOS ----------------
class Efeito:
    """Partícula ou texto que vive alguns quadros (poeira, estilhaço, '+100')."""
    def __init__(self, x, y, vx=0.0, vy=0.0, vida=28, cor=(255, 255, 255), tam=5,
                 gravidade=0.0, texto=None):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.vida = self.vida_max = vida
        self.cor, self.tam, self.g, self.texto = cor, tam, gravidade, texto

    def atualizar(self):
        self.vy += self.g
        self.x += self.vx
        self.y += self.vy
        self.vida -= 1

    def desenhar(self, tela, cam_x, fonte):
        x, y = int(self.x - cam_x), int(self.y)
        if self.texto:
            sombra = fonte.render(self.texto, True, (0, 0, 0))
            s = fonte.render(self.texto, True, self.cor)
            r = s.get_rect(center=(x, y))
            tela.blit(sombra, r.move(2, 2))
            tela.blit(s, r)
        else:
            t = max(1, int(self.tam * self.vida / self.vida_max))  # encolhe até sumir
            pygame.draw.rect(tela, self.cor, (x - t // 2, y - t // 2, t, t))


def espalhar(efeitos, x, y, cor, n=8, forca=3.0, gravidade=0.25, tam=6, vida=28, para_cima=0.0):
    """Solta n partículas a partir de (x, y) em direções aleatórias."""
    for _ in range(n):
        ang = random.uniform(0, 2 * math.pi)
        v = random.uniform(0.4, 1.0) * forca
        efeitos.append(Efeito(x, y, math.cos(ang) * v, math.sin(ang) * v - para_cima,
                              random.randint(vida // 2, vida), cor, tam, gravidade))


def texto_flutuante(efeitos, x, y, texto, cor=(255, 240, 120)):
    efeitos.append(Efeito(x, y, 0, -1.2, 50, cor, texto=texto))


# ---------------- SONS (gerados pelo código, sem arquivos) ----------------
SONS = {}
SOM_LIGADO = True


def _criar_som(f0, f1, duracao, volume=0.3, ruido=0.0):
    """Onda quadrada que desliza de f0 até f1 Hz; ruido (0 a 1) mistura chiado."""
    from array import array
    taxa, formato, canais = pygame.mixer.get_init()
    n = int(taxa * duracao)
    amostras, fase = array("h"), 0.0
    for i in range(n):
        p = i / n
        fase += (f0 + (f1 - f0) * p) / taxa
        onda = 1.0 if fase % 1.0 < 0.5 else -1.0
        onda = onda * (1 - ruido) + random.uniform(-1, 1) * ruido
        valor = int(onda * (1 - p) ** 1.5 * volume * 32767)  # volume cai até o fim
        for _ in range(canais):
            amostras.append(valor)
    return pygame.mixer.Sound(buffer=amostras.tobytes())


def carregar_sons():
    """Cria os efeitos sonoros. Sem placa de som, devolve {} e o jogo segue mudo."""
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init(22050, -16, 1, 512)
        if pygame.mixer.get_init()[1] != -16:
            return {}
        return {
            "pulo":     _criar_som(300, 620, 0.14, 0.20),
            "soco":     _criar_som(180, 70, 0.10, 0.30, ruido=0.5),
            "tiro":     _criar_som(880, 320, 0.10, 0.18),
            "item":     _criar_som(660, 1320, 0.18, 0.22),
            "acerto":   _criar_som(520, 180, 0.14, 0.25, ruido=0.2),
            "bloco":    _criar_som(220, 90, 0.16, 0.30, ruido=0.7),
            "dano":     _criar_som(240, 60, 0.40, 0.35, ruido=0.3),
            "explosao": _criar_som(140, 40, 0.45, 0.40, ruido=0.9),
            "chefe":    _criar_som(160, 110, 0.12, 0.35, ruido=0.4),
            "vitoria":  _criar_som(520, 1560, 0.60, 0.25),
            "checkpoint": _criar_som(440, 880, 0.25, 0.22),
        }
    except pygame.error:
        return {}


def tocar(nome):
    if SOM_LIGADO and nome in SONS:
        SONS[nome].play()


# ---------------- RECORDE ----------------
ARQUIVO_RECORDE = os.path.join(PASTA, "recorde.txt")


def carregar_recorde():
    try:
        with open(ARQUIVO_RECORDE, encoding="utf-8") as arq:
            return int(arq.read().strip() or 0)
    except (OSError, ValueError):
        return 0


def salvar_recorde(pontos):
    try:
        with open(ARQUIVO_RECORDE, "w", encoding="utf-8") as arq:
            arq.write(str(pontos))
    except OSError:
        pass


# ---------------- HUD ----------------
_cache_hud = {}


def _painel(w, h):
    """Retângulo escuro semitransparente (deixa a HUD legível em qualquer cenário)."""
    if (w, h) not in _cache_hud:
        s = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(s, (0, 0, 0, 120), (0, 0, w, h), border_radius=10)
        _cache_hud[(w, h)] = s
    return _cache_hud[(w, h)]


def desenhar_coracao(tela, x, y, cheio=True):
    cor = (230, 50, 60) if cheio else (70, 70, 70)
    pygame.draw.circle(tela, cor, (x + 6, y + 6), 6)
    pygame.draw.circle(tela, cor, (x + 16, y + 6), 6)
    pygame.draw.polygon(tela, cor, [(x, y + 8), (x + 22, y + 8), (x + 11, y + 21)])
    if cheio:
        pygame.draw.circle(tela, (255, 170, 170), (x + 5, y + 4), 2)


def desenhar_hud(tela, fonte, fonte_p, jogador, nivel):
    tela.blit(_painel(250, 92), (10, 8))
    for i in range(3):
        desenhar_coracao(tela, 22 + i * 28, 16, i < jogador.vidas)
    arma = ARMAS[jogador.arma]["nome"]
    if jogador.municao is not None:
        arma += f"  x{jogador.municao}"
    tela.blit(fonte_p.render(f"Arma: {arma}", True, (255, 255, 255)), (22, 46))
    tela.blit(fonte.render(f"{jogador.pontos:06d}", True, (255, 230, 60)), (22, 68))
    chefe = nivel["chefe"]
    if chefe and chefe.acordado:
        w = 300
        x = LARGURA - w - 20
        tela.blit(_painel(w + 20, 52), (x - 10, 6))
        tela.blit(fonte_p.render(chefe.nome, True, (255, 255, 255)), (x, 12))
        pygame.draw.rect(tela, (60, 0, 0), (x, 34, w, 14), border_radius=4)
        cheia = w * max(0, chefe.vida) // chefe.vida_max
        if cheia:
            pygame.draw.rect(tela, (230, 40, 40), (x, 34, cheia, 14), border_radius=4)
        pygame.draw.rect(tela, (255, 255, 255), (x, 34, w, 14), 2, border_radius=4)


# ---------------- LOOP PRINCIPAL ----------------
def main():
    global SKINS_VISUAIS, SONS, SOM_LIGADO
    pygame.mixer.pre_init(22050, -16, 1, 512)
    pygame.init()
    tela = pygame.display.set_mode((LARGURA, ALTURA))
    pygame.display.set_caption("Fuga Hipotética")
    relogio = pygame.time.Clock()
    fonte = pygame.font.Font(None, 32)
    fonte_p = pygame.font.Font(None, 24)
    fonte_grande = pygame.font.Font(None, 72)

    tiles = carregar_tiles()
    SKINS_VISUAIS = carregar_skins()
    SONS = carregar_sons()
    recorde = carregar_recorde()
    jogador = Jogador(carregar_animacoes())
    indice = 0
    nivel = carregar_fase(indice, jogador)
    estado = "titulo"
    cam = 0.0       # posição da câmera (segue o jogador com suavidade)
    tremor = 0      # quadros de tela tremendo

    def fim_de_jogo(novo_estado):
        """Troca para game over/vitória e guarda o recorde, se for o caso."""
        nonlocal estado, recorde
        estado = novo_estado
        if jogador.pontos > recorde:
            recorde = jogador.pontos
            salvar_recorde(recorde)

    rodando = True
    while rodando:
        # ----- eventos -----
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                rodando = False
            elif ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    rodando = False
                elif ev.key == pygame.K_m:
                    SOM_LIGADO = not SOM_LIGADO
                elif estado == "titulo" and ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    estado = "jogando"
                    nivel["aviso"] = 120
                    tocar("item")
                elif estado in ("game_over", "vitoria") and ev.key == pygame.K_r:
                    jogador.vidas, jogador.pontos, indice, estado = 3, 0, 0, "jogando"
                    nivel = carregar_fase(indice, jogador)
                    nivel["fade"] = 24
                elif ev.key == pygame.K_p and estado in ("jogando", "pausado"):
                    estado = "pausado" if estado == "jogando" else "jogando"
                elif estado == "jogando":
                    if ev.key == pygame.K_SPACE:
                        jogador.pular()
                    elif ev.key == pygame.K_z:
                        if jogador.soco == 0:
                            tocar("soco")
                        jogador.socar()
                    elif ev.key == pygame.K_x:
                        tiro = jogador.atirar()
                        if tiro:
                            nivel["tiros"].append(tiro)
                            tocar("tiro")
            elif ev.type == pygame.KEYUP and ev.key == pygame.K_SPACE:
                jogador.soltar_pulo()

        # ----- lógica -----
        if estado == "jogando":
            efeitos = nivel.setdefault("efeitos", [])
            blocos, chefe = nivel["blocos"], nivel["chefe"]
            vida_chefe_antes = chefe.vida if chefe else 0
            jogador.atualizar(pygame.key.get_pressed(), blocos)
            jogador.rect.right = min(jogador.rect.right, nivel["largura"])
            pes = jogador.rect.midbottom
            if jogador.pulou:
                tocar("pulo")
                espalhar(efeitos, pes[0], pes[1], (225, 220, 205), n=5, forca=1.6, gravidade=0.05, tam=5, vida=18)
            if jogador.pousou:
                espalhar(efeitos, pes[0], pes[1], (225, 220, 205), n=8, forca=2.2, gravidade=0.05, tam=6, vida=20)

            for it in nivel["itens"][:]:
                if jogador.rect.colliderect(it.rect):
                    jogador.pegar_arma(it.tipo)
                    jogador.pontos += PONTOS["item"]
                    nivel["itens"].remove(it)
                    tocar("item")
                    espalhar(efeitos, *it.rect.center, (255, 240, 150), n=10, forca=3, gravidade=0, vida=24)
                    texto_flutuante(efeitos, it.rect.centerx, it.rect.top - 10, ARMAS[it.tipo]["nome"] + "!")

            for cp in nivel["checkpoints"]:
                if not cp["ativo"] and jogador.rect.colliderect(cp["rect"]):
                    cp["ativo"] = True
                    jogador.inicio = (cp["rect"].centerx - jogador.LARG // 2, cp["rect"].bottom)
                    tocar("checkpoint")
                    texto_flutuante(efeitos, cp["rect"].centerx, cp["rect"].top - 16, "CHECKPOINT!", (120, 255, 140))

            for ini in nivel["inimigos"]:
                ini.atualizar(blocos, jogador, nivel["tiros_ini"])
            if chefe:
                chefe.atualizar(blocos, jogador, nivel["tiros_ini"])
            for t in nivel["tiros_ini"]:
                t.atualizar(blocos)

            # tiros do jogador
            for t in nivel["tiros"]:
                t.atualizar(blocos)
                alvos = [i for i in nivel["inimigos"] if i.perigoso and t.rect.colliderect(i.rect)]
                acertou_chefe = chefe and chefe.vida > 0 and t.rect.colliderect(chefe.rect)
                if t.tipo == "carteira" and (alvos or acertou_chefe or t.vida == 0):
                    centro = t.rect.center
                    nivel["explosoes"].append(Explosao(centro))
                    for i in nivel["inimigos"]:
                        if math.dist(centro, i.rect.center) < 90:
                            i.atingir("carteira", jogador.rect.centerx)
                    if chefe and math.dist(centro, chefe.rect.center) < 110:
                        chefe.atingir("carteira")
                    t.vida = 0
                    tocar("explosao")
                    tremor = max(tremor, 10)
                    espalhar(efeitos, *centro, (255, 200, 60), n=18, forca=5, tam=8, vida=30)
                    espalhar(efeitos, *centro, (90, 90, 90), n=10, forca=3, gravidade=-0.05, tam=9, vida=36)
                elif alvos:
                    alvos[0].atingir(t.tipo, jogador.rect.centerx)
                    t.vida = 0
                elif acertou_chefe:
                    chefe.atingir(t.tipo)
                    t.vida = 0
                elif t.vida == 0 and t.rect.top <= ALTURA:  # bateu na parede
                    espalhar(efeitos, *t.rect.center, (255, 255, 255), n=4, forca=2, gravidade=0, tam=4, vida=12)
            nivel["tiros"] = [t for t in nivel["tiros"] if t.vida > 0]

            # soco
            caixa = jogador.caixa_soco()
            if caixa:
                for ini in nivel["inimigos"]:
                    if ini.perigoso and caixa.colliderect(ini.rect):
                        ini.atingir("soco", jogador.rect.centerx)
                if chefe and caixa.colliderect(chefe.rect):
                    chefe.atingir("soco")
                quebrados = [b for b in blocos if b.tipo == "B" and caixa.colliderect(b.rect)]
                if quebrados:
                    nivel["blocos"] = [b for b in blocos if b not in quebrados]
                    tocar("bloco")
                    tremor = max(tremor, 4)
                    cor_bloco = nivel["fase"]["cores"]["bloco"]
                    for b in quebrados:
                        espalhar(efeitos, *b.rect.center, (170, 120, 70), n=10, forca=4, tam=9, vida=34, para_cima=2)
                        espalhar(efeitos, *b.rect.center, cor_bloco, n=4, forca=3, tam=7, vida=30, para_cima=2)

            # dano no jogador
            perdeu = jogador.rect.top > ALTURA
            for ini in nivel["inimigos"]:
                if ini.perigoso and jogador.rect.colliderect(ini.rect):
                    if jogador.vy > 0 and jogador.rect.bottom - ini.rect.top < 16:
                        ini.atingir("pisao", jogador.rect.centerx)
                        jogador.vy = -8
                    elif not jogador.invencivel:
                        ini.attack_anim = max(ini.attack_anim, 14)
                        perdeu = True
            if chefe and chefe.vida > 0 and jogador.rect.colliderect(chefe.rect):
                if jogador.vy > 0 and jogador.rect.bottom - chefe.rect.top < 18:
                    chefe.atingir("pisao")
                    jogador.vy = -10
                elif not jogador.invencivel:
                    perdeu = True
            for t in nivel["tiros_ini"]:
                if jogador.rect.colliderect(t.rect) and not jogador.invencivel:
                    perdeu, t.vida = True, 0

            for ini in nivel["inimigos"]:
                if not ini.perigoso and not ini.pontuado:
                    ini.pontuado = True
                    jogador.pontos += PONTOS["inimigo"]
                    tocar("acerto")
                    espalhar(efeitos, *ini.rect.center, (255, 255, 255), n=10, forca=3.5, gravidade=0.1, vida=24)
                    texto_flutuante(efeitos, ini.rect.centerx, ini.rect.top - 8, f"+{PONTOS['inimigo']}")
            nivel["inimigos"] = [i for i in nivel["inimigos"]
                                 if i.estado != "removido" and i.rect.top < ALTURA]
            nivel["tiros_ini"] = [t for t in nivel["tiros_ini"] if t.vida > 0]
            nivel["explosoes"] = [e for e in nivel["explosoes"] if e.t > 0]
            if chefe and chefe.vida < vida_chefe_antes:  # chefe levou dano neste quadro
                tocar("chefe")
                tremor = max(tremor, 5)
                espalhar(efeitos, chefe.rect.centerx, chefe.rect.top + 30, (255, 230, 120), n=8, forca=4, vida=22)
            if chefe and chefe.vida <= 0:
                nivel["chefe"] = None
                nivel["aviso_van"] = 120
                jogador.pontos += PONTOS["chefe"]
                tocar("explosao")
                tocar("vitoria")
                tremor = 24
                for _ in range(5):
                    cx = chefe.rect.x + random.randint(0, chefe.rect.w)
                    cy = chefe.rect.y + random.randint(0, chefe.rect.h)
                    espalhar(efeitos, cx, cy, random.choice([(255, 200, 60), (255, 120, 60), (255, 255, 255)]),
                             n=12, forca=6, tam=9, vida=44)
                texto_flutuante(efeitos, chefe.rect.centerx, chefe.rect.top - 10, f"+{PONTOS['chefe']}")

            if perdeu:
                jogador.vidas -= 1
                nivel["tiros_ini"].clear()
                tocar("dano")
                tremor = 16
                if jogador.rect.top <= ALTURA:
                    espalhar(efeitos, *jogador.rect.center, (255, 80, 80), n=14, forca=4.5, vida=30)
                if jogador.vidas <= 0:
                    fim_de_jogo("game_over")
                else:
                    jogador.reiniciar()
                    nivel["fade"] = 14

            if nivel["van"] and not nivel["chefe"] and jogador.rect.colliderect(nivel["van"]):
                jogador.pontos += PONTOS["fase"]
                indice += 1
                tocar("vitoria")
                if indice >= len(FASES):
                    fim_de_jogo("vitoria")
                else:
                    nivel = carregar_fase(indice, jogador)
                    nivel["fade"] = 30

            nivel["aviso"] = max(0, nivel["aviso"] - 1)
            nivel["aviso_van"] = max(0, nivel.get("aviso_van", 0) - 1)
            efeitos = nivel.setdefault("efeitos", [])
            for e in efeitos:
                e.atualizar()
            efeitos[:] = [e for e in efeitos if e.vida > 0][-300:]

        # ----- câmera -----
        limite = max(0, nivel["largura"] - LARGURA)
        alvo = max(0, min(jogador.rect.centerx - LARGURA * 0.4 + jogador.direcao * 40, limite))
        if abs(alvo - cam) > LARGURA:      # trocou de fase ou renasceu longe: corta direto
            cam = alvo
        else:
            cam += (alvo - cam) * 0.1      # aproxima 10% por quadro (movimento suave)
        cam_x = int(cam)
        if tremor and estado == "jogando":
            tremor -= 1
            cam_x += random.randint(-tremor, tremor) // 2

        # ----- desenho -----
        desenhar_cenario(tela, nivel, cam_x, tiles)
        desenhar_checkpoints(tela, nivel, cam_x)
        if nivel["van"]:
            desenhar_van(tela, nivel["van"], cam_x, nivel["chefe"] is not None, fonte_p)
        for it in nivel["itens"]:
            it.desenhar(tela, cam_x, fonte_p)
        for ini in nivel["inimigos"]:
            ini.desenhar(tela, cam_x, fonte_p)
        if nivel["chefe"]:
            nivel["chefe"].desenhar(tela, cam_x, fonte_p)
        for t in nivel["tiros"]:
            t.desenhar(tela, cam_x)
        for t in nivel["tiros_ini"]:
            t.desenhar(tela, cam_x, fonte_p)
        for e in nivel["explosoes"]:
            e.desenhar(tela, cam_x)
        jogador.desenhar(tela, cam_x)
        for e in nivel.get("efeitos", []):
            e.desenhar(tela, cam_x, fonte)

        if estado == "titulo":
            escurecer(tela)
            texto_central(tela, fonte_grande, "FUGA HIPOTÉTICA", 80, (255, 230, 60))
            linhas = ["← →  andar     ESPAÇO  pular     ↓  abaixar",
                      "Z  soco (quebra blocos)     X  atirar",
                      "P  pausar     M  ligar/desligar som",
                      "Pegue as armas, derrote o chefe e fuja na van!"]
            for n, linha in enumerate(linhas):
                texto_central(tela, fonte, linha, 180 + n * 40)
            if recorde:
                texto_central(tela, fonte, f"Recorde: {recorde}", 350, (120, 255, 140))
            if (pygame.time.get_ticks() // 500) % 2:
                texto_central(tela, fonte, "Aperte ENTER para começar", 410, (255, 230, 60))
            pygame.display.flip()
            relogio.tick(FPS)
            continue

        if nivel.get("fade"):  # clareia a tela ao entrar na fase ou renascer
            escurecer(tela, min(255, nivel["fade"] * 9))
            nivel["fade"] -= 1
        desenhar_hud(tela, fonte, fonte_p, jogador, nivel)
        if not SOM_LIGADO:
            tela.blit(fonte_p.render("som desligado (M)", True, (255, 255, 255)), (22, 106))
        if nivel["aviso"] and estado != "pausado":
            texto_central(tela, fonte_grande, nivel["fase"]["nome"], 160)
        if nivel.get("aviso_van") and estado != "pausado":
            texto_central(tela, fonte_grande, "VAN LIBERADA!", 160, (255, 230, 60))
        if estado == "pausado":
            escurecer(tela)
            texto_central(tela, fonte_grande, "PAUSADO", 180)
            texto_central(tela, fonte, "P para continuar", 250)
        elif estado in ("game_over", "vitoria"):
            escurecer(tela, 120)
            if estado == "game_over":
                texto_central(tela, fonte_grande, "GAME OVER", 160, (255, 80, 80))
            else:
                texto_central(tela, fonte_grande, "VOCÊ ESCAPOU!", 160, (255, 230, 60))
            texto_central(tela, fonte, f"Pontos: {jogador.pontos}", 240)
            novo = jogador.pontos >= recorde and jogador.pontos > 0
            texto_central(tela, fonte, "NOVO RECORDE!" if novo else f"Recorde: {recorde}", 275,
                          (120, 255, 140))
            texto_central(tela, fonte, "R para jogar de novo", 330)

        pygame.display.flip()
        relogio.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
