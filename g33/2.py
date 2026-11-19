"""
Fuga Hipotética — plataforma 2D em Pygame

Controles:
  ← →      andar
  Espaço   pular (segurar = pulo mais alto)
  ↓        abaixar
  Z        soco (também quebra blocos 'B')
  X        atirar com a arma atual (sem arma = poder básico)
  R        reiniciar (game over / vitória)
  Esc      sair

Armas (itens no mapa):
  g  Arma comum      -> inimigo leva carimbo "CANCELADO" e some
  c  Lança-carteira  -> granada em arco; inimigos na explosão ficam passivos no mapa
  r  Raio            -> inimigo muda de skin e vai embora (não dá mais dano)
"""
import os
import glob
import math
import random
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

# munição ao pegar cada arma / recarga entre tiros (frames)
ARMAS = {
    "poder":    {"nome": "Poder",          "municao": None, "recarga": 30},
    "arma":     {"nome": "Arma comum",     "municao": 15,   "recarga": 12},
    "carteira": {"nome": "Lança-carteira", "municao": 5,    "recarga": 40},
    "raio":     {"nome": "Raio",           "municao": 8,    "recarga": 25},
}
DANO_CHEFE = {"soco": 1, "pisao": 1, "poder": 1, "arma": 1, "raio": 2, "carteira": 3}

# Legenda do mapa:
#   '#' chão   'B' bloco quebrável   'P' início   'V' van   'K' chefe
#   'E' burocrata   'S' sapo de capa   'F' panfleteiro
#   'g' arma comum  'c' lança-carteira  'r' raio
FASES = [
    {
        "nome": "Fase 1 - Rio de Janeiro",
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
            "    P              E      ##         S        F        B              K             V",
            "##############   ###########   ##################   #######################################",
            "##############   ###########   ##################   #######################################",
        ],
    },
    {
        "nome": "Fase 2 - São Paulo",
        "chefe": "fiscal",
        "cores": {"ceu": (165, 170, 180), "predios": (120, 125, 135),
                  "chao": (110, 110, 115), "bloco": (180, 90, 70)},
        "mapa": [
            "",
            "",
            "",
            "                                   BBBB",
            "                  ###                          ###",
            "",
            "          BB                              r",
            "        g                    ##                                     c",
            "    P               E                 S     E           F         B             K             V",
            "############   ############  ###  #############   ###########  ######################################",
            "############   ############  ###  #############   ###########  ######################################",
        ],
    },
    {
        "nome": "Fase 3 - Curitiba",
        "chefe": "juiz",
        "cores": {"ceu": (150, 175, 200), "predios": (70, 110, 80),
                  "chao": (95, 120, 85), "bloco": (140, 100, 70)},
        "mapa": [
            "",
            "",
            "",
            "",
            "                ##",
            "                                                       ##",
            "         BB             ###   c",
            "        g                                                         r",
            "    P             S   E          F            S   E           F B                 K             V",
            "###########   ###########   ###########   ###########   ###############################################",
            "###########   ###########   ###########   ###########   ###############################################",
        ],
    },
]

CHEFES = {
    "megafone": {"nome": "Deputado Megafone", "vida": 12, "cor": (200, 90, 40),
                 "falas": ["ATENÇÃO, POVO!", "EU FALO MAIS ALTO!", "MICROFONE LIGADO!",
                           "ISSO É UM ABSURDO!"]},
    "fiscal":   {"nome": "Fiscal do Pedágio", "vida": 14, "cor": (230, 190, 40),
                 "falas": ["Cadê o comprovante?", "Taxa extra!", "Volte amanhã.",
                           "Carimbo em três vias!"]},
    "juiz":     {"nome": "Juiz da Toga Gigante", "vida": 16, "cor": (30, 30, 40),
                 "falas": ["Ordem no tribunal!", "Recurso negado!", "Sessão encerrada!",
                           "Vou bater o martelo!"]},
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


def carregar_animacoes():
    """Procura assets/jogador/<estado>_<n>.png (PNG transparente).
    Estados: parado, andar, pulo, abaixar, soco. Sem arquivos = retângulo."""
    brutos = {}
    for estado in ("parado", "andar", "pulo", "abaixar", "soco"):
        arquivos = glob.glob(os.path.join(PASTA, "assets", "jogador", f"{estado}_*.png"))
        arquivos.sort(key=lambda a: int(os.path.splitext(a)[0].rsplit("_", 1)[1]))
        if arquivos:
            brutos[estado] = [pygame.image.load(a).convert_alpha() for a in arquivos]
    if not brutos:
        return {}
    ref = brutos.get("parado", next(iter(brutos.values())))[0]
    fator = ALTURA_SPRITE / ref.get_height()
    return {e: [pygame.transform.smoothscale(
                    i, (int(i.get_width() * fator), int(i.get_height() * fator))) for i in q]
            for e, q in brutos.items()}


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
        if self.no_chao and not self.abaixado:
            self.vy = -FORCA_PULO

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

        self.vy = min(self.vy + GRAVIDADE, VEL_MAX_QUEDA)
        self.no_chao, _ = mover_com_colisao(self, solidos)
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

    def desenhar(self, tela, cam_x):
        if self.invencivel and (self.invencivel // 4) % 2:
            return
        quadros = self.anims.get(self.estado()) or self.anims.get("parado")
        if quadros:
            img = quadros[(self.tempo_anim // 6) % len(quadros)]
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
    """tipos: burocrata (patrulha), sapo (pula e cospe balões), panfleteiro (arremessa folhetos).
    estado: ativo | cancelado | passivo | convertido"""
    COR = {"burocrata": (110, 110, 120), "sapo": (60, 160, 70), "panfleteiro": (190, 80, 160)}
    LARG, ALT = 34, 44

    def __init__(self, tipo, x, base):
        self.tipo = tipo
        self.rect = pygame.Rect(x, base - self.ALT, self.LARG, self.ALT)
        self.vx = -1.5 if tipo == "burocrata" else 0
        self.vy = 0
        self.estado = "ativo"
        self.timer = random.randint(0, 60)
        self.no_chao = False

    @property
    def perigoso(self):
        return self.estado == "ativo"

    def atingir(self, ataque, jogador_x):
        if self.estado != "ativo":
            return
        if ataque == "arma":
            self.estado, self.timer = "cancelado", 45
        elif ataque == "carteira":
            self.estado, self.vx = "passivo", 0
        elif ataque == "raio":
            self.estado = "convertido"
            self.vx = 3 if self.rect.centerx > jogador_x else -3
            self.timer = 240
        else:  # soco, pisão, poder
            self.estado, self.timer = "removido", 0

    def atualizar(self, solidos, jogador, tiros_ini):
        self.vy = min(self.vy + GRAVIDADE, VEL_MAX_QUEDA)
        if self.estado in ("cancelado", "convertido"):
            self.timer -= 1
            if self.timer <= 0:
                self.estado = "removido"
            if self.estado == "cancelado":
                return
        no_chao, bateu = mover_com_colisao(self, solidos)
        self.no_chao = no_chao
        if self.estado != "ativo":
            return

        self.timer += 1
        dist = jogador.rect.centerx - self.rect.centerx
        if self.tipo == "burocrata":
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
                if self.timer % 150 == 75 and abs(dist) < 450:
                    d = 1 if dist > 0 else -1
                    tiros_ini.append(TiroInimigo(self.rect.centerx, self.rect.top + 14, 4 * d, 0,
                                                 "INDEFERIDO", (240, 255, 240), tam=(100, 22)))
        elif self.tipo == "panfleteiro":
            if self.timer % 120 == 0 and abs(dist) < 480:
                d = 1 if dist > 0 else -1
                tiros_ini.append(TiroInimigo(self.rect.centerx, self.rect.top, 4.5 * d, -7,
                                             "", (255, 250, 200), gravidade=0.35, tam=(16, 12)))

    def desenhar(self, tela, cam_x, fonte):
        r = self.rect.move(-cam_x, 0)
        cor = {"passivo": (150, 180, 220), "convertido": (240, 200, 60)}.get(self.estado,
                                                                           self.COR[self.tipo])
        if self.tipo == "sapo":
            pygame.draw.ellipse(tela, cor, r.inflate(8, -8).move(0, 4))
            pygame.draw.rect(tela, (120, 30, 30), (r.x - 2, r.y + 18, r.w + 4, 10))  # capa
        else:
            pygame.draw.rect(tela, cor, r, border_radius=8)
            if self.tipo == "burocrata":
                pygame.draw.rect(tela, (200, 30, 30), (r.centerx - 3, r.y + 20, 6, 14))  # gravata
            else:
                pygame.draw.rect(tela, (255, 250, 200), (r.right - 6, r.y + 18, 10, 12))  # papel
        olho_y = r.top + 12
        for dx in (-6, 6):
            pygame.draw.circle(tela, (255, 255, 255), (r.centerx + dx, olho_y), 5)
            if self.estado == "passivo":
                pygame.draw.line(tela, (0, 0, 0), (r.centerx + dx - 4, olho_y), (r.centerx + dx + 4, olho_y), 2)
            else:
                pygame.draw.circle(tela, (0, 0, 0), (r.centerx + dx, olho_y), 2)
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
        self.vx, self.vy = 0, 0
        self.acordado = False
        self.timer = 0
        self.piscar = 0
        self.fala, self.tempo_fala = "", 0
        self.no_chao = True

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
        self.piscar = max(0, self.piscar - 1)
        self.tempo_fala = max(0, self.tempo_fala - 1)
        if self.timer % 200 == 0:
            self.falar()
        d = 1 if dist > 0 else -1
        estava_no_ar = not self.no_chao
        self.vy = min(self.vy + GRAVIDADE, VEL_MAX_QUEDA)

        if self.tipo == "megafone":
            self.vx = 1.2 * d if abs(dist) > 150 else 0
            if self.timer % 60 == 0:
                for _ in range(2):
                    x = jogador.rect.centerx + random.randint(-160, 160)
                    tiros_ini.append(TiroInimigo(x, -20, 0, 2, "BLÁ!", (255, 230, 120),
                                                 gravidade=0.15, tam=(48, 24)))
        elif self.tipo == "fiscal":
            if self.no_chao:
                self.vx = 0
            if self.timer % 90 == 0:
                tiros_ini.append(TiroInimigo(self.rect.centerx, self.rect.centery, 6 * d, 0,
                                             "TAXA", (255, 210, 120), tam=(52, 22)))
            if self.timer % 150 == 0 and self.no_chao:
                self.vy, self.vx = -12, 3 * d
        elif self.tipo == "juiz":
            if self.no_chao:
                self.vx = 0.8 * d
            if self.timer % 130 == 0 and self.no_chao:
                self.vy, self.vx = -14, 2.5 * d

        self.no_chao, _ = mover_com_colisao(self, solidos)
        if self.tipo == "juiz" and estava_no_ar and self.no_chao:  # pancada do martelo
            for v in (-6, 6):
                tiros_ini.append(TiroInimigo(self.rect.centerx, self.rect.bottom - 10, v, 0,
                                             "", (200, 200, 210), tam=(30, 18)))

    def desenhar(self, tela, cam_x, fonte):
        r = self.rect.move(-cam_x, 0)
        cor = (255, 255, 255) if self.piscar % 4 >= 2 else self.cor
        pygame.draw.rect(tela, cor, r, border_radius=12)
        pygame.draw.rect(tela, (240, 210, 170), (r.x + 16, r.y + 8, r.w - 32, 34), border_radius=8)
        for dx in (-10, 10):
            pygame.draw.circle(tela, (0, 0, 0), (r.centerx + dx, r.y + 24), 4)
        if self.tipo == "megafone":
            pygame.draw.polygon(tela, (230, 230, 230),
                                [(r.right, r.y + 50), (r.right + 30, r.y + 38), (r.right + 30, r.y + 72), (r.right, r.y + 60)])
        elif self.tipo == "fiscal":
            pygame.draw.rect(tela, (40, 40, 40), (r.x + 12, r.y - 6, r.w - 24, 12))  # quepe
        else:
            pygame.draw.rect(tela, (120, 80, 40), (r.right - 4, r.y + 40, 30, 14))   # martelo
        if self.tempo_fala:
            balao(tela, fonte, self.fala, r.centerx, r.top)


# ---------------- FASE ----------------
TIPO_INIMIGO = {"E": "burocrata", "S": "sapo", "F": "panfleteiro"}
TIPO_ITEM = {"g": "arma", "c": "carteira", "r": "raio"}


def carregar_fase(indice, jogador):
    fase = FASES[indice]
    nivel = {"fase": fase, "blocos": [], "inimigos": [], "itens": [], "van": None,
             "chefe": None, "tiros": [], "tiros_ini": [], "explosoes": [], "aviso": 120}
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


def desenhar_cenario(tela, nivel, cam_x):
    cores = nivel["fase"]["cores"]
    tela.fill(cores["ceu"])
    for x, h, w in nivel["predios"]:
        px = x - cam_x * 0.4
        if -w < px < LARGURA:
            pygame.draw.rect(tela, cores["predios"], (px, ALTURA - h - TILE, w, h))
    for b in nivel["blocos"]:
        r = b.rect.move(-cam_x, 0)
        if r.right < 0 or r.left > LARGURA:
            continue
        pygame.draw.rect(tela, cores["chao"] if b.tipo == "#" else cores["bloco"], r)
        pygame.draw.rect(tela, (0, 0, 0), r, 1)


def texto_central(tela, fonte, msg, y, cor=(255, 255, 255)):
    s, sombra = fonte.render(msg, True, cor), fonte.render(msg, True, (0, 0, 0))
    x = LARGURA // 2 - s.get_width() // 2
    tela.blit(sombra, (x + 2, y + 2))
    tela.blit(s, (x, y))


def desenhar_hud(tela, fonte, fonte_p, jogador, nivel):
    tela.blit(fonte.render(f"Vidas: {jogador.vidas}", True, (0, 0, 0)), (16, 12))
    arma = ARMAS[jogador.arma]["nome"]
    if jogador.municao is not None:
        arma += f" ({jogador.municao})"
    tela.blit(fonte.render(f"Arma: {arma}", True, (0, 0, 0)), (16, 40))
    chefe = nivel["chefe"]
    if chefe and chefe.acordado:
        w = 300
        x = LARGURA - w - 20
        tela.blit(fonte_p.render(chefe.nome, True, (0, 0, 0)), (x, 12))
        pygame.draw.rect(tela, (60, 0, 0), (x, 34, w, 14))
        pygame.draw.rect(tela, (230, 40, 40), (x, 34, w * max(0, chefe.vida) // chefe.vida_max, 14))
        pygame.draw.rect(tela, (0, 0, 0), (x, 34, w, 14), 2)


# ---------------- LOOP PRINCIPAL ----------------
def main():
    pygame.init()
    tela = pygame.display.set_mode((LARGURA, ALTURA))
    pygame.display.set_caption("Fuga Hipotética")
    relogio = pygame.time.Clock()
    fonte = pygame.font.Font(None, 32)
    fonte_p = pygame.font.Font(None, 24)
    fonte_grande = pygame.font.Font(None, 72)

    jogador = Jogador(carregar_animacoes())
    indice = 0
    nivel = carregar_fase(indice, jogador)
    estado = "jogando"

    rodando = True
    while rodando:
        # ----- eventos -----
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                rodando = False
            elif ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    rodando = False
                elif estado != "jogando" and ev.key == pygame.K_r:
                    jogador.vidas, indice, estado = 3, 0, "jogando"
                    nivel = carregar_fase(indice, jogador)
                elif estado == "jogando":
                    if ev.key == pygame.K_SPACE:
                        jogador.pular()
                    elif ev.key == pygame.K_z:
                        jogador.socar()
                    elif ev.key == pygame.K_x:
                        tiro = jogador.atirar()
                        if tiro:
                            nivel["tiros"].append(tiro)
            elif ev.type == pygame.KEYUP and ev.key == pygame.K_SPACE:
                jogador.soltar_pulo()

        # ----- lógica -----
        if estado == "jogando":
            blocos, chefe = nivel["blocos"], nivel["chefe"]
            jogador.atualizar(pygame.key.get_pressed(), blocos)

            for it in nivel["itens"][:]:
                if jogador.rect.colliderect(it.rect):
                    jogador.pegar_arma(it.tipo)
                    nivel["itens"].remove(it)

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
                elif alvos:
                    alvos[0].atingir(t.tipo, jogador.rect.centerx)
                    t.vida = 0
                elif acertou_chefe:
                    chefe.atingir(t.tipo)
                    t.vida = 0
            nivel["tiros"] = [t for t in nivel["tiros"] if t.vida > 0]

            # soco
            caixa = jogador.caixa_soco()
            if caixa:
                for ini in nivel["inimigos"]:
                    if ini.perigoso and caixa.colliderect(ini.rect):
                        ini.atingir("soco", jogador.rect.centerx)
                if chefe and caixa.colliderect(chefe.rect):
                    chefe.atingir("soco")
                nivel["blocos"] = [b for b in blocos
                                   if not (b.tipo == "B" and caixa.colliderect(b.rect))]

            # dano no jogador
            perdeu = jogador.rect.top > ALTURA
            for ini in nivel["inimigos"]:
                if ini.perigoso and jogador.rect.colliderect(ini.rect):
                    if jogador.vy > 0 and jogador.rect.bottom - ini.rect.top < 16:
                        ini.atingir("pisao", jogador.rect.centerx)
                        jogador.vy = -8
                    elif not jogador.invencivel:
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

            nivel["inimigos"] = [i for i in nivel["inimigos"]
                                 if i.estado != "removido" and i.rect.top < ALTURA]
            nivel["tiros_ini"] = [t for t in nivel["tiros_ini"] if t.vida > 0]
            nivel["explosoes"] = [e for e in nivel["explosoes"] if e.t > 0]
            if chefe and chefe.vida <= 0:
                nivel["chefe"] = None
                nivel["aviso_van"] = 120

            if perdeu:
                jogador.vidas -= 1
                nivel["tiros_ini"].clear()
                if jogador.vidas <= 0:
                    estado = "game_over"
                else:
                    jogador.reiniciar()

            if nivel["van"] and not nivel["chefe"] and jogador.rect.colliderect(nivel["van"]):
                indice += 1
                if indice >= len(FASES):
                    estado = "vitoria"
                else:
                    nivel = carregar_fase(indice, jogador)

            nivel["aviso"] = max(0, nivel["aviso"] - 1)
            nivel["aviso_van"] = max(0, nivel.get("aviso_van", 0) - 1)

        # ----- desenho -----
        cam_x = max(0, min(jogador.rect.centerx - LARGURA // 3, nivel["largura"] - LARGURA))
        desenhar_cenario(tela, nivel, cam_x)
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

        desenhar_hud(tela, fonte, fonte_p, jogador, nivel)
        if nivel["aviso"]:
            texto_central(tela, fonte_grande, nivel["fase"]["nome"], 160)
        if nivel.get("aviso_van"):
            texto_central(tela, fonte_grande, "VAN LIBERADA!", 160, (255, 230, 60))
        if estado == "game_over":
            texto_central(tela, fonte_grande, "GAME OVER", 180, (255, 80, 80))
            texto_central(tela, fonte, "R para recomeçar", 250)
        elif estado == "vitoria":
            texto_central(tela, fonte_grande, "VOCÊ ESCAPOU!", 180, (255, 230, 60))
            texto_central(tela, fonte, "R para jogar de novo", 250)

        pygame.display.flip()
        relogio.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()