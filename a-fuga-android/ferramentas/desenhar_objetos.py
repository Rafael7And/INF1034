"""Desenha em pixel art os objetos novos: moeda, ovo, língua, van, Cristo, coco, vaso, pinha, plataformas...
Rode com:  python ferramentas/desenhar_objetos.py"""
import math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from desenhar_caju import (Tela, salvar, CONTORNO, CRISTA, OSSO, OURO, SELA, BOCA, CORPO, SAPATO)

LINGUA = [(120, 14, 52), (164, 26, 72), (206, 46, 92), (238, 78, 116), (255, 128, 152), (255, 196, 206)]
VERDE = [(18, 58, 20), (32, 86, 26), (56, 122, 34), (92, 160, 44), (140, 198, 64), (204, 236, 120)]
BARRO = [(90, 30, 18), (130, 48, 28), (170, 72, 40), (204, 102, 58), (232, 142, 90), (252, 190, 140)]
PEDRA = [(48, 48, 62), (72, 74, 92), (100, 104, 124), (134, 140, 160), (172, 178, 196), (216, 222, 234)]
METAL = [(34, 40, 56), (56, 66, 88), (90, 104, 130), (134, 150, 176), (184, 198, 216), (236, 242, 250)]
VERM = [(92, 10, 20), (136, 18, 28), (184, 32, 38), (224, 56, 52), (248, 104, 88), (255, 176, 156)]
ROSA = [(104, 8, 74), (154, 16, 104), (208, 30, 136), (244, 62, 164), (255, 122, 198), (255, 194, 230)]
AZUL = [(14, 34, 92), (22, 58, 138), (34, 92, 186), (58, 136, 224), (110, 186, 248), (190, 232, 255)]
FOGO = [(178, 34, 12), (222, 70, 16), (246, 118, 26), (255, 172, 44), (255, 220, 96), (255, 250, 210)]
MADEIRA = [(62, 32, 16), (92, 50, 24), (126, 74, 36), (160, 102, 54), (194, 136, 80), (226, 176, 118)]


def el(cx, cy, rx, ry, n=14):
    return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]


def img(t):
    return Image.fromarray(t.img)


def moeda(l):
    t = Tela(38, 38)
    t.pintar(t.poli(el(19, 19, l, 15)), OURO, 5)
    if l > 6:
        m = t.poli(el(19, 19, l - 4.5, 10.5))
        t.pintar(m, OURO[1:2] + OURO[2:5] + OURO[3:5], 7, 0, luz=(0.4, 0.8, 0.6))
        k = l / 14
        for x, y, w, h in ((-1, -7, 3, 15), (-4, -5, 8, 2), (-4, -1, 8, 2), (-4, 3, 8, 2), (-5, -4, 2, 3), (3, 1, 2, 3)):
            t.ponto(19 + x * k, 19 + y, OURO[1], max(1, round(w * k)), h)
        t.ponto(19 - l * 0.6, 10, (255, 255, 240), 2, 3)
    return img(t)


def ovo(racha=False):
    t = Tela(70, 84)
    m = t.poli([(35, 5), (52, 18), (62, 42), (58, 66), (35, 78), (12, 66), (8, 42), (18, 18)])
    t.pintar(m, OSSO, 24)
    for x, y, r in ((24, 28, 7), (47, 22, 5), (42, 48, 9), (17, 54, 6), (56, 60, 5), (30, 69, 5)):
        t.pintar(t.poli(el(x, y, r, r * 1.1)), CRISTA, 9, 0, dentro=m)
    if racha:
        for a, b in (((12, 40), (22, 46)), ((22, 46), (30, 38)), ((30, 38), (40, 46)), ((40, 46), (50, 37)), ((50, 37), (60, 43))):
            for i in range(12):
                t.ponto(a[0] + (b[0] - a[0]) * i / 12, a[1] + (b[1] - a[1]) * i / 12, CONTORNO, 2, 2)
    return img(t)


def lingua_ponta():
    t = Tela(40, 34)
    t.pintar(t.poli([(2, 9), (16, 5), (30, 8), (37, 17), (30, 27), (16, 29), (2, 25)]), LINGUA, 10)
    t.img[11:23, 0:4] = t.img[11:23, 4:5]
    return img(t)


def lingua_meio():
    a = np.zeros((18, 8, 4), np.uint8)
    for y, c in enumerate([CONTORNO] * 2 + [LINGUA[5]] * 2 + [LINGUA[4]] * 3 + [LINGUA[3]] * 4 + [LINGUA[2]] * 3 + [LINGUA[1]] * 2 + [CONTORNO] * 2):
        a[y] = c + (255,)
    return Image.fromarray(a)


def redondo(tipo):
    t = Tela(44, 48)
    if tipo == "coco":
        t.pintar(t.poli(el(22, 26, 17, 17)), VERDE, 15)
        t.pintar(t.poli([(17, 5), (22, 9), (28, 4), (26, 13), (17, 13)]), MADEIRA, 4)
    elif tipo == "vaso":
        for x, y in ((12, 12), (31, 12), (22, 8)):
            t.pintar(t.poli(el(x, y, 9, 8)), VERDE, 7)
        t.ponto(12, 8, (255, 96, 140), 4, 4); t.ponto(30, 6, (255, 208, 72), 4, 4); t.ponto(21, 11, (255, 96, 140), 4, 4)
        t.pintar(t.poli([(8, 24, 1), (36, 24, 1), (31, 44, 1), (13, 44, 1)], False), BARRO, 12)
        t.pintar(t.poli([(5, 18), (39, 18), (39, 26), (5, 26)], False), BARRO, 5)
    elif tipo == "pinha":
        m = t.pintar(t.poli([(22, 5), (34, 14), (38, 28), (30, 42), (14, 42), (6, 28), (10, 14)]), MADEIRA, 14)
        for j in range(6):
            for i in range(5):
                x, y = 7 + i * 7 + (j % 2) * 3, 10 + j * 6
                if m[min(47, y + 3), min(43, x)] and m[y, min(43, x + 3)]:
                    t.ponto(x, y, MADEIRA[0], 5, 1); t.ponto(x + 1, y + 1, MADEIRA[5], 3, 1); t.ponto(x + 4, y + 1, MADEIRA[0], 1, 3)
    elif tipo == "pedra":
        t.pintar(t.poli([(8, 18), (18, 8), (34, 10), (40, 26), (32, 42), (14, 43), (4, 32)]), PEDRA, 13)
    return img(t)


def pastel():
    """pastel de feira: massa dourada, borda apertada com garfo e bolhas da fritura"""
    MASSA = [(122, 62, 16), (168, 94, 26), (212, 136, 42), (240, 178, 72), (255, 212, 116), (255, 240, 184)]
    t = Tela(64, 46)
    borda = [(5, 9), (18, 5, 1), (46, 4, 1), (59, 8), (60, 24), (59, 38), (46, 42, 1), (18, 42, 1), (5, 39), (4, 24)]
    t.pintar(t.poli(borda), MASSA, 5)
    for i in range(9):                                   # risquinhos do garfo na borda
        x = 9 + i * 5.6
        t.ponto(x, 6, MASSA[1], 1, 4); t.ponto(x + 1, 6, MASSA[5], 1, 3); t.ponto(x, 37, MASSA[0], 1, 4)
    for i in range(5):
        y = 11 + i * 5.5
        t.ponto(5, y, MASSA[1], 4, 1); t.ponto(55, y, MASSA[0], 4, 1)
    t.pintar(t.poli([(13, 14), (24, 11), (42, 11), (52, 15), (53, 25), (50, 33), (38, 36), (22, 36), (12, 32), (11, 23)]), MASSA, 13, 0, claro=0.06)
    for x, y, r in ((20, 19, 3), (32, 15, 2), (43, 20, 3.4), (29, 27, 3), (41, 30, 2), (18, 29, 2)):
        t.pintar(t.poli(el(x, y, r, r * 0.8)), MASSA[1:] + MASSA[5:], 3, 0, claro=0.2); t.ponto(x - 1, y + r, MASSA[1], 3, 1)
    return img(t)


def caldo():
    """copo de caldo de cana com canudo, gelo e um pedaço de cana"""
    SUCO = [(88, 104, 18), (124, 142, 28), (164, 182, 44), (198, 212, 72), (224, 234, 118), (246, 250, 190)]
    CANA = [(60, 70, 24), (92, 112, 34), (132, 156, 50), (172, 192, 78), (208, 220, 120), (240, 244, 184)]
    t = Tela(56, 66)
    t.pintar(t.tubo([(42, 24), (50, 6)], [4, 4]), CANA, 5)    # a cana espetada no copo
    t.ponto(43, 13, CANA[0], 7, 1); t.ponto(44, 12, CANA[5], 5, 1)
    t.pintar(t.tubo([(24, 22), (18, 5), (9, 4)], [2.4, 2.4, 2.4]), VERM, 3)
    for x, y in ((22, 18), (20, 12), (17, 6)):
        t.ponto(x - 1, y, (255, 244, 236), 4, 2)
    copo = t.poli([(9, 18, 1), (47, 18, 1), (41, 61, 1), (15, 61, 1)], False)
    t.pintar(copo, [(96, 124, 140), (134, 164, 176), (172, 200, 208), (204, 226, 230), (228, 242, 244), (250, 255, 255)], 6)
    t.pintar(t.poli([(12, 24, 1), (44, 24, 1), (39, 58, 1), (17, 58, 1)], False), SUCO, 14, 0, claro=0.05)
    t.ponto(12, 23, SUCO[5], 32, 2); t.ponto(14, 25, SUCO[4], 28, 1)      # espuma
    for x, y in ((18, 27), (30, 29), (24, 36)):               # gelo
        t.ponto(x, y, SUCO[4], 8, 7); t.ponto(x, y, (255, 255, 240), 8, 1); t.ponto(x, y, (255, 255, 240), 1, 7); t.ponto(x + 7, y + 1, SUCO[2], 1, 6)
    for x, y in ((21, 49), (33, 45), (30, 53), (36, 39)):
        t.ponto(x, y, SUCO[5], 2, 2)
    t.ponto(14, 22, (255, 255, 255), 2, 30)                   # brilho do copo
    return img(t)


def cristo():
    """Cristo Redentor visto de longe, no tamanho exato em que aparece no alto do morro"""
    im = Image.new("RGBA", (47, 54)); d = ImageDraw.Draw(im); m = 23
    CL, ME, SO, ES = (246, 243, 230, 255), (212, 214, 212, 255), (164, 174, 188, 255), (112, 126, 150, 255)
    d.rectangle((m - 6, 44, m + 6, 53), fill=ME); d.rectangle((m + 2, 44, m + 6, 53), fill=SO); d.line((m - 6, 44, m + 6, 44), fill=CL)   # pedestal
    d.polygon([(m - 4, 14), (m + 4, 14), (m + 5, 43), (m - 5, 43)], fill=ME)                                                             # manto
    d.polygon([(m + 1, 18), (m + 4, 14), (m + 5, 43), (m + 2, 43)], fill=SO); d.line((m - 3, 18, m - 4, 42), fill=CL); d.line((m, 24, m, 42), fill=SO)
    d.polygon([(2, 11), (m, 10), (m, 19), (m - 8, 17), (6, 14), (2, 13)], fill=ME); d.polygon([(44, 11), (m, 10), (m, 19), (m + 8, 17), (40, 14), (44, 13)], fill=ME)  # braços
    d.line((2, 11, 44, 11), fill=CL); d.line((7, 14, m - 8, 17), fill=SO); d.line((39, 14, m + 8, 17), fill=SO); d.line((m - 4, 19, m + 4, 19), fill=SO)
    d.rectangle((m - 2, 3, m + 2, 9), fill=ME); d.line((m - 1, 2, m + 1, 2), fill=ME); d.line((m - 2, 3, m - 2, 8), fill=CL); d.line((m + 2, 4, m + 2, 9), fill=SO)      # cabeça
    a = np.array(im); cheio = a[..., 3] > 0
    v = np.pad(cheio, 1); perto = v[:-2, 1:-1] | v[2:, 1:-1] | v[1:-1, :-2] | v[1:-1, 2:]
    a[perto & ~cheio] = ES
    return Image.fromarray(a)


def van():
    L, A = 330, 168
    t = Tela(L, A)
    B = [(120, 124, 146), (160, 166, 186), (198, 204, 218), (228, 232, 240), (246, 248, 252), (255, 255, 255)]
    m = t.pintar(t.poli([(14, 40, 1), (22, 16), (44, 8), (196, 8), (216, 18), (254, 62), (300, 74), (316, 92), (316, 136, 1), (12, 136, 1)]), B, 30, 3)
    escuro = m.copy(); escuro[:112] = False
    t.img[escuro] = B[1] + (255,)
    faixa = m.copy(); faixa[:92] = False; faixa[97:] = False
    t.img[faixa] = (214, 60, 48, 255)
    for pts in ([(24, 26), (70, 26), (70, 62), (22, 62)], [(78, 26), (126, 26), (126, 62), (78, 62)], [(134, 26), (182, 26), (182, 62), (134, 62)],
                [(192, 26), (208, 26), (238, 62), (192, 62)]):
        v = t.pintar(t.poli(pts, False), AZUL[:4] + AZUL[2:4], 14, 2)
        x0 = min(q[0] for q in pts)
        for i in range(0, 34):                           # reflexo no vidro
            for w in (0, 1, 2, 3, 4, 9, 10):
                x, y = int(x0 + 30 - i * 0.7 + w), int(27 + i)
                if x < L and v[y, x]:
                    t.img[y, x] = AZUL[5 if w < 5 else 4] + (255,)
    d = ImageDraw.Draw(im := img(t))
    for x in (130, 187):
        d.line([(x, 14), (x, 132)], fill=B[0], width=2)
    d.line([(244, 66), (248, 132)], fill=B[0], width=2)
    d.rectangle([194, 78, 208, 82], fill=(40, 42, 54)); d.rectangle([138, 78, 152, 82], fill=(40, 42, 54))
    d.rectangle([10, 128, 318, 140], fill=(54, 58, 74), outline=CONTORNO)
    t.img = np.array(im)
    t.pintar(t.poli([(296, 82), (312, 88), (315, 104), (298, 102)]), OURO, 6)
    t.pintar(t.poli([(12, 74), (20, 74), (20, 102), (12, 102)], False), VERM, 4)
    for x in (72, 262):
        arco = t.poli(el(x, 134, 34, 34)); arco[134:] = False
        t.img[arco] = CONTORNO + (255,)
        t.pintar(t.poli(el(x, 137, 27, 27, 24)), SAPATO[:5] + SAPATO[4:5], 10)
        t.pintar(t.poli(el(x, 137, 15, 15, 24)), METAL, 8, 1)
        for i in range(5):
            t.ponto(x + 8 * math.cos(i * 1.257) - 1, 137 + 8 * math.sin(i * 1.257) - 1, METAL[0], 3, 3)
    return img(t)


def fogo(q):
    t = Tela(60, 36)
    o = 2 * math.sin(q * 2.1)
    t.pintar(t.poli([(56, 18), (46, 6), (30, 4 + o), (4, 9 - o, 1), (16, 16), (2, 24 + o, 1), (24, 32), (46, 31)]), FOGO, 13, 2, luz=(0.5, -0.1, 0.8))
    return img(t)


def papel(k):
    t = Tela(36, 32)
    t.pintar(t.poli([(4, 8 + k), (30, 3), (33, 23 - k), (7, 28)], False), [(170, 160, 150), (206, 198, 188), (232, 226, 216), (246, 242, 234), (252, 250, 246), (255, 255, 255)], 9)
    for i in range(3):
        for x in range(10, 27):
            t.ponto(x, 11 + i * 5 - x * 0.1, VERM[2] if i == 0 else (120, 120, 136))
    return img(t)


def bandeira(ok, q=0):
    t = Tela(96, 170)
    t.pintar(t.poli([(8, 4), (14, 4), (14, 168), (8, 168)], False), METAL, 4)
    t.pintar(t.poli(el(11, 6, 6, 6)), OURO, 6)
    w = lambda x: 4 * math.sin(x / 13 + q * 1.57)
    p = [(16 + i * 7, 16 + w(i * 7)) for i in range(10)] + [(16 + i * 7, 62 + w(i * 7)) for i in range(9, -1, -1)]
    t.pintar(t.poli(p, False), VERDE if ok else PEDRA, 12)
    if ok:
        t.pintar(t.poli([(28, 39 + w(12)), (48, 23 + w(32)), (69, 39 + w(53)), (48, 55 + w(32))], False), OURO, 9, 0)
        t.pintar(t.poli(el(48, 39 + w(32), 8, 8)), AZUL, 8, 0)
    return img(t)


def guarda_sol(baixo=False):
    """trampolim da fase 1: guarda-sol rosa e amarelo com mola no pé (os da paisagem têm outras cores)"""
    t = Tela(150, 104)
    y = 14 if baixo else 0
    t.pintar(t.poli([(72, 40), (78, 40), (78, 103), (72, 103)], False), METAL, 4)
    passo = 6 if baixo else 9
    for k in range(4):                                       # a mola
        q = 99 - k * passo; t.pintar(t.tubo([(60, q), (90, q - passo * .6)], [3.2, 3.2]), OURO, 4)
    m = t.poli([(4, 50 + y, 1), (20, 26 + y), (48, 9 + y), (75, 4 + y), (102, 9 + y), (130, 26 + y), (146, 50 + y, 1), (128, 45 + y), (111, 52 + y), (93, 45 + y), (75, 52 + y), (57, 45 + y), (39, 52 + y), (22, 45 + y)])
    t.pintar(m, ROSA, 26)
    for a, b, c in ((22, 57, 0), (93, 128, 0)):
        t.pintar(t.poli([(75, 2 + y), ((75 + a) / 2 + (-9 if a < 75 else -1), 15 + y), (a, 54 + y), (b, 54 + y), ((75 + b) / 2 + (-4 if a < 75 else 4), 15 + y)], False), OURO[1:] + OURO[5:], 14, 0, dentro=m)
    t.pintar(t.poli(el(75, 4 + y, 4, 4)), OURO, 4)
    return img(t)


def cone():
    t = Tela(56, 66)
    t.pintar(t.poli([(5, 54), (51, 54), (53, 62), (3, 62)], False), FOGO[:5] + FOGO[3:4], 7)
    m = t.pintar(t.poli([(24, 5), (32, 5), (45, 55), (11, 55)], False), FOGO[:5] + FOGO[4:5], 14)
    for y in (18, 36):
        t.pintar(t.poli([(0, y), (56, y), (56, y + 9), (0, y + 9)], False), OSSO[1:] + OSSO[5:], 12, 0, dentro=m)
    return img(t)


def placa():
    """placa de obra; o jogo escreve o texto por cima"""
    t = Tela(180, 124)
    for x in (30, 144):
        t.pintar(t.poli([(x, 60), (x + 7, 60), (x + 7, 120), (x, 120)], False), METAL, 5)
        t.pintar(t.poli([(x - 9, 115), (x + 16, 115), (x + 16, 121), (x - 9, 121)], False), METAL, 4)
    m = t.pintar(t.poli([(6, 22), (174, 22), (174, 86), (6, 86)], False), OURO[1:] + OURO[4:5], 7)
    for y0, y1 in ((22, 32), (76, 86)):                      # faixas pretas e amarelas
        for x in range(-6, 180, 20):
            t.pintar(t.poli([(x + 8, y0), (x + 18, y0), (x + 10, y1), (x, y1)], False), SAPATO[1:5] + SAPATO[3:5], 9, 0, dentro=m)
    for x in (24, 156):                                      # lâmpadas
        t.pintar(t.poli([(x - 7, 17), (x + 7, 17), (x + 7, 22), (x - 7, 22)], False), METAL, 4)
        t.pintar(t.poli(el(x, 11, 7, 7)), FOGO, 7)
    return img(t)


def pa():
    t = Tela(34, 96)
    t.pintar(t.tubo([(17, 34), (17, 92)], [2.6, 2.6]), MADEIRA, 4)
    t.pintar(t.poli([(7, 12, 1), (17, 4), (27, 12, 1), (27, 30), (21, 38), (13, 38), (7, 30)]), METAL, 9)
    return img(t)


def barra(largura, tipo):
    """plataforma: madeira, concreto, tronco ou pedra"""
    t = Tela(largura, 34)
    if tipo == "madeira":
        for x in range(0, largura - 8, 42):
            t.pintar(t.poli([(x + 3, 4), (x + 41, 4), (x + 41, 26), (x + 3, 26)], False), MADEIRA, 8)
            for k in (10, 18):
                for i in range(x + 8, x + 36):
                    t.ponto(i, k + (i // 9) % 2, MADEIRA[1])
            t.ponto(x + 7, 7, CONTORNO, 2, 2); t.ponto(x + 36, 7, CONTORNO, 2, 2)
    elif tipo == "concreto":
        t.pintar(t.poli([(3, 3), (largura - 4, 3), (largura - 4, 28), (3, 28)], False), PEDRA, 8)
        for x in range(6, largura - 16, 24):
            t.pintar(t.poli([(x, 18), (x + 12, 18), (x + 20, 28), (x + 8, 28)], False), OURO, 9, 0)
    elif tipo == "tronco":
        t.pintar(t.poli([(5, 6), (largura - 8, 6), (largura - 8, 28), (5, 28)], False), MADEIRA, 13)
        for i in range(14, largura - 22, 5):
            t.ponto(i, 12 + (i * 7) % 11, MADEIRA[0], 4, 1)
        t.pintar(t.poli(el(largura - 10, 17, 7, 11)), OSSO[1:] + OSSO[4:5], 8)
        t.pintar(t.poli(el(largura - 10, 17, 3, 5)), MADEIRA[2:] + MADEIRA[4:6], 5, 1)
    else:
        t.pintar(t.poli([(6, 6), (largura * .5, 4), (largura - 7, 6), (largura - 4, 17), (largura * .75, 30), (largura * .3, 31), (4, 18)]), PEDRA, 14)
        for i in range(8, largura - 8, 3):
            t.ponto(i, 4 + (i * 5) % 4, VERDE[3 + (i % 2)], 3, 3 + (i * 7) % 5)
    return img(t)


def moto():
    t = Tela(210, 176)
    for x in (44, 164):
        t.pintar(t.poli(el(x, 146, 27, 27, 24)), SAPATO[:5] + SAPATO[4:5], 9)
        t.pintar(t.poli(el(x, 146, 14, 14, 20)), METAL, 9, 1)
    t.pintar(t.tubo([(164, 142), (146, 88)], [5, 5]), METAL, 5)
    t.pintar(t.poli([(34, 122), (62, 108), (92, 112), (120, 98), (150, 90), (156, 104), (134, 138), (76, 146)]), VERM, 18)
    t.pintar(t.poli([(48, 108), (84, 100), (112, 106), (98, 116), (54, 118)]), SAPATO, 8)
    t.pintar(t.poli([(146, 78), (160, 80), (166, 96), (152, 98)]), OURO, 7)
    t.pintar(t.tubo([(92, 100), (116, 112), (106, 136)], [11, 9, 7]), AZUL[:4] + AZUL[2:4], 9)
    t.pintar(t.poli([(98, 134), (118, 134), (122, 144), (98, 144)]), SAPATO, 5)
    t.pintar(t.poli([(76, 58), (100, 54), (112, 72), (104, 104), (78, 104)]), SAPATO, 15)
    t.pintar(t.tubo([(102, 66), (124, 84), (146, 80)], [8, 7, 5]), SAPATO, 8)
    t.pintar(t.poli(el(104, 34, 22, 23)), VERM, 18)
    t.pintar(t.poli([(108, 26), (128, 30), (126, 44), (108, 44)]), AZUL, 9)
    t.pintar(t.poli([(8, 38), (70, 38), (70, 102), (8, 102)], False), OURO, 26)
    t.pintar(t.poli([(8, 38), (70, 38), (70, 48), (8, 48)], False), OURO[1:] + OURO[4:5], 8)
    for x in range(24, 54):
        t.ponto(x, 70, VERM[2], 1, 6)
    return img(t)


def drone(q):
    t = Tela(130, 80)
    w = (30, 12)[q]
    for x in (24, 106):
        t.pintar(t.tubo([(x, 24), (65 + (x - 65) * .45, 42)], [4, 5]), METAL, 5)
        t.pintar(t.poli(el(x, 18, w, 4)), METAL[3:] + METAL[3:], 4, 1)
        t.pintar(t.poli(el(x, 21, 5, 5)), SAPATO, 4)
    t.pintar(t.poli([(34, 42), (46, 30), (84, 30), (98, 44), (88, 62), (44, 62)]), PEDRA[:5] + PEDRA[4:5], 16)
    t.pintar(t.poli(el(76, 48, 11, 11)), VERM, 9)
    t.ponto(71, 42, (255, 240, 236), 4, 4)
    t.pintar(t.poli([(56, 20), (70, 20), (72, 30), (54, 30)], False), (VERM, AZUL)[q], 5)
    return img(t)


def buraco(casas, tipo, noite):
    """buraco no chão; casas = largura em quadrados do mapa (cada um tem 48 unidades = 67 pixels)"""
    L, A = casas * 67 + 40, 150
    t = Tela(L, A)
    r = np.random.default_rng(casas * 7 + len(tipo))
    esq = [(8 + r.integers(-4, 7), y) for y in range(14, A + 20, 15)]
    dire = [(L - 9 - r.integers(-4, 7), y) for y in range(14, A + 20, 15)]
    topo = [(x, 11 + r.integers(-3, 4)) for x in range(16, L - 12, 14)]
    m = t.poli(topo + dire + esq[::-1], False)
    beira = PEDRA if tipo == "rua" else MADEIRA
    t.pintar(m, beira, 9, 3)
    d = nd.distance_transform_edt(np.pad(m, ((0, 40), (0, 0)), mode="edge"))[:A]
    fundo = (d > 12) & (np.arange(A)[:, None] > 24 + (r.integers(-2, 3, L // 9 + 1).repeat(9)[:L]))
    y = np.arange(A)[:, None]
    camadas = [(38, 32, 52), (28, 24, 42), (20, 17, 32), (13, 11, 22), (8, 7, 14)]
    for i, c in enumerate(camadas):
        t.img[fundo & (y + (np.arange(L)[None] // 7 % 3) * 2 > 24 + i * 20)] = c + (255,)
    for _ in range(casas * 16):                              # pedrinhas na parede do buraco
        x, yy = r.integers(14, L - 14), r.integers(30, A - 12)
        if fundo[yy, x]:
            t.ponto(x, yy, camadas[max(0, min(3, (yy - 24) // 20 - 1))], 4, 2)
    if tipo == "rua":                                       # faixa de obra nas pontas
        for x in (2, L - 28):
            t.pintar(t.poli([(x + 3, 2), (x + 23, 2), (x + 23, 12), (x + 3, 12)], False), OURO, 5)
            for k in (0, 8, 16):
                t.pintar(t.poli([(x + 4 + k, 12), (x + 9 + k, 2), (x + 13 + k, 2), (x + 8 + k, 12)], False), SAPATO, 6, 0, dentro=t.poli([(x + 4, 3), (x + 22, 3), (x + 22, 11), (x + 4, 11)], False))
    else:
        for x in range(4, L - 6, 5):
            h = 3 + (x * 7) % 6
            t.ponto(x, 11 - h // 2, VERDE[2 + (x // 5) % 3], 4, h)
    if noite:
        a = t.img.astype(float); a[..., :3] = a[..., :3] * [.42, .46, .8]; t.img = a.astype(np.uint8)
    return img(t)


def principal():
    for tipo, noites in (("rua", (0, 1)), ("terra", (0, 1))):
        for n in noites:
            for c in (2, 3, 4):
                salvar(buraco(c, tipo, n), "objetos", f"buraco_{tipo}{'_n' if n else ''}{c}.png")
    for i, l in enumerate((15, 10, 3.5, 10)):
        salvar(moeda(l), "objetos", f"moeda{i}.png")
    salvar(ovo(), "objetos", "ovo.png"); salvar(ovo(True), "objetos", "ovo_racha.png")
    salvar(lingua_ponta(), "objetos", "lingua_ponta.png"); salvar(lingua_meio(), "objetos", "lingua_meio.png")
    for n in ("coco", "vaso", "pinha", "pedra"):
        salvar(redondo(n), "objetos", n + ".png")
    salvar(cristo(), "objetos", "cristo.png"); salvar(van(), "objetos", "van.png")
    for q in (0, 1):
        salvar(fogo(q), "objetos", f"fogo{q}.png"); salvar(papel(q * 4), "objetos", f"papel{q}.png"); salvar(drone(q), "objetos", f"drone{q}.png")
    salvar(bandeira(False), "objetos", "bandeira.png")
    for q in range(4):
        salvar(bandeira(True, q), "objetos", f"bandeira_ok{q}.png")
    salvar(guarda_sol(), "objetos", "trampolim.png"); salvar(guarda_sol(True), "objetos", "trampolim_baixo.png")
    for n in ("madeira", "concreto", "tronco", "pedra"):
        salvar(barra(258 if n == "madeira" else 252, n), "objetos", f"barra_{n}.png")
    salvar(pastel(), "objetos", "pastel.png"); salvar(caldo(), "objetos", "caldo.png")
    salvar(moto(), "objetos", "moto.png")
    salvar(cone(), "objetos", "cone.png"); salvar(placa(), "objetos", "placa.png"); salvar(pa(), "objetos", "pa.png")


if __name__ == "__main__":
    principal()
