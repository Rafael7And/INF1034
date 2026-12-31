"""Monta os dois cenários novos com pedaços das artes do Rafael e partes desenhadas em pixel art:
fase da Lapa (Arcos, casinhas, palmeiras e luzes, de noite) e fase das Cataratas do Iguaçu.
Rode com:  python ferramentas/desenhar_cenarios.py   (e "lapa" ou "cataratas" para fazer um só)"""
import tempfile, os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance
from scipy import ndimage as nd
from preparar_artes import ORIG, noite, acender, pedacos

FONTE = os.environ.get("FONTE") or os.path.join(tempfile.gettempdir(), "jersey15.ttf")
if not os.path.exists(FONTE):                                # a letra do jogo está em woff2; aqui ela vira ttf (pip install fonttools brotli)
    from fontTools.ttLib import TTFont
    _t = TTFont(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "jersey15.woff2")); _t.flavor = None; _t.save(FONTE)
W = 3840                                                     # o desenho se repete a cada 3840 pontos


def arte(i):
    return np.array(Image.open(os.path.join(ORIG, "fundos", f"fase {i}.png")).convert("RGB"))[:, :W]


def colar(base, peca, masc, x, y):
    """cola um pedaço; o que passa da direita continua na esquerda, para a emenda não aparecer"""
    h, w = masc.shape
    for i in range(w):
        c = (x + i) % W; m = masc[:, i]; ys = np.arange(h)[m] + y; ok = (ys >= 0) & (ys < 600)
        base[ys[ok], c] = peca[m, i][ok]


def bloco(a, k):
    return a.repeat(k, 0).repeat(k, 1)


def ruido(h, w, sy, sx, r):
    """ruído que emenda dos lados, de 0 a 1"""
    n = nd.gaussian_filter(r.random((h, w)), (sy, sx), mode=("nearest", "wrap"))
    return (n - n.min()) / (n.max() - n.min())


def maior(m):
    rot, _ = nd.label(m); t = np.bincount(rot.ravel()); t[0] = 0
    return rot == t.argmax()


def poligono(h, w, pts):
    im = Image.new("1", (w, h)); ImageDraw.Draw(im).polygon(pts, fill=1); return np.array(im)


MATO = np.array([[16, 58, 44], [24, 84, 46], [44, 116, 40], [84, 156, 36], [132, 190, 40], [176, 216, 70]])


def moitas(cor, m, linha, quant, raio, r, esc=1.0):
    """tufos redondos de árvore, com luz por cima; linha = altura do mato em cada coluna"""
    h, w = m.shape
    for _ in range(quant):
        x = int(r.integers(0, w)); rr = r.uniform(*raio); y = linha[x] + r.uniform(-1, 3); t = int(rr) + 3
        cols = np.arange(x - t, x + t + 1); y0, y1 = max(0, int(y) - t), min(h, int(y) + t + 1)
        yy, xx = np.mgrid[y0:y1, 0:len(cols)]; dx = cols[xx] - x; a = r.random(xx.shape); cw = cols % w
        dd = np.hypot(dx, (yy - y) * 1.15); lz = -(dx * .4 + (yy - y)) / rr * .5 + .5 + (r.random(xx.shape) - .5) * .35
        nn = np.clip((lz * 5.2).astype(int), 0, 5); q = dd < rr + a * 1.6 - .5; b = ~q & (dd < rr + .9) & (yy > y)
        sub, sm = cor[y0:y1][:, cw], m[y0:y1][:, cw]
        sub[b & sm] = MATO[0]; sub[q] = MATO[nn][q] * esc; sm |= q
        cor[y0:y1, cw] = sub; m[y0:y1, cw] = sm


# ---------------------------------------------------------------- LAPA
def arcos():
    """o aqueduto branco de dois andares: cor, máscara e a máscara da sombra de dentro dos arcos (em meia resolução)"""
    r = np.random.default_rng(5); passo, vao = 80, 27        # um arco a cada 160 pontos
    h, w = 172, W // 2; y0 = 68
    yy, xx = np.mgrid[y0:y0 + h, 0:w]; xc = (xx % passo) - passo / 2
    def aberto(dx, topo, mola, base):
        d = xc - dx
        return (yy < base) & (((yy >= mola) & (np.abs(d) < vao)) | ((yy < mola) & (d ** 2 + ((yy - mola) * vao / (mola - topo)) ** 2 < vao ** 2)))
    furo = aberto(0, 88, 115, 147) | aberto(0, 163, 190, 400)
    dentro = furo & ~(aberto(6, 86, 114, 147) & aberto(0, 88, 115, 147) | aberto(7, 160, 188, 400) & aberto(0, 163, 190, 400))
    parede = ~furo & (yy >= 72) & (yy < 240)
    manchas = ruido(h, w, 5, 3, r) * 0.6 + ruido(h, w, 14, 1.2, r) * 0.4
    paleta = np.array([[150, 140, 136], [182, 172, 162], [212, 203, 190], [232, 225, 212], [246, 241, 230]])
    n = 3 + (manchas > 0.66).astype(int) - (manchas < 0.40) - (manchas < 0.30) - (manchas < 0.22)
    n = np.clip(n - ((yy > 232) & (manchas < 0.6)), 0, 4)
    cor = paleta[n]
    # molduras: friso do trilho, friso do meio e base dos pilares
    for a, b, c in ((72, 73, 4), (73, 78, 3), (78, 79, 1), (79, 81, 0), (147, 148, 4), (148, 152, 3), (152, 153, 1), (153, 155, 0), (231, 232, 4), (232, 233, 1)):
        cor[(yy >= a) & (yy < b)] = paleta[c]
    borda = nd.binary_dilation(furo, iterations=2) & parede  # pedra clara em volta de cada arco
    cor[borda] = np.where(((xx + yy) % 7 == 0)[..., None], paleta[1], paleta[4])[borda]
    cor[nd.binary_dilation(furo) & parede] = paleta[0]
    cor[dentro] = np.where((manchas > 0.5)[..., None], [128, 116, 118], [108, 98, 106])[dentro]
    grade = ((yy >= 68) & (yy < 72)) & ((xx % 6 == 0) | (yy == 68))
    cor[grade] = [70, 66, 78]
    return cor.astype(np.uint8), parede | dentro | grade, y0


def catedral(k=2):
    """a Catedral do Rio, em forma de cone, com os vitrais acesos"""
    h, w = 62, 78; yy, xx = np.mgrid[0:h, 0:w]; larg = 15 + (yy / h) ** 1.15 * 23; d = (xx - w / 2 + .5) / larg
    m = np.abs(d) < 1; cor = np.zeros((h, w, 3), np.uint8)
    cor[:] = [120, 124, 140]; cor[d > -0.45] = [146, 150, 164]; cor[d > 0.15] = [108, 110, 130]; cor[d > 0.6] = [84, 86, 110]
    cor[(yy % 4 == 0)] = cor[(yy % 4 == 0)] * 0.8; cor[(yy < 2)] = [170, 172, 184]
    vit = np.abs(d + 0.12) < 0.13
    cor[vit] = np.array([[250, 190, 70], [230, 80, 70], [80, 180, 220], [120, 200, 110]])[((yy // 3 + xx) % 4)][vit]
    return bloco(cor, k), bloco(m, k)


def lapa():
    f1, f2 = arte(1), arte(2); r = np.random.default_rng(8)
    a = f2.copy()                                            # rua, casas e calçada da fase de São Paulo, vistas pelos arcos
    a[:311] = f2[20, 640]                                    # céu liso, da cor do dela
    # morros do Rio atrás, com o bondinho do Pão de Açúcar, e o morro de Santa Teresa cheio de casinhas
    morro = f1[46:262, 800:1532]; ceu = (morro[..., 2] > 200) & (morro[..., 2].astype(int) > morro[..., 0].astype(int) + 60) | (morro.min(-1) > 205)
    mm = maior(nd.binary_opening(~ceu, iterations=1)) | (~ceu & (morro.max(-1) < 120))
    fav = f2[28:300, 412:716]; cf = (fav[..., 2] > 190) & (fav[..., 2].astype(int) > fav[..., 0].astype(int) + 50) | (fav.min(-1) > 214) & (np.arange(272)[:, None] < 60)
    mf = maior(~cf); mf[:, :8] &= np.arange(272)[:, None] > 40
    for x, vira in ((60, 0), (1010, 1), (1990, 0), (2960, 1)):
        p, q = (morro[:, ::-1], mm[:, ::-1]) if vira else (morro, mm)
        colar(a, p, q, x, 60)
    for x, vira in ((760, 0), (1730, 1), (2700, 0), (3660, 1)):
        p, q = (fav[:, ::-1], mf[:, ::-1]) if vira else (fav, mf)
        colar(a, p, q, x, 38)
    cat, mc = catedral()
    for x in (560, 2480): colar(a, cat, mc, x, 60)
    verde = np.zeros((104, W // 3, 3)); mv = np.zeros((104, W // 3), bool); linha = 76 + 9 * ruido(1, W // 3, .1, 12, r)[0]
    for d, e in ((0, .55), (7, .7), (15, .85)): moitas(verde, mv, linha + d, 420, (4, 8), r, e)
    mv[88:] = True; v3, m3 = bloco(verde, 3)[:311], bloco(mv, 3)[:311]; a[:311][m3] = v3[m3]
    a[290:311] = np.where((np.abs(a[290:311].astype(int) - f2[20, 640]).sum(-1) < 30)[..., None], [70, 96, 80], a[290:311])
    # os Arcos
    cor, m, y0 = arcos(); cor, m = bloco(cor, 2), bloco(m, 2)
    sombra = np.zeros(a.shape[:2], bool); sombra[y0 * 2:y0 * 2 + m.shape[0]][m] = True
    fundo = a.astype(float); fundo[136:478] *= 0.80; a = fundo.astype(np.uint8)   # o que está atrás fica mais escuro
    colar(a, cor, m, 0, y0 * 2)
    arc = np.zeros_like(a); colar(arc, cor, m, 0, y0 * 2)
    for x0, x1, de in ((262, 350, 500), (1220, 1318, 1080), (834, 890, 700), (1688, 1744, 1560)):   # tira os troncos e postes da outra fase
        for u, v, t in ((x0, x1, de), (W - x1, W - x0, W - de - (x1 - x0))): f2[474:516, u:v] = f2[474:516, t:t + v - u]
    a[478:] = f2[478:]
    # casinhas coloridas na frente
    casa = f2[272:492, 1378:1670]; mc = poligono(220, 292, [(2, 40), (14, 8), (286, 8), (289, 40), (287, 206), (6, 206)])
    for x, ordem, vira in ((330, (0, 1, 2), 0), (1290, (2, 0, 1), 1), (2250, (2, 1, 0), 0), (3210, (1, 2, 0), 1)):
        c = casa.copy(); parede = (c[..., 2].astype(int) > c[..., 0].astype(int) + 25)
        c[parede] = c[parede][:, ordem]
        p, q = (c[:, ::-1], mc[:, ::-1]) if vira else (c, mc)
        colar(a, p, q, x, 272)
    # palmeiras do calçadão
    pal = f1[0:445, 1532:1828].astype(int); R, G, B = pal[..., 0], pal[..., 1], pal[..., 2]
    ym, xm = np.mgrid[0:445, 0:296]
    copa = (ym < 215) & ((G > B + 22) | (pal.sum(-1) < 190)) & ~((ym > 140) & (xm < 32)) & ~((ym > 165) & (xm < 95)) & ~((ym > 190) & (xm > 205))
    tronco = (ym >= 90) & (xm > 100 - (ym - 90) * .02) & (np.abs(xm - (146 - (ym - 90) * 0.068)) < 19 - (ym - 90) * .012) & ((R > B + 14) | (pal.sum(-1) < 200)) & (ym < 424)
    pe = (ym >= 418) & (xm > 72) & (xm < 196) & (ym < 443) & (np.abs(xm - 134) < 62)
    mp = maior(nd.binary_closing(copa | tronco)) | (pe & (ym > 424))
    for x, y in ((40, 48), (690, 40), (1010, 52), (1660, 44), (1960, 50), (2610, 40), (2930, 50), (3570, 46)):
        colar(a, pal.astype(np.uint8), mp, x, y)
    # postes de luz antigos
    luzes, d = [], None
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    for x in range(240, W, 480):
        for cx, l, c in ((x, 5, (24, 22, 34)), (x - 1, 2, (74, 72, 92))):
            d.rectangle((cx - l // 2, 300, cx + l // 2, 486), fill=c)
        d.rectangle((x - 9, 474, x + 9, 490), fill=(24, 22, 34)); d.rectangle((x - 6, 462, x + 6, 474), fill=(44, 42, 58)); d.rectangle((x - 26, 312, x + 26, 316), fill=(24, 22, 34))
        for s in (-26, 26):
            d.rectangle((x + s - 8, 290, x + s + 8, 294), fill=(24, 22, 34)); d.rectangle((x + s - 6, 294, x + s + 6, 311), fill=(255, 236, 170)); d.rectangle((x + s - 4, 285, x + s + 4, 290), fill=(24, 22, 34))
            luzes.append((x + s - 5, 296, 11))
    a = np.array(im)
    n, ceu = noite(Image.fromarray(a), 21, True)
    # céu de noite de festa: roxo em cima, rosado perto do morro
    g = np.clip(np.arange(600) / 250, 0, 1)[:, None, None]
    estrela = n.max(-1) > 0.55
    n = np.where((ceu & ~estrela)[..., None], np.array([.08, .06, .25]) * (1 - g) + np.array([.55, .22, .47]) * g, n)
    # os Arcos iluminados por baixo, com luz amarela
    dia = a / 255; alt = np.clip((np.arange(600)[:, None] - 130) / 340, 0, 1)
    branco = sombra & (a == arc).all(-1)
    luz = dia * (np.array([1.0, .80, .60]) * (0.42 + 0.48 * alt[..., None]))
    n = np.where(branco[..., None], np.clip(luz, 0, 1), n)
    n = np.clip(n * 1.06, 0, 1)
    # janelas acesas no morro e nas casas
    jan = []
    for y in range(90, 300, 8):
        for x in range(8, W - 8, 8):
            if not sombra[y, x] and not ceu[y - 3:y + 4, x - 3:x + 4].any() and dia[y, x].sum() > 1.15 and dia[y, x, 1] < dia[y, x, 0] + .06 and r.random() < 0.20: jan.append((x, y, 3))
    n = acender(n, jan, (1.0, .74, .34), 0.35, 5)
    n = acender(n, luzes, (1.0, .72, .36), 0.42, 20)
    # varal de luzinhas coloridas de um poste ao outro
    for cor in range(4):
        pts = []
        for x in range(0, W, 24):
            if (x // 24) % 4 == cor:
                u = ((x - 240) % 480) / 480; pts.append((x, int(306 + 62 * 4 * u * (1 - u)), 5))
        n = acender(n, [p for p in pts if p[0] < W - 8], [(1, .32, .30), (1, .82, .25), (.35, .9, .5), (.4, .65, 1)][cor], 0.5, 8)
    fim = (n * 255).astype(np.uint8)
    im = Image.fromarray(fim); pedacos(im, 6); return im


# ---------------------------------------------------------------- CATARATAS
def cataratas():
    f3 = arte(3); r = np.random.default_rng(12); k = 3; w, h = W // k, 200
    base = f3.copy(); yy, xx = np.mgrid[0:h, 0:w]
    lim = lambda s, a, b: (a + (b - a) * ruido(1, w, 0.1, s, r)[0])
    topo = lim(26, 60, 80) + lim(5, -2, 3)                   # beirada do paredão
    degrau = lim(20, 98, 112) + lim(4, -2, 2)                # degrau do meio, com mato
    pe = lim(16, 130, 139)
    cor = np.zeros((h, w, 3), float); m = np.zeros((h, w), bool)
    PEDRA = np.array([[48, 36, 44], [74, 54, 54], [104, 76, 64], [138, 104, 80], [168, 134, 100]])
    AGUA = np.array([[92, 170, 224], [140, 204, 240], [188, 230, 250], [226, 246, 255], [255, 255, 255]])
    # mata ao longe
    longe = lim(30, 44, 58) + lim(3, -2, 2)
    q = (yy >= longe) & (yy < topo + 4); cor[q] = [96, 158, 176]; cor[q & (yy < longe + 3)] = [120, 180, 190]; m |= q
    q = (yy >= longe + 9 + lim(4, -3, 3)) & (yy < topo + 4); cor[q] = [58, 128, 132]; m |= q
    # paredão de pedra, com camadas
    q = (yy >= topo) & (yy < pe + 8); t = ruido(h, w, 1.1, 5, r) * .55 + ruido(h, w, 5, 1.4, r) * .45
    n = np.digitize(t, [.33, .43, .55, .66]); n = np.clip(n - (np.abs(yy - degrau - 5) < 4), 0, 4); cor[q] = PEDRA[n][q]; m |= q

    moitas(cor, m, topo, 330, (4, 9), r, .92)
    moitas(cor, m, degrau, 200, (2.5, 6), r)

    # quedas d'água: a Garganta do Diabo é a maior; as outras se espalham
    quedas = [(210, 46), (640, 62), (1090, 50)]
    livres = [x for x in range(10, w, 34)]
    for x in livres:
        if all(abs((x - c + w / 2) % w - w / 2) > g + 14 for c, g in quedas[:3]) and r.random() < .74: quedas.append((x + int(r.integers(-8, 8)), int(r.integers(5, 15))))
    fio = ruido(h, w, 9, .55, r); fio2 = ruido(h, w, 3, .8, r); lista = []
    for c, g in quedas:
        grande = g > 40; dx = (xx - c + w / 2) % w - w / 2
        borda = g * (1 - .16 * np.clip(1 - (yy - topo[c % w]) / 12, 0, 1)) + (ruido(h, w, 6, .8, r) - .5) * (7 if grande else 4) + np.maximum(0, yy - degrau) * .06
        ini = topo[c % w] - 2 + (np.abs(dx) / g) ** 2 * (-5 if grande else 1)
        q = (np.abs(dx) < borda) & (yy >= ini) & (yy < pe + 8)
        if grande: q &= ~((np.abs(yy - degrau - 1) < 5) & (np.abs(dx) > g * .55) & (fio2 < .47))
        nivel = fio * .75 + fio2 * .25 + (np.abs(yy - ini) < 3) * .2 + (np.abs(yy - degrau - 7) < 2) * (.10 if grande else .05) - (np.abs(dx) > borda - 1.4) * .16
        cor[q] = AGUA[np.digitize(nivel, [.34, .44, .55, .66])][q]; m[q] = True
        lista.append(((c % w) * k, int(ini.min() if grande else topo[c % w]) * k, g * k))
    moitas(cor, m, topo + 1, 60, (3, 6), r, .95)
    for c, g in quedas[:3]:                                  # a mata não tapa a boca das quedas grandes
        dx = (xx - c + w / 2) % w - w / 2; q = (np.abs(dx) < g - 2) & (yy >= topo[c % w] - 2) & (yy < topo[c % w] + 14); cor[q] = AGUA[np.digitize(fio * .8 + .18, [.34, .44, .55, .66])][q]
    base[:h * k][bloco(m, k)] = bloco(cor.astype(np.uint8), k)[bloco(m, k)]
    # rio com espuma: a água da própria arte
    agua = f3[404:486, 990:1400]; faixa = np.concatenate([agua, agua[:, ::-1]], 1); faixa = np.tile(faixa, (1, 5, 1))[:, :W]
    linha = (bloco((pe + 3)[None, :], k)[0] * k).astype(int); Y = np.arange(600)[:, None]
    rio = (Y >= linha) & (Y < 486); src = np.zeros_like(base); src[404:486] = faixa; src[380:404] = faixa[:24]; base[rio] = src[rio]
    # névoa
    nev = np.zeros((h, w)); 
    for c, g in quedas:
        dx = (xx - c + w / 2) % w - w / 2; nev = np.maximum(nev, np.exp(-(dx / (g * 1.25 + 6)) ** 2 - ((yy - pe - 3) / (15 if g > 40 else 7)) ** 2) * (1.0 if g > 40 else .8))
    nev = nev + (ruido(h, w, 2.5, 4, r) - .5) * .5 * (nev > .08)
    ni = np.digitize(nev, [.2, .36, .52, .7]); alfa = np.array([0, .28, .5, .72, .9])[ni]; alfa = bloco(alfa, k)[..., None]; alfa[486:] = 0
    base = (base * (1 - alfa) + np.array([240, 250, 255]) * alfa)
    # arco-íris na maior queda
    cx, cy = 640 * k, 470; Y, X = np.mgrid[0:600, 0:W] // k * k; d = np.hypot(X - cx - 150, (Y - cy) * 1.05)
    for i, c in enumerate(((235, 70, 70), (250, 160, 60), (250, 230, 90), (90, 210, 110), (80, 160, 240), (150, 100, 220))):
        q = (d >= 300 - i * 9) & (d < 309 - i * 9) & (Y < 400); f = np.clip((400 - Y) / 160, 0, 1)[..., None] * .42
        base = np.where(q[..., None], base * (1 - f) + np.array(c) * f, base)
    base = base.astype(np.uint8)
    # na frente: as árvores e moitas da própria arte
    verde = (f3[..., 1].astype(int) > f3[..., 2].astype(int) + 28)
    X, Y = np.meshgrid(np.arange(W), np.arange(600)); cx = np.minimum(X, W - X)
    copa = verde & (np.hypot(cx, (Y - 243)) < 172) & (Y < 330)
    tronco = (cx < 78) & (Y >= 292) & (Y < 470) & (f3[..., 0].astype(int) > f3[..., 2].astype(int) + 14) & (np.abs(cx - 28) < 60 - np.clip((Y - 292) * .5, 0, 32))
    moita = verde & (((X - 175) / 102) ** 2 + ((Y - 470) / 96) ** 2 < 1) & (Y > 372 + np.abs(X - 160) * .28) | verde & (Y > 424) & ((X < 640) | (X > 1630) & (X < 2220) | (X > 3200)) | verde & (Y > 462)
    moita |= verde & (((X - (W - 175)) / 102) ** 2 + ((Y - 470) / 96) ** 2 < 1) & (Y > 372 + np.abs(X - (W - 160)) * .28)
    # mato atrás dos troncos, para não sobrar pedaço da arte antiga entre eles
    cor[:] = 0; m[:] = False; meio = np.abs((np.arange(w) + w // 2) % w - w // 2)
    for d in (0, 9, 18, 27): moitas(cor, m, np.minimum(170, 113 + d + np.maximum(0, meio - 22) * 1.6), 900, (3, 7), r, .62 + d * .009)
    m &= (meio < 62) & (np.arange(h)[:, None] < 162); q = bloco(m, k); base[q] = bloco(np.clip(cor, 0, 255).astype(np.uint8), k)[q]
    fr = np.roll(copa | tronco | moita, W // 2, 1); fr = np.roll(nd.binary_closing(fr, iterations=2), -(W // 2), 1); base[fr] = f3[fr]
    base[484:] = f3[484:]
    im = Image.fromarray(base); im = ImageEnhance.Color(im).enhance(1.05); pedacos(im, 7)
    print("quedas:", sorted(lista)); return im



# ---------------------------------------------------------------- MARACANÃ
def letreiro(txt, alt, cor, fundo, larg):
    from PIL import ImageFont
    f = ImageFont.truetype(FONTE, 46); im = Image.new("L", (900, 70)); ImageDraw.Draw(im).text((10, 6), txt, font=f, fill=255)
    im = im.crop(im.getbbox()); im = im.resize((round(im.width * alt / im.height), alt), Image.LANCZOS)
    p = np.zeros((alt + 8, larg, 3), np.uint8); p[:] = fundo; x = max(0, (larg - im.width) // 2); t = np.array(im)[:, :larg - x] > 120
    p[4:4 + alt, x:x + t.shape[1]][t] = cor; return p


def maracana():
    r = np.random.default_rng(31); k = 3; w, h = W // k, 200; yy, xx = np.mgrid[0:h, 0:w]; cor = np.zeros((h, w, 3), float)
    g = np.clip(yy / 60, 0, 1)[..., None]; cor[:] = np.array([44, 60, 140]) * (1 - g) + np.array([240, 130, 110]) * g     # céu de fim de tarde
    f1 = arte(1)
    # cobertura clara do estádio, com as hastes
    teto = 30 + 5 * np.cos(xx / w * 2 * np.pi * 3); q = yy >= teto
    cor[q] = [214, 220, 232]; cor[q & (yy < teto + 2)] = [250, 252, 255]; cor[q & (yy > teto + 8)] = [150, 160, 186]; cor[q & (yy > teto + 13)] = [84, 90, 122]
    cor[q & (yy < teto + 13) & (xx % 20 == 0)] = [172, 182, 204]; cor[q & (yy >= teto + 16)] = [34, 34, 62]
    # torcida em dois andares
    CORES = np.array([[246, 214, 60], [246, 214, 60], [34, 150, 78], [34, 150, 78], [240, 244, 250], [48, 92, 200], [226, 74, 66], [250, 236, 160]])
    PELE = np.array([[250, 206, 168], [214, 152, 108], [156, 98, 66], [104, 64, 46]])
    def torcida(y0, y1, claro):
        for f, y in enumerate(range(y0, y1, 4)):
            cor[y:y + 4] = np.array([58, 56, 92]) * claro
            for x in range((f % 2) * 2, w - 3, 4):
                if x % 96 in (0, 1, 2, 3): cor[y:y + 4, x:x + 4] = np.array([[150, 152, 172], [110, 112, 136]])[f % 2] * claro; continue   # escadas
                if r.random() < .07: continue
                c = CORES[r.integers(0, 8)] * claro * r.uniform(.86, 1.05); b = r.random()
                cor[y + 2:y + 5, x:x + 3] = c; cor[y:y + 2, x + 1:x + 2] = PELE[r.integers(0, 4)] * claro; cor[y, x + 1] = np.array([40, 28, 34]) * claro
                if b < .13: cor[y, x] = cor[y + 1, x] = c; cor[y, x + 2] = cor[y + 1, x + 2] = c     # braços para cima
    torcida(49, 82, .72); cor[82:91] = [226, 230, 240]; cor[82] = [255, 255, 255]; cor[89:91] = [120, 124, 150]
    torcida(94, 130, .95); cor[91:94] = [40, 40, 70]
    # faixas e bandeirões na torcida
    for i, x in enumerate(range(60, w, 128)):
        c = [[24, 140, 70], [246, 210, 50], [40, 90, 200], [240, 240, 246]][i % 4]; y = 100 + (i % 3) * 5
        on = np.round(np.sin(np.arange(34) / 5) * 1.5).astype(int)
        for d in range(34):
            cor[y + on[d]:y + on[d] + 15, x + d] = np.array(c) * (1.08 if (d // 5) % 2 else .92)
            if i % 4 < 2 and abs(d - 17) < 12:
                e = int((12 - abs(d - 17)) * .5); cor[y + on[d] + 7 - e:y + on[d] + 8 + e, x + d] = [246, 210, 50] if i % 4 == 0 else [24, 140, 70]
    base = bloco(np.clip(cor, 0, 255).astype(np.uint8), k)
    for x in range(480, W, 960):                             # o nome do estádio
        base[247:273, x - 150:x + 150] = letreiro("MARACANÃ", 18, (28, 60, 140), (226, 230, 240), 300)
    # placas em volta do campo
    base[390:396] = [30, 30, 50]
    nomes = [("PASTEL DA FEIRA", (255, 240, 200), (190, 60, 40)), ("CALDO DE CANA", (30, 60, 20), (190, 220, 80)), ("CAJU", (255, 220, 60), (20, 120, 70)), ("A FUGA", (255, 216, 74), (60, 30, 90)), ("VAI, BRASIL!", (20, 90, 50), (250, 214, 60)), ("LOJA DO CAJU", (240, 250, 255), (30, 100, 170))]
    for i, x in enumerate(range(0, W, 320)):
        t, c, f = nomes[i % 6]; p = letreiro(t, 26, c, f, 312); p[:3] = np.minimum(np.array(f) + 60, 255); base[396:430, x + 4:x + 316] = p; base[396:430, x:x + 4] = [30, 30, 50]
    base[430:436] = [40, 44, 60]
    # gramado listrado, com textura de folhinhas
    n = ruido(56, w, .6, 1.3, r); gy, gx = np.mgrid[0:56, 0:w]; faixa = ((gx + gy * .0) // 40).astype(int) % 2
    gr = np.array([[46, 140, 50], [58, 160, 54], [74, 178, 60], [96, 196, 70]])[np.digitize(n, [.34, .5, .7])] * (1.0 - .10 * faixa[..., None])
    gr[8:10] = [244, 250, 244]; gr[47:49] = gr[47:49] * .8; gr[49:] = gr[49:] * .74
    for x in range(0, w, 3): gr[r.integers(44, 48):49, x] = [110, 206, 76]
    base[436:600] = bloco(np.clip(gr, 0, 255).astype(np.uint8), 3)[:164]
    # traves ao fundo
    im = Image.fromarray(base); d = ImageDraw.Draw(im)
    for x in (960, 2880):
        for i in range(0, 181, 12): d.line((x - 90 + i, 352, x - 90 + i, 458), fill=(206, 214, 226))
        for y in range(352, 458, 12): d.line((x - 90, y, x + 90, y), fill=(206, 214, 226))
        for a, b in (((x - 96, 344, x - 89, 464), (250, 250, 255)), ((x + 90, 344, x + 97, 464), (250, 250, 255)), ((x - 96, 344, x + 97, 351), (250, 250, 255)), ((x - 91, 351, x - 89, 464), (150, 156, 180)), ((x + 95, 351, x + 97, 464), (150, 156, 180)), ((x - 89, 350, x + 90, 351), (150, 156, 180))): d.rectangle(a, fill=b)
    # refletores
    luz = []
    for x in range(160, W, 320):
        y = int(92 + 15 * np.cos(x / W * 6 * np.pi)); d.rectangle((x - 33, y + 34, x + 33, y + 48), fill=(24, 24, 44))
        for i in range(5): d.rectangle((x - 29 + i * 12, y + 37, x - 21 + i * 12, y + 45), fill=(255, 252, 230)); luz.append((x - 28 + i * 12, y + 38, 6))
    n = acender(np.array(im) / 255, luz, (.95, .95, .82), .30, 26)
    f = (n * 255).astype(np.uint8); im = Image.fromarray(f); pedacos(im, 8); return im


# ---------------------------------------------------------------- PÃO DE AÇÚCAR
def pao():
    f1 = arte(1); r = np.random.default_rng(44); a = np.zeros((600, W, 3), np.uint8); a[:] = f1[8, 860]
    # nuvens
    nuv = f1[0:104, 800:1160]; mn = nuv.min(-1) > 150
    for x, y in ((120, 6), (900, 34), (1500, 0), (2100, 26), (2700, 4), (3300, 36)): colar(a, nuv, maior(mn), x, y)
    # mar e praia lá embaixo
    mar = f1[252:288, 790:1222]; mar = np.concatenate([mar, mar[:, ::-1]], 1); mar = np.tile(mar, (1, 5, 1))[:, :W]
    agua = mar[10:34]                                       # só a água, sem a areia da beirada
    a[252:262] = mar[:10]
    for i in range(6): a[262 + i * 24:286 + i * 24] = np.roll(agua, i * 170, 1)
    a[384:480] = MATO[1]
    # morros com o Pão de Açúcar, o morro da Urca e a cidade
    m1 = f1[44:254, 722:1630].copy(); h1, w1 = m1.shape[:2]; yy, xx = np.mgrid[0:h1, 0:w1]
    ceu = (m1[..., 2] > 200) & (m1[..., 2].astype(int) > m1[..., 0].astype(int) + 60) | (m1.min(-1) > 205) & (yy < 110)
    q = maior(~ceu | (m1.max(-1) < 120)) & ~((xx > 803) & (yy < 120) & (m1[..., 1] > m1[..., 2].astype(int) + 60)) & ~((xx < 72) & (yy < 146 + (72 - xx) * .5))
    furo = poligono(h1, w1, [(440, 209), (496, 150), (540, 141), (822, 143), (904, 209)]); mt = np.zeros((h1 // 2, w1 // 2, 3)); mm = np.zeros((h1 // 2, w1 // 2), bool)
    for l in range(66, 110, 5): moitas(mt, mm, np.full(w1 // 2, l), 170, (2.5, 5), r, .62 + (l % 3) * .04)
    mata = bloco(np.clip(mt * [.50, .80, 1.5] + [14, 10, 34], 0, 255).astype(np.uint8), 2)
    dente = np.repeat(np.repeat(r.integers(-5, 6, (h1 // 6 + 1, w1 // 6 + 1)), 6, 0), 6, 1)[:h1, :w1]    # beirada irregular, para não ficar um corte reto
    furo = furo & (np.roll(furo, 5, 0) | (dente > 0)) & (np.roll(furo, 6, 1) | (dente > 1))
    m1[furo] = mata[furo]; q |= furo
    for x, v in ((60, 0), (1330, 1), (2600, 0)):
        p, t = (m1[:, ::-1], q[:, ::-1]) if v else (m1, q); colar(a, p, t, x, 46)
    # barquinhos
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    for i in range(16):
        x, y = int(r.integers(20, W - 60)), int(r.integers(285, 372)); e = 1 + (y - 285) / 60; L = int(16 * e)
        d.polygon([(x, y), (x + L, y), (x + L - 4, y + int(5 * e)), (x + 4, y + int(5 * e))], fill=(244, 244, 250)); d.rectangle((x, y + int(5 * e), x + L, y + int(5 * e) + 1), fill=(150, 214, 224))
        if i % 2: d.polygon([(x + L // 2, y - int(17 * e)), (x + L // 2, y - 2), (x + L - 2, y - 2)], fill=(255, 250, 240)); d.line((x + L // 2, y - int(17 * e), x + L // 2, y), fill=(120, 90, 80))
    a = np.array(im)
    # luz de fim de tarde
    t = a.astype(float) / 255; Y = np.arange(600)[:, None]; azul = np.abs(a.astype(int) - f1[8, 860].astype(int)).sum(-1) < 24; g = np.clip(Y / 260, 0, 1)[..., None]
    c = np.where(g < .5, np.array([.20, .42, .86]) * (1 - 2 * g) + np.array([.98, .62, .56]) * 2 * g, np.array([.98, .62, .56]) * (2 - 2 * g) + np.array([1, .84, .50]) * (2 * g - 1))
    c = np.round(c * 28) / 28; t = np.where(azul[..., None], c, t * np.array([1.12, .90, .80]) + np.array([.07, .02, .03]))
    X = np.arange(W)[None, :]; sol = np.hypot((X - 1150) // 3 * 3, (Y - 206) // 3 * 3) + np.where(azul, 0, 999); t[sol < 40] = [1, .95, .70]; h = np.exp(-(np.hypot(X - 1150, Y - 206) / 170) ** 2)[..., None] * azul[..., None]; t = t + h * np.array([.25, .20, .02])
    t[(np.abs(X - 1150) < 60 - (Y - 252) * .1) & (Y > 254) & (Y < 380) & ((Y // 3 * 7 + X // 24 * 5) % 5 < 2)] = [1, .88, .60]
    a = (np.clip(t, 0, 1) * 255).astype(np.uint8)
    # mata do alto do morro e mirante de pedra
    k = 3; w, h = W // k, 200; cor = np.zeros((h, w, 3)); m = np.zeros((h, w), bool); linha = 130 + 9 * ruido(1, w, .1, 22, r)[0] - 3
    for dd, e, rr in ((0, .62, (4, 9)), (7, .8, (4, 9)), (15, .98, (4, 8))): moitas(cor, m, linha + dd, 330, rr, r, e)
    m[151:157] = True; cor[151:157][cor[151:157].sum(-1) == 0] = MATO[1]
    v, q = bloco(cor * np.array([1.10, .97, .90]), k), bloco(m, k); a[q] = np.clip(v, 0, 255).astype(np.uint8)[q]
    yy, xx = np.mgrid[0:h, 0:w]; n = ruido(h, w, 1.6, 2.6, r); P = np.array([[122, 92, 92], [158, 122, 112], [190, 152, 132], [216, 180, 150], [238, 208, 172]])
    lin = (yy - 157) // 6; junta = ((xx + (lin % 2) * 11 + (lin * 7) % 5) % 22 == 0) | ((yy - 157) % 6 == 0); pi = np.clip(np.digitize(n, [.3, .42, .58, .74]) - junta * 2 - (yy > 179) * 1, 0, 4); chao = P[pi]
    chao[(yy >= 157) & (yy < 159)] = P[4]; chao[yy >= 181] = chao[yy >= 181] * .78; chao[(yy == 180) | (yy == 181)] = P[0] * .6
    a[471:600] = bloco(chao[157:200], k)[:129].astype(np.uint8)
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    for y, l in ((424, 7), (448, 5)): d.rectangle((0, y - 2, W, y + l + 2), fill=(58, 34, 34)); d.rectangle((0, y, W, y + l), fill=(176, 112, 72)); d.rectangle((0, y, W, y + 1), fill=(232, 172, 112))
    for x in range(48, W, 96): d.rectangle((x - 7, 412, x + 7, 474), fill=(58, 34, 34)); d.rectangle((x - 5, 414, x + 5, 474), fill=(150, 92, 60)); d.rectangle((x - 5, 414, x - 2, 474), fill=(216, 150, 98)); d.rectangle((x - 5, 414, x + 5, 417), fill=(240, 186, 128))
    f = np.array(im); im = Image.fromarray(f); pedacos(im, 9); return im


if __name__ == "__main__":
    todos = {"lapa": lapa, "cataratas": cataratas, "maracana": maracana, "pao": pao}
    for q in sys.argv[1:] or todos:
        im = todos[q]()
        if os.environ.get("VER"): im.crop((0, 0, W, 600)).save(os.path.join(os.environ["VER"], q + ".png"))
