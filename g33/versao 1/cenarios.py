import math
import random
import pygame
from config import LARGURA, ALTURA, TILE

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


