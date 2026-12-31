"""Desenha o que entrou com o mapa da viagem: barco, tronco e pedra do rio, bonde, bondinho, bola, caramelo e osso,
a toca, os bichos do esgoto (rato, barata, jacaré), o quati chefe, o cenário do esgoto (f0) e o mapa.
Rode com:  python ferramentas/desenhar_viagem.py"""
import math, os
import numpy as np
from PIL import Image, ImageDraw
from desenhar_caju import Tela, salvar, SAIDA, CONTORNO, OSSO, OURO, SAPATO
from desenhar_objetos import el, img, VERDE, PEDRA, METAL, VERM, AZUL, MADEIRA, BARRO

CARAMELO = [(110, 54, 16), (150, 82, 28), (190, 114, 44), (220, 148, 66), (240, 180, 98), (255, 216, 150)]
CINZA = [(44, 38, 52), (66, 58, 76), (92, 82, 102), (120, 110, 130), (152, 142, 160), (196, 188, 204)]
PELE = [(130, 50, 60), (168, 78, 84), (206, 110, 112), (232, 144, 142), (248, 178, 172), (255, 214, 206)]
BARATA = [(50, 16, 8), (82, 28, 12), (120, 44, 16), (160, 66, 24), (200, 98, 40), (244, 156, 86)]
JACA = [(18, 48, 26), (30, 74, 36), (46, 102, 46), (70, 132, 58), (104, 164, 78), (164, 208, 122)]
QUATI = [(50, 26, 18), (80, 44, 28), (116, 68, 42), (150, 94, 58), (184, 124, 80), (224, 172, 124)]
CREME = [(140, 104, 72), (178, 142, 104), (208, 176, 136), (232, 206, 168), (246, 228, 198), (255, 246, 226)]


def perna(t, x, y, a, b, c1, c2, r, rampa, pe=None):
    """coxa e canela: a, b = ângulos; devolve onde ficou o pé"""
    a, b = math.radians(a), math.radians(b)
    jx, jy = x + c1 * math.sin(a), y + c1 * math.cos(a); fx, fy = jx + c2 * math.sin(b), jy + c2 * math.cos(b)
    t.pintar(t.tubo([(x, y), (jx, jy), (fx, fy)], [r, r * .72, r * .55]), rampa, r)
    t.pintar(t.poli(el(fx + r * .4, fy, r * .85, r * .5)), pe or rampa, 4)
    return fx, fy


# ---------------------------------------------------------------- caramelo
def cachorro(q=None, cava=None):
    """q = quadro da corrida (0 a 5); cava = quadro de cavar (0 ou 1); sem nada = parado"""
    t = Tela(140, 104); f = 0 if q is None else q / 6 * 2 * math.pi; corre = q is not None
    s = math.sin(f); c = math.cos(f); dy = -abs(s) * 5 if corre else 0; inc = 9 if cava is not None else 0
    cam = lambda x, y: (x, y + dy + (x - 70) * inc / 60)
    frente = (44 * s, 44 * s - 24) if corre else (((-40, 30), (20, 80))[cava] if cava is not None else (0, 0))
    tras = (-44 * s, -44 * s - 22) if corre else ((12, -14))
    frente2 = (44 * math.sin(f - .9), 44 * math.sin(f - .9) - 24) if corre else (((20, 80), (-40, 30))[cava] if cava is not None else (4, 0))
    tras2 = (-44 * math.sin(f - .9), -44 * math.sin(f - .9) - 22) if corre else (16, -10)
    esc = [CARAMELO[0]] + CARAMELO[:5]
    perna(t, *cam(92, 62), *frente2, 15, 14, 6, esc); perna(t, *cam(44, 62), *tras2, 15, 14, 7, esc)
    x, y = cam(30, 46); r = 8 * c if corre else 0                       # rabo enrolado para cima
    t.pintar(t.tubo([(x, y), (x - 16, y - 12 + r), (x - 14, y - 28 + r), (x - 2, y - 32 + r)], [6, 6, 5, 3]), CARAMELO, 6)
    t.pintar(t.tubo([cam(38, 52), cam(66, 53), cam(94, 50)], [16, 14, 17]), CARAMELO, 16)
    t.pintar(t.tubo([cam(48, 63), cam(88, 62)], [4, 6]), CREME, 6, 0)
    perna(t, *cam(94, 60), *frente, 16, 14, 7, CARAMELO, CREME); perna(t, *cam(40, 58), *tras, 17, 14, 9, CARAMELO, CREME)
    h = lambda x, y: (x, y + dy + inc * 2.4)
    t.pintar(t.tubo([h(96, 46), h(106, 32)], [13, 12]), CARAMELO, 12)
    t.pintar(t.poli([h(*p) for p in ((94, 20), (104, 11), (117, 13), (124, 24), (122, 36), (108, 42), (96, 36))]), CARAMELO, 15)
    t.pintar(t.poli([h(*p) for p in ((114, 25), (128, 26), (135, 31), (133, 38), (116, 40))]), CREME, 8)
    x, y = h(130, 25); t.pintar(t.poli(el(x, y + 2, 4, 3)), SAPATO, 3, 1)
    if corre or cava is not None:
        x, y = h(121, 40); t.pintar(t.poli(el(x, y + 3, 4, 6)), PELE, 4, 1)
    x, y = h(114, 21); t.ponto(x, y, (20, 12, 16), 4, 6); t.ponto(x + 1, y + 1, (255, 255, 255), 2, 2)
    b = 5 * c if corre else 0                                           # orelha caída
    t.pintar(t.poli([h(97, 14), h(106, 13), h(103, 24 + b), h(95, 36 + b), h(88, 30 + b)]), esc, 7)
    t.pintar(t.tubo([h(92, 42), h(104, 47)], [4, 4]), VERM, 4, 1); x, y = h(101, 50); t.pintar(t.poli(el(x, y, 4, 4)), OURO, 3, 1)
    return img(t)


def osso():
    t = Tela(56, 30); t.pintar(t.tubo([(13, 15), (43, 15)], [5, 5]), OSSO, 6)
    for x in (10, 46):
        for y in (9, 21): t.pintar(t.poli(el(x, y, 7, 6)), OSSO, 6)
    t.pintar(t.tubo([(13, 15), (43, 15)], [4, 4]), OSSO, 6, 0)
    return img(t)


def chinelo():
    t = Tela(74, 44); S = [(20, 60, 110), (30, 90, 160), (44, 124, 206), (74, 156, 232), (130, 196, 248), (206, 236, 255)]
    t.pintar(t.poli([(5, 24), (10, 11), (26, 9), (42, 12), (58, 8), (69, 16), (69, 29), (58, 37), (42, 32), (26, 35), (10, 34)]), S, 9, 3)
    t.pintar(t.poli([(11, 22), (15, 15), (27, 14), (43, 17), (57, 14), (63, 19), (63, 27), (56, 31), (43, 27), (27, 30), (15, 29)]), [(196, 200, 214), (218, 222, 232), (236, 238, 244), (246, 248, 252), (255, 255, 255), (255, 255, 255)], 8, 0)
    for y in (12, 32): t.pintar(t.tubo([(57, 22), (46, (22 + y) / 2 - (1 if y < 22 else -1)), (32, y)], [3.4, 3, 2.6]), OURO, 3, 1)
    t.pintar(t.poli(el(57, 22, 4, 4)), OURO, 3, 1)
    return img(t)


def brigadeiro():
    C = [(38, 16, 10), (62, 28, 16), (88, 42, 24), (118, 62, 36), (152, 88, 56), (202, 144, 108)]; r = np.random.default_rng(3)
    t = Tela(56, 56); f = [(150, 24, 60), (190, 40, 84), (226, 70, 116), (246, 110, 150), (255, 160, 190), (255, 214, 226)]
    t.pintar(t.poli([(8, 32), (13, 35), (18, 31), (23, 35), (28, 31), (33, 35), (38, 31), (43, 35), (48, 32), (43, 52, 1), (13, 52, 1)], False), f, 8)
    m = t.pintar(t.poli(el(28, 23, 18, 18, 20)), C, 17)
    for x in range(14, 46, 6): t.pintar(t.poli([(x - 4, 38), (x, 33), (x + 4, 38)], False), f, 4, 0)
    for _ in range(34):
        x, y = int(r.integers(12, 44)), int(r.integers(7, 36))
        if m[y, min(55, x + 3)] and m[y, x]: w, h = ((4, 2), (2, 4))[int(r.integers(2))]; t.ponto(x, y, C[int(r.integers(4, 6))], w, h)
    return img(t)


def sombrinha():
    t = Tela(130, 132); t.pintar(t.tubo([(65, 22), (65, 118)], [2.6, 2.6]), METAL, 3); t.pintar(t.tubo([(65, 104), (65, 124)], [5, 5]), MADEIRA, 5)
    m = t.pintar(t.poli([(5, 62), (14, 34), (38, 13), (65, 7), (92, 13), (116, 34), (125, 62), (112, 55), (100, 62), (88, 55), (76, 63), (65, 56), (54, 63), (42, 55), (30, 62), (18, 55)]), VERM, 26, 3)
    B = (4, 30, 53, 77, 100, 126); cores = (AZUL, OURO, VERM, VERDE, AZUL)
    for i, c in enumerate(cores): t.pintar(t.poli([(65 + (B[i] - 65) * .1, 6), (65 + (B[i + 1] - 65) * .1, 6), (B[i + 1], 66), (B[i], 66)], False), c, 16, 0, dentro=m)
    for b in B[1:-1]: t.pintar(t.tubo([(65 + (b - 65) * .1, 8), (b, 60)], [.8, .8]), [CONTORNO] * 6, 3, 0, dentro=m)
    t.pintar(t.poli(el(65, 6, 4, 4)), OURO, 3)
    return img(t)


def mao(n):                                             # mão do par ou ímpar, com n dedos levantados
    P = [(122, 66, 44), (164, 98, 66), (206, 138, 96), (234, 174, 128), (250, 206, 164), (255, 232, 204)]
    t = Tela(76, 96); X = [(24, 20), (36, 12), (48, 15), (59, 26)]
    t.pintar(t.poli([(26, 76), (58, 76), (60, 95, 1), (24, 95, 1)], False), AZUL, 12)
    if n == 5: t.pintar(t.tubo([(26, 66), (14, 54), (8, 42)], [8, 7, 5.5]), P, 7)
    t.pintar(t.poli([(18, 46), (30, 40), (56, 40), (66, 48), (65, 66), (57, 80), (27, 80), (18, 66)]), P, 20)
    for i, (x, y) in enumerate(X):
        if i < min(n, 4): t.pintar(t.tubo([(x, 50), (x, y)], [6.4, 5.4]), P, 6)
        else: t.pintar(t.poli(el(x, 48, 7, 8)), P, 7)
    if n < 5: t.pintar(t.tubo([(22, 66), (36, 62), (48, 60)], [7, 7, 5.5]), P, 7)
    return img(t)


def pista():                                            # tabuinha com uma mão riscada; o número o jogo escreve por cima
    t = Tela(68, 74); G = (222, 206, 170)
    t.pintar(t.tubo([(34, 30), (34, 73)], [4, 4]), MADEIRA, 5)
    t.pintar(t.poli([(4, 8), (62, 4), (64, 40), (6, 43)]), MADEIRA, 7, 3)
    for y in (17, 30): t.pintar(t.tubo([(6, y + 1), (62, y - 2)], [.7, .7]), [(92, 50, 24)] * 6, 1, 0)
    for a in ([(12, 25), (13, 35), (24, 35), (26, 25)], [(12, 26), (11, 16)], [(16, 25), (16, 12)], [(21, 25), (22, 13)], [(26, 26), (28, 17)]): t.pintar(t.tubo(a, [1.1] * len(a)), [G] * 6, 1, 0)
    return img(t)


def toca(aberta):
    t = Tela(170, 60); T = BARRO[:3] + MADEIRA[3:4] + BARRO[3:5]
    if aberta:
        t.pintar(t.poli(el(85, 36, 66, 19, 24)), T, 9); t.pintar(t.poli(el(85, 37, 54, 13, 24)), [(10, 6, 14)] * 6, 9, 0)
        for x in (70, 98): t.pintar(t.tubo([(x, 6), (x, 48)], [3, 3]), MADEIRA, 3)
        for y in (14, 25, 36): t.pintar(t.tubo([(70, y), (98, y)], [2.4, 2.4]), MADEIRA, 3)
        for x, y, r in ((18, 44, 11), (150, 44, 12), (36, 51, 8), (134, 51, 8)): t.pintar(t.poli(el(x, y, r, r * .7)), T, 7)
    else:
        t.pintar(t.poli([(8, 54), (28, 40), (54, 31), (86, 26), (116, 32), (144, 41), (162, 54)]), T, 16)
        for x, y, r in ((22, 52, 7), (150, 52, 8), (60, 53, 6), (112, 53, 7)): t.pintar(t.poli(el(x, y, r, r * .7)), T, 5)
        for x, y in ((66, 44), (100, 41)):                              # pegadas de cachorro
            t.pintar(t.poli(el(x, y + 3, 6, 4.6)), OSSO[3:] + OSSO[5:] * 3, 4, 1)
            for u, v in ((-7, -4), (-2.4, -7), (2.6, -7), (7, -4)): t.pintar(t.poli(el(x + u, y + v, 2.2, 2.6)), OSSO[3:] + OSSO[5:] * 3, 2, 1)
    return img(t)


def bueiro():
    t = Tela(130, 26); t.pintar(t.poli(el(65, 14, 58, 9, 24)), METAL[:5] + METAL[4:5], 6); t.pintar(t.poli(el(65, 13, 46, 6, 24)), METAL[:4] + METAL[2:4], 4, 1)
    for x in range(34, 100, 9): t.ponto(x, 11, METAL[0], 4, 4)
    return img(t)


# ---------------------------------------------------------------- rio
def barco(cor):
    t = Tela(196, 74); R = cor
    t.pintar(t.poli([(6, 20), (24, 24, 1), (168, 24, 1), (190, 10), (180, 44), (160, 64), (34, 64), (14, 46)]), R, 24, 3)
    t.pintar(t.poli([(8, 19), (24, 22, 1), (166, 22, 1), (190, 9), (188, 18), (168, 32, 1), (22, 32, 1), (8, 27)]), MADEIRA, 6)
    m = t.poli([(12, 42), (182, 38), (179, 47), (16, 50)]); t.pintar(m, OURO, 6, 0)
    t.pintar(t.poli([(0, 14), (12, 14), (14, 40), (2, 40)], False), METAL, 8)                # motor
    return img(t)


def tronco_rio():
    t = Tela(150, 48); t.pintar(t.poli([(8, 10), (134, 10), (134, 40), (8, 40)]), MADEIRA, 16)
    for i in range(18, 122, 5): t.ponto(i, 16 + (i * 7) % 17, MADEIRA[0], 5, 1)
    t.pintar(t.poli(el(136, 25, 9, 15)), OSSO[1:] + OSSO[4:5], 9); t.pintar(t.poli(el(136, 25, 4, 7)), MADEIRA[2:] + MADEIRA[4:6], 5, 1)
    t.pintar(t.tubo([(60, 12), (54, 3)], [5, 4]), MADEIRA, 4)
    for x in (48, 66): t.pintar(t.poli(el(x, 5, 8, 4)), VERDE, 4, 1)
    return img(t)


def pedra_rio():
    t = Tela(124, 96); t.pintar(t.poli([(10, 90), (14, 58), (32, 34), (48, 12), (72, 8), (92, 30), (110, 52), (116, 90)]), PEDRA, 26, 3)
    t.pintar(t.poli([(66, 90), (72, 60), (92, 52), (108, 66), (112, 90)]), PEDRA[:1] + PEDRA[:5], 14, 1)
    for x in range(40, 82, 3): t.ponto(x, 11 + abs(x - 60) // 3 + (x * 5) % 4, VERDE[2 + x % 3], 4, 5 + (x * 7) % 6)
    return img(t)


def rampa():
    t = Tela(190, 84); t.pintar(t.poli([(6, 78), (150, 16), (182, 14), (182, 78)], False), MADEIRA, 16)
    for i in range(6): t.pintar(t.tubo([(30 + i * 24, 66 - i * 10), (30 + i * 24, 76)], [2, 2]), MADEIRA[:3] * 2, 2, 1)
    for i in range(4):
        x = 34 + i * 34; y = 64 - i * 14.6
        t.pintar(t.poli([(x, y), (x + 16, y - 7), (x + 26, y - 1), (x + 10, y + 6)], False), OURO, 5, 1)
    return img(t)


def cais():
    t = Tela(300, 120)
    for x in (24, 96, 170, 244, 280): t.pintar(t.tubo([(x, 24), (x, 116)], [8, 8]), MADEIRA[:5] + MADEIRA[4:5], 8)
    for x in range(2, 290, 36): t.pintar(t.poli([(x + 2, 10), (x + 36, 10), (x + 36, 28), (x + 2, 28)], False), MADEIRA, 8)
    return img(t)


# ---------------------------------------------------------------- bonde e bondinho
def bonde():
    t = Tela(260, 118); A = [(150, 84, 12), (196, 120, 20), (232, 160, 32), (250, 192, 56), (255, 218, 106), (255, 240, 180)]
    t.pintar(t.poli([(10, 22), (30, 8), (230, 8), (250, 22)], False), OSSO, 9)
    for x in (16, 62, 108, 154, 200, 240): t.pintar(t.poli([(x, 22), (x + 6, 22), (x + 6, 66), (x, 66)], False), A, 4, 1)
    for x, c in ((40, VERM), (86, AZUL), (132, VERDE), (178, VERM), (222, AZUL)):                # passageiros
        t.pintar(t.poli([(x - 9, 48), (x + 9, 48), (x + 11, 68), (x - 11, 68)]), c, 8, 1); t.pintar(t.poli(el(x, 40, 8, 9)), CARAMELO, 7, 1)
    t.pintar(t.poli([(8, 62), (252, 62), (250, 92), (10, 92)], False), A, 13)
    t.pintar(t.poli([(8, 80), (252, 80), (250, 87), (10, 87)], False), AZUL, 5, 0)
    for x in (56, 88, 172, 204): t.pintar(t.poli(el(x, 100, 13, 13, 18)), SAPATO, 7); t.pintar(t.poli(el(x, 100, 5, 5)), METAL, 4, 0)
    t.pintar(t.poli(el(246, 72, 5, 6)), OURO[2:] + OURO[4:], 4, 1)
    return img(t)


def bondinho(larga=False):
    L = 236 if larga else 168; t = Tela(L, 126); m = L / 2
    t.pintar(t.tubo([(m, 4), (m, 40)], [5, 6]), METAL, 6)
    for x in (m - 14, m + 14): t.pintar(t.poli(el(x, 7, 7, 6)), SAPATO, 5)
    t.pintar(t.poli([(10, 60), (26, 54), (L - 26, 54), (L - 10, 60), (L - 12, 100), (L - 34, 120), (34, 120), (12, 100)]), VERM, 22, 3)
    n = 4 if larga else 3; w = (L - 44) / n
    for i in range(n):
        x = 22 + i * w; v = t.pintar(t.poli([(x + 3, 64), (x + w - 3, 64), (x + w - 3, 94), (x + 3, 94)], False), AZUL[:5] + AZUL[4:5], 12)
        for k in range(24):
            for u in (0, 1, 2, 3, 4): t.img[66 + k, int(x + w * .6 - k * .5 + u)] = AZUL[5] + (255,)
    t.pintar(t.poli([(4, 44, 1), (L - 4, 44, 1), (L - 4, 56, 1), (4, 56, 1)], False), OSSO, 6)
    return img(t)


def escada():
    t = Tela(76, 420)
    for x in (12, 64): t.pintar(t.tubo([(x, 4), (x, 416)], [6, 6]), METAL, 6)
    for y in range(24, 416, 34): t.pintar(t.tubo([(12, y), (64, y)], [4.5, 4.5]), METAL, 5)
    return img(t)


def bola():
    t = Tela(44, 44); m = t.pintar(t.poli(el(22, 22, 18, 18, 24)), [(120, 124, 146), (170, 176, 194), (212, 216, 228), (238, 240, 246), (255, 255, 255), (255, 255, 255)], 16)
    t.pintar(t.poli(el(22, 22, 6, 6, 5), False), SAPATO, 6, 0, dentro=m)
    for i in range(5):
        a = i * 2 * math.pi / 5; t.pintar(t.poli(el(22 + 18 * math.cos(a), 22 + 18 * math.sin(a), 6, 6)), SAPATO, 6, 0, dentro=m)
        t.pintar(t.tubo([(22, 22), (22 + 14 * math.cos(a), 22 + 14 * math.sin(a))], [.9, .9]), SAPATO, 6, 0, dentro=m)
    return img(t)


# ---------------------------------------------------------------- bichos do esgoto
def rato(q):
    t = Tela(118, 74); s = (1, 0, -1, 0)[q]; k = abs(s) * 2
    t.pintar(t.tubo([(26, 50), (12, 46 - s * 4), (6, 30), (12, 18 + s * 3)], [3.4, 3, 2.4, 1.6]), PELE, 3)
    for x, v in ((38, -s), (78, s)): perna(t, x, 54, 34 * v, 34 * v - 10, 7, 7, 4.5, PELE)
    t.pintar(t.poli([(22, 54), (26, 34), (44, 24 - k), (68, 28 - k), (84, 40), (80, 58), (50, 62), (30, 62)]), CINZA, 19)
    for x, v in ((46, s), (70, -s)): perna(t, x, 56, 34 * v, 34 * v - 10, 7, 7, 5, PELE)
    t.pintar(t.poli([(70, 34 - k), (84, 28 - k), (98, 38 - k), (110, 48 - k), (98, 56 - k), (76, 54 - k)]), CINZA, 13)
    t.pintar(t.poli(el(77, 27 - k, 8, 9)), CINZA, 7); t.pintar(t.poli(el(78, 28 - k, 4.6, 5.6)), PELE, 5, 0)
    t.pintar(t.poli(el(110, 47 - k, 4, 3.4)), PELE, 3, 1); t.ponto(92, 38 - k, (255, 70, 50), 5, 5); t.ponto(94, 39 - k, (255, 230, 160), 2, 2)
    t.ponto(100, 55 - k, (255, 255, 240), 3, 7)
    for y in (0, 4): t.ponto(98, 48 - k + y, CINZA[5], 8, 1)
    return img(t)


def barata(q):
    """0 e 1 andando, 2 e 3 voando"""
    t = Tela(132, 96); voa = q > 1; s = 1 if q % 2 else -1
    if voa:
        for a, r in ((-1, .9), (1, 1)):
            y = 8 if s > 0 else 30; t.pintar(t.poli([(78, 40), (52 - a * 9, y), (22 - a * 9, y + 1), (16 - a * 6, y + 12), (48, 46)]), [(150, 110, 70), (186, 146, 98), (214, 178, 126), (234, 206, 160), (246, 226, 188), (255, 244, 220)], 12)
    for i, x in enumerate((40, 60, 80)):
        d = s * (4 if i % 2 else -4)
        t.pintar(t.tubo([(x, 60), (x - 8 + d, 70), (x - 14 + d * 2, 82 if not voa else 78)], [3.4, 2.6, 1.8]), BARATA, 3)
    t.pintar(t.poli([(12, 58), (22, 40), (50, 30), (80, 32), (94, 46), (90, 62), (60, 70), (26, 68)]), BARATA, 20)
    t.pintar(t.tubo([(16, 56), (52, 46), (88, 46)], [.8, .8, .8]), BARATA[:1] * 6, 3, 0)
    for x in (32, 46, 60): t.pintar(t.tubo([(x, 48), (x - 5, 64)], [.8, .8]), BARATA[:1] * 6, 3, 0)
    t.pintar(t.poli([(80, 32), (96, 34), (104, 48), (98, 62), (84, 62)]), BARATA[1:] + BARATA[5:], 11)
    t.pintar(t.poli(el(106, 52, 9, 9)), BARATA, 8); t.ponto(108, 46, (255, 240, 120), 6, 6); t.ponto(111, 48, (20, 10, 10), 3, 3)
    for v in (0, 10): t.pintar(t.tubo([(110, 46), (118, 26 + v + s * 2), (128, 16 + v * 1.6 - s * 3)], [1.7, 1.3, 1]), BARATA[1:] + BARATA[5:], 2)
    return img(t)


def jacare(q):
    """0 e 1 andando, 2 de boca aberta"""
    t = Tela(262, 110); s = (1, -1, 0)[q]; ab = 1 if q == 2 else 0
    t.pintar(t.poli([(92, 58), (60, 62), (30, 74 + s * 3), (4, 70 + s * 5), (28, 90), (64, 94), (96, 92)]), JACA, 16)
    for x, v in ((92, -s), (150, s)): perna(t, x, 82, 24 * v, 24 * v + 8, 9, 9, 8, JACA[:1] + JACA[:5])
    t.pintar(t.poli([(66, 72), (84, 52), (122, 44), (162, 48), (180, 64), (172, 90), (120, 97), (80, 94)]), JACA, 26, 3)
    t.pintar(t.poli([(84, 90), (120, 88), (164, 86), (160, 95), (120, 98), (88, 96)]), CREME, 6, 0)
    for i, x in enumerate(range(24, 160, 17)): y = (72, 66, 60, 55, 49, 45, 43, 45)[min(7, i)]; t.pintar(t.poli([(x - 8, y + 6), (x, y - 7), (x + 8, y + 5)], False), JACA[1:] + JACA[5:], 5, 1)
    for x, v in ((104, s), (162, -s)): perna(t, x, 82, 24 * v, 24 * v + 8, 10, 10, 9, JACA)
    if ab: t.pintar(t.poli([(172, 60), (214, 62), (246, 72), (240, 80), (180, 82)]), [(96, 14, 26), (130, 24, 36), (170, 40, 50), (200, 60, 66), (220, 90, 92), (240, 130, 126)], 9)
    j = 9 * ab
    t.pintar(t.poli([(166, 74 + j * .5), (206, 78 + j), (252, 80 + j * 1.6), (250, 90 + j * 1.6), (204, 94 + j * .6), (166, 92)]), JACA[:5] + CREME[3:4], 9)
    for x in range(200, 246, 9): t.pintar(t.poli([(x, 81 + j * 1.2), (x + 3, 73 + j * 1.2), (x + 6, 81 + j * 1.2)], False), OSSO[3:] + OSSO[5:] * 3, 3, 1)
    u = -16 * ab
    t.pintar(t.poli([(160, 58), (172, 44), (190, 42), (202, 56 + u * .3), (240, 62 + u), (256, 66 + u * 1.3), (254, 78 + u * 1.3), (206, 80 + u * .4), (166, 82)]), JACA, 15, 3)
    for x in range(208, 252, 9): y = 78 + u * (.4 + (x - 206) / 60); t.pintar(t.poli([(x, y), (x + 3, y + 8), (x + 6, y)], False), OSSO[3:] + OSSO[5:] * 3, 3, 1)
    t.pintar(t.poli(el(184, 42, 10, 9)), JACA, 8); t.pintar(t.poli(el(186, 41, 6, 6)), OURO[3:] + OURO[5:] * 3, 5, 1); t.ponto(187, 37, (16, 10, 14), 3, 9)
    t.ponto(246, 62 + u * 1.3, JACA[0], 4, 3)
    return img(t)


# ---------------------------------------------------------------- chefe: quati ladrão (folha de 6 quadros)
def quati(q):
    """0 a 2 andando, 3 se preparando, 4 atacando, 5 cansado"""
    t = Tela(330, 300); s = (0, 1, -1, 0, 0, 0)[q]; b = {3: 14, 4: -4, 5: 12}.get(q, 0); fr = {3: -10, 4: 20}.get(q, 0)
    P = lambda *pts: [(x + (fr * max(0, (200 - y) / 150)), y + b * max(0, (270 - y) / 200), *r) for x, y, *r in pts]
    # rabo de anéis
    cauda = P((118, 224), (70, 226), (44, 190), (40, 140), (58, 92 + s * 6), (86, 66 + s * 8)); r = [15, 17, 18, 17, 14, 9]
    t.pintar(t.tubo(cauda, r), QUATI, 16)
    for i in range(1, 6):
        for f in (.2, .7):
            if i == 5 and f > .5: continue
            (x0, y0, *_), (x1, y1, *_) = cauda[i - 1], cauda[i]; x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f; g = r[i - 1] + (r[i] - r[i - 1]) * f
            d = math.hypot(x1 - x0, y1 - y0); u, v = (x1 - x0) / d, (y1 - y0) / d
            if int(i * 2 + (f > .5)) % 2: t.pintar(t.poli([(x - v * g - u * 7, y + u * g - v * 7), (x - v * g + u * 7, y + u * g + v * 7), (x + v * g + u * 7, y - u * g + v * 7), (x + v * g - u * 7, y - u * g - v * 7)], False), CREME, 13, 0, dentro=t.tubo(cauda, r))
    # saco nas costas
    t.pintar(t.poli(P((92, 120), (112, 92), (142, 92), (156, 122), (150, 164), (120, 176), (94, 160))), [(96, 80, 52), (130, 110, 72), (164, 142, 98), (194, 172, 124), (218, 198, 152), (240, 226, 188)], 24)
    x, y = P((112, 132))[0][:2]; t.pintar(t.poli(el(x + 8, y, 11, 11)), OURO, 9)
    # pernas e corpo
    for x, v in ((146, s), (188, -s)):
        a = 26 * v; fx, fy = perna(t, x, 222, a, a - 12, 24, 22, 15, QUATI, SAPATO)
        t.pintar(t.poli([(fx - 12, fy + 8, 1), (fx - 10, fy - 6), (fx + 10, fy - 6), (fx + 26, fy + 1), (fx + 26, fy + 8, 1)]), SAPATO, 8)
    t.pintar(t.poli(P((132, 230), (128, 176), (140, 134), (166, 118), (194, 124), (210, 158), (210, 210), (200, 236), (164, 244))), QUATI, 36, 3)
    t.pintar(t.poli(P((160, 232), (162, 176), (176, 142), (198, 146), (206, 190), (200, 230))), CREME, 20, 0)
    # cabeça de focinho comprido
    t.pintar(t.poli(P((146, 62), (152, 40), (168, 42), (172, 60))), QUATI, 9); t.pintar(t.poli(P((190, 52), (200, 34), (212, 42), (210, 62))), QUATI, 9)
    t.pintar(t.poli(P((142, 92), (146, 64), (168, 50), (200, 52), (220, 70), (224, 96), (206, 118), (168, 122), (148, 112))), QUATI, 30, 3)
    t.pintar(t.poli(P((160, 86), (172, 68), (198, 66), (216, 76), (222, 92), (192, 98), (168, 100))), QUATI[:1] * 2 + QUATI[:4], 12, 0)       # máscara
    t.pintar(t.poli(P((202, 80), (240, 84), (272, 74), (280, 84), (272, 98), (236, 110), (204, 112))), CREME, 15)
    x, y = P((276, 80))[0][:2]; t.pintar(t.poli(el(x, y, 9, 8)), SAPATO, 7)
    for u in ((178, 80), (206, 78)):
        x, y = P(u)[0][:2]; t.pintar(t.poli(el(x, y, 9, 10)), [(255, 255, 255)] * 6, 6, 1)
        if q == 5: t.ponto(x - 7, y - 1, (20, 12, 16), 14, 4)
        else: t.pintar(t.poli(el(x + 3, y + 1, 4, 6)), SAPATO[:2] * 3, 4, 0)
        if q != 5: t.pintar(t.tubo([(x - 11, y - 15), (x + 9, y - 7)], [3, 2.4]), QUATI[:1] * 6, 3, 1)
    if q == 4: t.pintar(t.poli(P((226, 104), (262, 98), (258, 116), (234, 122))), [(120, 16, 30)] * 3 + [(190, 50, 60)] * 3, 6)
    # braços
    def braco(a, b2, c): t.pintar(t.tubo(P(a, b2, c), [13, 11, 10]), QUATI, 12); x, y = P(c)[0][:2]; t.pintar(t.poli(el(x, y, 12, 11)), QUATI[:1] + QUATI[:5], 8)
    if q == 4: braco((192, 150), (228, 146), (262, 150))
    elif q == 3: braco((192, 150), (214, 120), (196, 96))
    elif q == 5: braco((192, 152), (200, 186), (196, 216))
    else: braco((192, 152), (216, 176 + s * 6), (238, 158 + s * 10))
    return img(t)


# ---------------------------------------------------------------- cenário do esgoto (f0): 960 de largura, encaixa nele mesmo
def esgoto():
    r = np.random.default_rng(5); k = 3; w, h = 320, 200; yy, xx = np.mgrid[0:h, 0:w]
    P = np.array([[20, 22, 38], [30, 36, 54], [42, 52, 70], [56, 70, 86], [74, 92, 104]])
    lin = yy // 10; col = (xx + (lin % 2) * 10) // 20; tom = r.integers(1, 4, (40, 40))[lin % 40, col % 16 + 1]
    a = P[np.clip(tom - ((yy % 10 == 0) | ((xx + (lin % 2) * 10) % 20 == 0)) * 2 + ((yy % 10 == 1) & (r.random((h, w)) < .5)), 0, 4)].astype(float)
    a *= (1.05 - .5 * np.clip((40 - yy) / 40, 0, 1))[..., None]
    for cx in (80, 240):                                                # galerias escuras em arco
        for i, (R, c) in enumerate(((44, P[4]), (40, P[0]), (37, np.array([10, 10, 22])))):
            m = (np.hypot(xx - cx, np.minimum(0, yy - 92)) < R) & (yy < 158); a[m] = c
            if i == 0: a[m & (((np.arctan2(np.minimum(0, yy - 92), xx - cx) * 9).astype(int) % 2 == 0) & (yy < 92) | (yy >= 92) & (yy // 8 % 2 == 0))] = P[3]
        m = (abs(xx - cx) < 37) & (yy > 146) & (yy < 158); a[m] = np.where(((xx + yy * 3) % 13 < 5)[..., None], [70, 150, 60], [44, 104, 52])[m]
        for y in range(100, 146, 1):                                    # um fio de água verde caindo
            for d in range(-6, 6):
                    f = (.5, .8, 1.15, .9, 1.3, 1, .75, 1.2, .95, 1.1, .8, .5)[d + 6] * (1.12 if (y + d * 11) % 23 < 9 else .92); a[y, cx + d] = np.array([64, 150, 128]) * f
    for x in range(0, w):                                               # canos
        for y0, c in ((22, (128, 74, 48)), (34, (74, 104, 96))):
            for d in range(8): a[y0 + d, x] = np.array(c) * (.55, .9, 1.3, 1.15, 1, .85, .7, .45)[d]
            if x % 80 in range(0, 7): a[y0 - 1:y0 + 9, x] = np.array(c) * (1.2 if x % 80 < 3 else .7)
    for x, y in ((160, 60), (0, 60)):                                   # lâmpadas de emergência
        g = np.exp(-(np.hypot((xx - x + 160) % 320 - 160, yy - y - 6) / 44) ** 2)[..., None]; a = a + g * np.array([120, 88, 30]); m = (abs((xx - x + 160) % 320 - 160) < 5) & (abs(yy - y) < 4); a[m] = [255, 226, 130]
    for x in range(w):                                                  # limo escorrendo
        g = int(5 + 5 * math.sin(x / 320 * 2 * math.pi * 7) + (x * 37 % 11)); a[158 - g // 3:158, x] = [58, 112, 52]
    lin = (yy - 158) // 7; q = np.clip(r.integers(1, 4, (12, 40))[np.clip(lin, 0, 11), ((xx + (lin % 2) * 16) // 32) % 10] - (((yy - 158) % 7 == 0) | ((xx + (lin % 2) * 16) % 32 == 0)) * 2, 0, 4)
    chao = np.array([[34, 34, 50], [62, 64, 84], [84, 88, 108], [106, 112, 130], [138, 144, 160]])[q].astype(float); chao[yy == 158] = [168, 176, 188]; chao[yy > 181] *= .62
    a[158:] = chao[158:]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((960, 600), Image.NEAREST); im.save(os.path.join(SAIDA, "fundos", "f0_0.jpg"), quality=88, subsampling=0)


# ---------------------------------------------------------------- mapa da viagem
def mapa():
    from desenhar_cenarios import ruido
    W, H, k = 480, 270, 3; r = np.random.default_rng(12); yy, xx = np.mgrid[0:H, 0:W]; n = ruido(H, W, 1.6, 26, r) * 26 + ruido(H, W, 1.6, 6, r) * 7
    costa = np.interp(np.arange(W), [0, 150, 205, 260, 300, 350, 400, 440, 479], [262, 250, 214, 196, 176, 160, 150, 120, 96])     # a praia desce para o sudoeste
    terra = yy < costa[None, :] + (n - 16) * .9; import scipy.ndimage as nd
    fora = nd.distance_transform_edt(~terra); dentro = nd.distance_transform_edt(terra)
    a = np.zeros((H, W, 3)); a[:] = [30, 104, 178]; a[fora < 26] = [44, 132, 200]; a[fora < 12] = [78, 172, 220]; a[(fora < 4)] = [190, 232, 240]
    onda = ((xx + (yy // 7) * 23) % 46 < 9) & (yy % 7 == 0) & (fora > 9); a[onda] = [96, 178, 228]
    v = np.digitize(ruido(H, W, 1.2, 9, r), [.35, .5, .66]); a[terra] = np.array([[74, 150, 60], [92, 172, 66], [112, 190, 74], [136, 206, 86]])[v][terra]; a[terra & (dentro < 5)] = [244, 222, 158]; a[terra & (dentro < 1.5)] = [255, 242, 204]
    arg = xx < 58 + (n - 16) * .8; a[terra & arg & (dentro >= 5)] = a[terra & arg & (dentro >= 5)] * [1.35, 1.02, .9]                 # Argentina
    rio = abs(xx - (62 + (n - 16) * .8)) < 2.6; a[rio & terra] = [70, 160, 224]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    def arvore(x, y, pin=False):
        if pin: d.rectangle((x, y - 6, x + 1, y), fill=(98, 58, 34)); [d.line((x - g, y - 6 - i, x + 1 + g, y - 6 - i), fill=c) for i, g, c in ((0, 5, (22, 84, 48)), (1, 4, (30, 104, 56)), (3, 3, (30, 104, 56)), (4, 2, (48, 130, 66)))]
        else: d.ellipse((x - 5, y - 9, x + 5, y), fill=(26, 88, 44)); d.ellipse((x - 4, y - 9, x + 3, y - 2), fill=(46, 126, 52)); d.ellipse((x - 3, y - 8, x, y - 5), fill=(92, 172, 70))
    def morro(x, y, w, h, c=(120, 92, 74)):
        for i in range(h): g = int(w * (i / h) ** .8); d.line((x - g, y - h + i, x + g, y - h + i), fill=tuple(int(q * .72) for q in c)); d.line((x - g, y - h + i, x - g // 5, y - h + i), fill=c); d.line((x - g, y - h + i, x - g + g // 3, y - h + i), fill=tuple(min(255, int(q * 1.3)) for q in c))
    ok = lambda x, y: terra[min(H - 1, y), min(W - 1, x)] and dentro[min(H - 1, y), min(W - 1, x)] > 9 and all(math.hypot(x - p, y - q) > 17 for p, q in PONTOS) and not any(abs(y - q) < 8 and p - 4 < x < p + 4 for p, q in PONTOS)
    pontos = sorted([(int(r.integers(8, W - 8)), int(r.integers(14, H - 6))) for _ in range(330)], key=lambda p: p[1])
    for x, y in ((372, 40), (396, 52), (300, 34), (326, 44), (214, 52), (120, 40), (28, 96), (24, 160)): morro(x, y, 22, 26)
    for x, y in pontos:
        if ok(x, y) and min(math.hypot(x - (p + (u - p) * f), y - (q + (w2 - q) * f)) for (p, q), (u, w2) in zip(PONTOS, PONTOS[1:]) for f in (0, .25, .5, .75, 1)) > 13: arvore(x, y, 74 < x < 200)
    # marcos de cada lugar
    def casa(x, y, w, h, c): d.rectangle((x, y - h, x + w, y), fill=c, outline=(40, 30, 50)); [d.point((x + i, y - h + j), fill=(255, 236, 150)) for i in range(2, w - 1, 3) for j in range(3, h - 1, 4)]
    for x, h, c in ((222, 22, (150, 160, 190)), (230, 32, (120, 132, 170)), (240, 26, (176, 184, 206)), (249, 18, (140, 148, 180))): casa(x + 8, 112, 8, h, c)
    x, y = PONTOS[1]                                                     # Arcos da Lapa
    d.rectangle((x - 16, y - 24, x + 16, y - 10), fill=(250, 246, 236), outline=(40, 30, 50)); [d.pieslice((x - 14 + i * 7, y - 20, x - 9 + i * 7, y - 6), 180, 360, fill=(70, 60, 90)) for i in range(4)]
    x, y = PONTOS[2]; d.ellipse((x - 17, y - 25, x + 17, y - 9), fill=(236, 238, 246), outline=(40, 30, 50)); d.ellipse((x - 11, y - 21, x + 11, y - 13), fill=(60, 160, 60))   # estádio
    x, y = PONTOS[3]; morro(x + 21, y + 7, 9, 26, (150, 112, 98)); morro(x + 34, y + 8, 9, 13, (92, 130, 84)); d.line((x + 21, y - 19, x + 34, y - 5), fill=(40, 30, 50)); d.rectangle((x + 26, y - 14, x + 30, y - 11), fill=(224, 56, 52))
    x, y = PONTOS[7]; d.rectangle((x - 14, y - 26, x + 14, y - 10), fill=(110, 80, 60)); [d.rectangle((x - 13 + i * 7, y - 26, x - 9 + i * 7, y - 9), fill=(214, 240, 252)) for i in range(4)]; d.rectangle((x - 16, y - 28, x + 16, y - 26), fill=(46, 126, 52)); d.ellipse((x - 17, y - 13, x + 17, y - 6), fill=(236, 248, 255))
    x, y = PONTOS[8]; d.rectangle((x - 9, y - 26, x - 7, y - 8), fill=(230, 230, 240)); d.rectangle((x - 7, y - 26, x + 7, y - 17), fill=(120, 190, 240)); d.rectangle((x - 7, y - 23, x + 7, y - 20), fill=(255, 255, 255)); d.point((x, y - 22), fill=(240, 180, 40))
    # estrada
    pts = [(x, y) for x, y in PONTOS]
    for larg, c in ((7, (70, 50, 46)), (5, (232, 206, 150))): d.line(pts, fill=c, width=larg, joint="curve")
    im.resize((W * k, H * k), Image.NEAREST).save(os.path.join(SAIDA, "mapa.png"), optimize=True)


# os mesmos pontos ficam em MAPA, no src/config.js (em porcentagem)
PONTOS = [(432, 100), (400, 82), (352, 84), (376, 128), (262, 124), (214, 150), (150, 166), (92, 150), (40, 194)]


def principal():
    for n in range(6): salvar(mao(n), f"objetos/mao{n}.png")
    for q in range(6): salvar(cachorro(q), "objetos", f"caramelo{q}.png")
    salvar(cachorro(), "objetos", "caramelo.png"); salvar(osso(), "objetos", "osso.png")
    for q in (0, 1): salvar(cachorro(cava=q), "objetos", f"caramelo_cava{q}.png"); salvar(toca(q), "objetos", f"toca{q}.png")
    salvar(bueiro(), "objetos", "bueiro.png"); salvar(barco(VERM), "objetos", "barco.png"); salvar(barco(AZUL), "objetos", "barco_b.png")
    for n in ("tronco_rio", "pedra_rio", "rampa", "cais", "bonde", "bola", "bondinho", "escada", "chinelo", "brigadeiro", "sombrinha", "pista"): salvar(globals()[n](), "objetos", n + ".png")
    salvar(bondinho(True), "objetos", "bondinho_g.png")
    for n, f, m in (("rato", rato, 4), ("barata", barata, 4), ("jacare", jacare, 3)):
        for q in range(m): salvar(f(q), "gente", f"{n}{q}.png")
    folha = Image.new("RGBA", (330 * 6, 278)); [folha.paste(quati(q), (330 * q, 0)) for q in range(6)]; salvar(folha, "gente", "quati.png")
    esgoto(); mapa()


if __name__ == "__main__":
    principal()
