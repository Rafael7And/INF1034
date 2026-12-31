"""Desenha o Caju (o dinossauro) em pixel art, no estilo dos personagens do jogo.
Cada parte é uma forma arredondada; o programa calcula luz e sombra em 6 tons e põe o contorno preto.
Para mudar o desenho, mexa nos pontos ou nas cores e rode:  python ferramentas/desenhar_caju.py"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

SAIDA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "arte")
Z = 6
LARG, ALT = 236, 190                 # tamanho do quadro
CX, PE = 100, 184                    # ponto do chão, embaixo do corpo
CONTORNO = (14, 12, 18)
# cores do Brasil, ideia do Rafael: corpo verde, barriga amarela, chifre e crista azuis

# rampas de cor: do mais escuro ao mais claro
CORPO = [(5, 58, 42), (7, 88, 58), (12, 124, 70), (20, 160, 78), (70, 196, 94), (164, 238, 140)]
FUNDO = [(3, 42, 32), (5, 64, 46), (8, 90, 56), (12, 116, 64), (20, 138, 72), (36, 156, 80)]
BARRIGA = [(160, 90, 8), (204, 130, 12), (240, 174, 20), (255, 208, 40), (255, 230, 92), (255, 246, 176)]
CRISTA = [(14, 31, 102), (22, 52, 146), (32, 80, 196), (52, 120, 236), (106, 168, 255), (188, 220, 255)]
SELA = [(48, 22, 14), (78, 38, 22), (112, 58, 32), (146, 82, 46), (180, 112, 66), (214, 154, 100)]
OSSO = [(120, 88, 64), (166, 132, 98), (206, 178, 140), (236, 216, 182), (250, 240, 216), (255, 252, 240)]
OURO = [(110, 58, 10), (160, 92, 14), (208, 136, 24), (244, 184, 44), (255, 218, 96), (255, 244, 176)]
BOCA = [(56, 8, 20), (80, 12, 28), (104, 18, 36), (128, 26, 46), (150, 36, 58), (170, 48, 70)]


def curva(pts, passos=10):
    """Liga os pontos com uma curva suave (Catmull-Rom fechada). Ponto com 3o valor = canto vivo."""
    n, s = len(pts), []
    for i in range(n):
        p0, p1, p2, p3 = (np.array(pts[(i + k) % n][:2], float) for k in (-1, 0, 1, 2))
        if len(pts[i]) > 2:
            p0 = p1
        if len(pts[(i + 1) % n]) > 2:
            p3 = p2
        for t in np.linspace(0, 1, passos, endpoint=False):
            s.append(tuple(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t**2 + (3 * p1 - p0 - 3 * p2 + p3) * t**3)))
    return s


class Tela:
    def __init__(self, larg=LARG, alt=ALT):
        self.larg, self.alt = larg, alt
        self.img = np.zeros((alt, larg, 4), np.uint8)

    def mascara(self, desenhar):
        m = Image.new("L", (self.larg * Z, self.alt * Z))
        desenhar(ImageDraw.Draw(m))
        return np.array(m.resize((self.larg, self.alt), Image.BOX)) > 127

    def poli(self, pts, suave=True):
        q = curva(pts) if suave else pts
        return self.mascara(lambda d: d.polygon([(x * Z, y * Z) for x, y, *_ in q], fill=255))

    def tubo(self, pts, r):
        def f(d):
            for i in range(len(pts) - 1):
                for t in np.linspace(0, 1, 30):
                    x, y = (pts[i][k] + (pts[i + 1][k] - pts[i][k]) * t for k in (0, 1))
                    g = r[i] + (r[i + 1] - r[i]) * t
                    d.ellipse([(x - g) * Z, (y - g) * Z, (x + g) * Z, (y + g) * Z], fill=255)
        return self.mascara(f)

    def pintar(self, m, rampa, raio=14, contorno=2, luz=(-0.35, -0.8, 0.55), claro=0.0, dentro=None):
        """dentro: só pinta por cima desta outra máscara"""
        if dentro is not None:
            m = m & dentro
        if contorno:
            borda = nd.binary_dilation(m, iterations=contorno, structure=nd.generate_binary_structure(2, 1))
            self.img[borda] = CONTORNO + (255,)
        d = np.minimum(nd.distance_transform_edt(m) / raio, 1)
        h = nd.gaussian_filter(np.sqrt(np.clip(1 - (1 - d) ** 2, 0, 1)) * raio, 1.6)
        gy, gx = np.gradient(h)
        n = np.sqrt(gx**2 + gy**2 + 1)
        lz = np.array(luz) / np.linalg.norm(luz)
        i = (-gx * lz[0] - gy * lz[1] + lz[2]) / n + claro
        t = np.digitize(i, [0.02, 0.24, 0.46, 0.74, 0.93])
        self.img[m] = np.concatenate([np.array(rampa)[t[m]], np.full((m.sum(), 1), 255)], 1)
        return m

    def ponto(self, x, y, cor, w=1, h=1):
        x, y = int(round(x)), int(round(y))
        self.img[y:y + h, x:x + w] = cor + (255,)


HEROI = os.path.join(os.path.dirname(os.path.dirname(SAIDA)), "g3 jogo", "Meu projeto de jogo", "assets", "heroi")
CALCA = [(16, 16, 24), (24, 25, 36), (34, 36, 50), (44, 47, 63), (56, 60, 78), (74, 80, 100)]
SAPATO = [(8, 8, 12), (14, 14, 20), (22, 22, 30), (36, 36, 46), (58, 58, 70), (120, 120, 136)]


def caju(a=(0, 0), b=(0, 0), sobe=0, rabo=0, boca=False, cheio=False, baixo=0, assusta=False, heroi=False):
    """a = perna de trás (ângulo da coxa, canela); b = perna da frente; baixo = quanto se abaixa"""
    t = Tela()
    oy = PE - 140 + sobe + baixo                         # o desenho base tem os pés em y = 140
    P = lambda pts: [(x + CX - 78, y + oy, *r) for x, y, *r in pts]
    cab = baixo * 0.55
    C = lambda pts: [(x + CX - 78 + cab * 0.5, y + oy + cab, *r) for x, y, *r in pts]

    def perna(x, ang, rampa, rampa_pe):
        qx, qy = x + CX - 78, 100 + oy
        e = 1 - baixo / 70
        a1, a2 = (math.radians(v) for v in ang)
        jx, jy = qx + 20 * e * math.sin(a1), qy + 20 * e * math.cos(a1)
        fx, fy = jx + 15 * e * math.sin(a2), jy + 15 * e * math.cos(a2)
        fy = min(fy, PE - 6)
        g = math.radians(-ang[1] * 0.5)
        pe = [(-9, -4), (2, -8), (14, -3), (22, 1), (21, 6, 1), (-8, 6, 1), (-11, 1)]
        pe = [(fx + u * math.cos(g) - v * math.sin(g), min(PE, fy + u * math.sin(g) + v * math.cos(g)), *r) for u, v, *r in pe]
        t.pintar(t.tubo([(jx, jy), (fx, fy)], [9, 6.5]), rampa, 8)
        t.pintar(t.poli(pe), rampa_pe, 7)
        for u in (10, 15, 20):                           # garras
            x0, y0 = fx + u * math.cos(g) - 3 * math.sin(g), min(PE - 2, fy + u * math.sin(g) + 3 * math.cos(g))
            t.ponto(x0, y0, OSSO[4], 2, 3)
        m = t.tubo([(qx, qy - 6), (jx, jy)], [17, 10])
        t.pintar(m, rampa, 13)

    perna(94, a, FUNDO, FUNDO)
    # braço de trás
    t.pintar(t.tubo(P([(118, 82), (130, 90), (137, 85)]), [5, 4, 3]), FUNDO, 5)
    # rabo
    r = rabo
    cauda = t.tubo(P([(62, 96), (38, 100), (16, 88 + r * 0.5), (-2, 66 + r), (-8, 52 + r * 1.5)]), [22, 17, 11, 5.5, 1.5])
    # crista: folhas do rabo até a cabeça
    for x, y, dx, dy, w in ((0, 58 + r * .9, -1, -17, 5), (11, 72 + r * .6, 3, -19, 6), (27, 82 + r * .3, 4, -20, 7)):
        t.pintar(t.poli(P([(x - w, y - 2), (x + dx * 0.6, y + dy * 0.8), (x + dx, y + dy, 1), (x + w * 0.4, y + dy * 0.35), (x + w, y + 4)])), CRISTA, 5)
    for x, y, dx, dy, w in ((90, 60, -19, -9, 8), (97, 45, -21, -13, 9), (104, 29, -20, -17, 9), (114, 14, -14, -20, 9), (128, 6, -4, -20, 8)):
        t.pintar(t.poli(C([(x - w * 0.6, y + 9), (x + dx * 0.6 - 2, y + dy * 0.55), (x + dx, y + dy, 1), (x + dx * 0.25 + 4, y + dy * 0.45), (x + w, y)])), CRISTA, 6)
    # corpo + pescoço + cabeça
    corpo = t.tubo(P([(66, 92), (92, 92)]), [26, 25]) | t.tubo(P([(96, 88)]) + C([(108, 56), (120, 30)]), [23, 15, 14])
    cranio = t.poli(C([(104, 26), (110, 8), (128, 0), (146, 4), (156, 14), (158, 28), (140, 44), (118, 46)]))
    if boca:
        cima = t.poli(C([(132, 4), (150, 4), (170, 8), (188, 12), (194, 20), (188, 26), (164, 27), (138, 30)]))
        baixo_m = t.poli(C([(120, 34), (142, 42), (164, 52), (176, 58), (172, 66), (152, 62), (124, 50)]))
        dentro = t.poli(C([(130, 24), (186, 25), (174, 58), (140, 46)]))
        t.pintar(dentro, BOCA, 20, 2)
        corpo |= cranio | cima | baixo_m
    else:
        foc = t.poli(C([(136, 8), (152, 7), (172, 12), (188, 18), (194, 28), (188, 37), (166, 42), (134, 45)]))
        corpo |= cranio | foc
        if cheio:
            corpo |= t.poli(C([(112, 34), (130, 24), (164, 26), (180, 38), (176, 56), (152, 66), (124, 60)]))
    t.pintar(corpo | cauda, CORPO, 17)
    # barriga com placas
    bar = t.tubo(P([(104, 113), (119, 94)]) + C([(125, 70), (128, 50)]), [18, 17, 12, 8])
    dentro = nd.binary_erosion(corpo, iterations=1)
    t.pintar(bar, BARRIGA, 12, 0, dentro=dentro, claro=0.06)
    borda = (bar & dentro) & ~nd.binary_erosion(bar & dentro)
    t.img[borda & nd.binary_dilation(corpo & ~bar)] = CORPO[1] + (255,)
    for k in range(6):                                   # listras das placas
        x0, y0 = P([(98 + k * 4.6, 108 - k * 10)])[0][:2]
        for q in range(26):
            xx, yy = int(x0 + q), int(y0 + 5 - ((q - 13) / 6) ** 2 * 0.8)
            if (bar & dentro)[yy, xx]:
                t.img[yy, xx] = BARRIGA[1] + (255,)
                if (bar & dentro)[yy + 1, xx]:
                    t.img[yy + 1, xx] = BARRIGA[4] + (255,)
    # escamas e pintas
    for x, y, g in ((58, 76, 4), (70, 71, 3), (50, 88, 3), (30, 92, 3), (14, 80, 2)):
        t.pintar(t.poli(P([(x - g, y), (x, y - g * .8), (x + g, y), (x, y + g * .8)])), CORPO[:1] * 2 + CORPO[1:2] * 3 + CORPO[2:3], 3, 0)
    for x, y, g in ((106, 58, 3), (110, 44, 3), (104, 70, 2), (112, 32, 2)):
        t.pintar(t.poli(C([(x - g, y), (x, y - g * .8), (x + g, y), (x, y + g * .8)])), CORPO[:1] * 2 + CORPO[1:2] * 3 + CORPO[2:3], 3, 0)
    # chifre
    t.pintar(t.poli(C([(164, 12), (170, -2), (176, -12, 1), (180, 2), (180, 15)])), CRISTA, 6)
    # boca, dentes, narina
    c = lambda x, y: C([(x, y)])[0][:2]
    if boca:
        for x in (150, 160, 170, 180):
            t.pintar(t.poli(C([(x - 3, 26, 1), (x + 3, 26, 1), (x, 33, 1)]), False), OSSO[2:3] + OSSO[4:5] * 5, 3, 1)
    else:
        for i in range(0, 46):
            x, y = c(146 + i, 35 + 4 * math.sin(i / 46 * 3.0) * (0.4 if cheio else 1) - (i > 40) * 2)
            t.ponto(x, y, CONTORNO, 1, 2)
        x, y = c(145, 33); t.ponto(x, y, CONTORNO, 3, 2)
        for q in (162, 176):
            x, y = c(q, 40)
            t.ponto(x, y, OSSO[4], 4, 2); t.ponto(x + 1, y + 2, OSSO[4], 2, 2)
    x, y = c(186, 20); t.ponto(x, y, CONTORNO, 3, 2)
    # olho com sobrancelha brava
    t.pintar(t.poli(C([(136, 14), (144, 10), (153, 12), (155, 21), (149, 27), (139, 26)])), [(190, 196, 210)] * 2 + [(236, 240, 248)] + [(255, 255, 255)] * 3, 6, 2)
    x, y = c(146, 14)
    if assusta:
        t.ponto(x, y + 3, (20, 14, 20), 4, 5)
    else:
        t.ponto(x, y, (176, 78, 14), 7, 11); t.ponto(x + 2, y + 1, (20, 14, 20), 4, 9); t.ponto(x + 1, y + 1, (255, 255, 255), 2, 3)
        t.pintar(t.poli(C([(130, 5, 1), (140, 5), (157, 13), (158, 18, 1), (146, 14), (132, 11, 1)])), CORPO, 5, 1)
    perna(66, b, CORPO, CORPO)
    # braço da frente
    t.pintar(t.tubo(P([(104, 84), (114, 95), (127, 91)]), [7, 5.5, 4.5]), CORPO, 7)
    for q in ((128, 86), (131, 90), (129, 95)):
        x, y = P([q])[0][:2]; t.ponto(x, y, OSSO[4], 4, 2)
    # sela: manta, couro e fivela
    t.pintar(t.poli(P([(44, 72), (52, 66), (90, 64), (96, 72), (92, 92), (84, 98), (56, 98), (47, 92)])), CRISTA[:1] + CRISTA[0:4] + CRISTA[3:4], 10)
    t.pintar(t.poli(P([(46, 66), (48, 58), (56, 63), (80, 63), (90, 56), (95, 64), (92, 80), (80, 86), (60, 86), (49, 80)])), SELA, 11)
    for q in range(52, 90, 4):
        x, y = P([(q, 90 + (1 if 58 < q < 84 else -1))])[0][:2]; t.ponto(x, y, OURO[4], 2, 2)
    t.pintar(t.poli(P([(66, 74), (74, 74), (74, 82), (66, 82)]), False), OURO, 4, 1)
    if heroi:                                            # o herói (arte do Rafael) sentado na sela
        h = Image.open(os.path.join(HEROI, "soco_1.png")).convert("RGBA").crop((0, 0, 69, 88))
        base = Image.fromarray(t.img)
        x, y = (int(v) for v in P([(36, 66 - 86)])[0][:2])
        base.alpha_composite(h, (x, max(0, y)))
        t.img = np.array(base)
        t.pintar(t.tubo(P([(63, 65), (86, 72), (87, 88)]), [10, 8.5, 6.5]), CALCA, 9)
        t.pintar(t.poli(P([(80, 89), (92, 87), (103, 93), (104, 98, 1), (80, 98, 1)])), SAPATO, 5)
    return Image.fromarray(t.img)


def salvar(img, *c):
    d = os.path.join(SAIDA, *c)
    os.makedirs(os.path.dirname(d), exist_ok=True)
    img.save(d, optimize=True)


QUADROS = {"parado": dict(a=(4, -4), b=(-2, -8)), "parado2": dict(a=(4, -4), b=(-2, -8), sobe=1, rabo=3),
           "pular": dict(a=(-30, -62), b=(48, -20), rabo=10), "cair": dict(a=(-12, -40), b=(24, 0), rabo=-10),
           "agachar": dict(a=(24, -30), b=(20, -34), baixo=16), "boca": dict(a=(4, -4), b=(-2, -8), boca=True),
           "cheio": dict(a=(4, -4), b=(-2, -8), cheio=True), "susto": dict(a=(-24, -60), b=(34, 10), boca=True, assusta=True)}
for i in range(8):
    f = i * math.pi / 4
    dob = lambda v: 8 + 42 * max(0, v)
    s, c = math.sin(f), math.cos(f)
    QUADROS[f"andar{i}"] = dict(a=(-30 * s, -30 * s - dob(-c)), b=(30 * s, 30 * s - dob(c)), sobe=-round(3 * abs(s)) + 1, rabo=round(4 * s))
    QUADROS[f"andarb{i}"] = dict(QUADROS[f"andar{i}"], boca=True)      # andando com a boca aberta
    QUADROS[f"andarc{i}"] = dict(QUADROS[f"andar{i}"], cheio=True)     # andando com a boca cheia

if __name__ == "__main__":
    for nome, q in QUADROS.items():
        if "andarb" not in nome and "andarc" not in nome:
            salvar(caju(**q), "caju", nome + ".png")
        salvar(caju(**q, heroi=True), "caju", "m_" + nome + ".png")
