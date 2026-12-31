"""Pega as artes do Rafael (pasta "g3 jogo") e deixa no tamanho certo para o celular:
recorta os quadros das animações, tira o fundo do juiz, corta os cenários em pedaços e cria as versões de noite e de pôr do sol.
Rode com:  python ferramentas/preparar_artes.py"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
from scipy import ndimage as nd

AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIG = os.path.join(os.path.dirname(AQUI), "g3 jogo", "Meu projeto de jogo", "assets")
DEST = os.path.join(AQUI, "arte")
E = 1.8                                  # pixels de imagem por unidade do jogo (600 de altura = 1080 px)

# altura de cada personagem parado, em unidades do jogo
ALTURAS = {"mob_sapo_toga": 100, "mob_burocrata": 108, "mob_cartazista": 142, "mob_panfleteiro": 112, "mob_patriota": 132,
           "boss_megafone": 170, "boss_fiscal": 176, "boss_juiz": 180}


def gravar(img, *c, **k):
    d = os.path.join(DEST, *c)
    os.makedirs(os.path.dirname(d), exist_ok=True)
    img.save(d, **(k or {"optimize": True}))


def tirar_fundo(img):
    """O fundo do juiz é um branco meio transparente: apaga o que está ligado à borda da imagem."""
    a = np.array(img)
    claro = (a[..., :3].min(-1) > 175) & (a[..., :3].max(-1).astype(int) - a[..., :3].min(-1) < 26) & (a[..., 3] < 225)
    rot, _ = nd.label(claro)
    grandes = np.bincount(rot.ravel()) > 700
    grandes[0] = False
    fundo = grandes[rot]
    liso = (a[..., :3].min(-1) > 165) & (a[..., :3].max(-1).astype(int) - a[..., :3].min(-1) < 30)
    rot2, _ = nd.label(liso | fundo)                          # o contorno preto segura: a peruca não some
    fundo |= np.isin(rot2, np.unique(rot2[fundo])) & (rot2 > 0)
    a[..., 3] = np.where(fundo, 0, 255)
    solto, n = nd.label(a[..., 3] > 0)                       # tira sujeirinhas soltas
    tam = np.bincount(solto.ravel())
    a[..., 3][tam[solto] < 60] = 0
    a[..., 3] = (nd.gaussian_filter(a[..., 3].astype(float), 0.8) > 150) * 255
    return Image.fromarray(a)


def animacao(nome, altura):
    f = Image.open(os.path.join(ORIG, "skins", nome + "_anim.png")).convert("RGBA")
    if "juiz" in nome:
        f = tirar_fundo(f)
    quadros = [f.crop((c * 512, r * 512, c * 512 + 512, r * 512 + 512)) for r in (0, 1) for c in (0, 1, 2)]
    dados = []
    for q in quadros:
        m = np.array(q)[..., 3] > 100
        rot, _ = nd.label(m)                                 # pedacinho do quadro vizinho que vazou: fora
        area = np.bincount(rot.ravel())
        lixo = [v for v in np.unique(np.concatenate([rot[:, :3].ravel(), rot[:, -3:].ravel()])) if v and area[v] < 1500]
        qa = np.array(q); qa[nd.binary_dilation(np.isin(rot, lixo), iterations=3)] = 0
        q = Image.fromarray(qa); quadros[len(dados)] = q
        m &= ~np.isin(rot, lixo)
        ys, xs = np.where(m)
        y1 = ys.max()
        pes = np.where(m[y1 - 50:y1 + 1].any(0))[0]
        pes = pes[(pes > xs.min() - 1)]
        dados.append((xs.min(), xs.max(), ys.min(), y1, (pes.min() + pes.max()) / 2))
    k = altura * E / (dados[0][3] - dados[0][2])
    meio = max(max(d[4] - d[0], d[1] - d[4]) for d in dados) + 4
    topo = max(d[3] - d[2] for d in dados) + 4
    w, h = int(round(meio * 2 * k)), int(round(topo * k))
    tira = Image.new("RGBA", (w * 6, h))
    for i, (q, d) in enumerate(zip(quadros, dados)):
        g = Image.new("RGBA", (int(meio * 2), int(topo)))
        g.paste(q, (int(meio - d[4]), int(topo - d[3] - 1)))
        tira.paste(g.resize((w, h), Image.LANCZOS), (i * w, 0))
    gravar(tira, "gente", nome.split("_", 1)[1] + ".png")
    print(f'  {nome.split("_", 1)[1]}: {{ w: {w}, h: {h} }},')


def heroi():
    for n in os.listdir(os.path.join(ORIG, "heroi")):
        gravar(Image.open(os.path.join(ORIG, "heroi", n)).convert("RGBA"), "heroi", n)


def figura(origem, area, larg, saida):
    a = Image.open(os.path.join(ORIG, origem)).convert("RGBA")
    if area:
        a = a.crop(area)
    a = a.crop(a.getchannel("A").point(lambda v: 255 if v > 128 else 0).getbbox())
    gravar(a.resize((larg, round(larg * a.height / a.width)), Image.LANCZOS), "objetos", saida)


def achar_ceu(a):
    m = (a[..., 2] > 0.93) & (a[..., 2] > a[..., 0] + 0.1) & (np.arange(a.shape[0])[:, None] < 360)
    rot, _ = nd.label(m)
    tam = np.bincount(rot.ravel()); tam[0] = 0
    return nd.binary_dilation(tam[rot] > 40, iterations=1)


def noite(img, semente, lua):
    """Transforma um cenário de dia em noite: tinge de azul, acende janelas e põe estrelas."""
    a = np.array(img).astype(float) / 255
    lum = a @ [0.3, 0.59, 0.11]
    n = a * 0.35 + lum[..., None] * 0.65
    n = n ** 1.35 * np.array([0.40, 0.46, 0.86]) + np.array([0.02, 0.02, 0.07])
    h, w = lum.shape
    r = np.random.default_rng(semente)
    ceu = achar_ceu(a)
    grad = np.clip(1 - np.arange(h) / 330, 0, 1)[:, None, None]
    n = np.where(ceu[..., None], np.array([0.09, 0.07, 0.24]) * grad + np.array([0.36, 0.20, 0.44]) * (1 - grad), n)
    for _ in range(520):
        x, y = r.integers(3, w - 3), int(r.integers(3, 230) * r.random())
        if ceu[y - 2:y + 3, x - 2:x + 3].all():
            n[y:y + 2, x:x + (2 if r.random() < .3 else 1)] = 0.6 + 0.4 * r.random()
    return np.clip(n, 0, 1), ceu


def acender(n, caixas, cor, forca=0.8, raio=22):
    """soma um brilho em volta de cada luz"""
    luz = np.zeros(n.shape[:2])
    for x, y, g in caixas:
        luz[y:y + g + 1, x:x + g] = 1
    b = nd.gaussian_filter(luz, raio) * raio * 2.6 + nd.gaussian_filter(luz, 4) * 5
    n = n + np.clip(b, 0, 1)[..., None] * np.array(cor) * forca
    n[luz > 0] = np.clip(np.array(cor) * 1.25 + .1, 0, 1)
    return np.clip(n, 0, 1)


def pedacos(img, numero):
    """corta em 8 pedaços de 960 (muitos celulares não aceitam imagem maior que 2048)"""
    for i in range(8):
        gravar(img.crop((i * 960, 0, i * 960 + 960, 600)).convert("RGB"), "fundos", f"f{numero}_{i}.jpg", quality=90, subsampling=0)
    gravar(img.crop((0, 0, 900, 600)).resize((480, 320), Image.LANCZOS).convert("RGB"), "fundos", f"mini{numero}.jpg", quality=86)


def janelas(a, y0, y1, r, chance, mascara):
    s = []
    for y in range(y0, y1, 9):
        for x in range(6, a.shape[1] - 6, 9):
            if r.random() < chance and mascara[y, x]:
                s.append((x, y, 3))
    return s


def corcovado(fundo):
    """Levanta o pico do morro (com a textura da própria arte) e apoia o Cristo Redentor no alto"""
    a = np.array(fundo); antes = a.copy()
    cristo = Image.open(os.path.join(DEST, "objetos", "cristo.png")).convert("RGBA")
    for centro in (328, 328 + 3840):                         # o desenho se repete a cada 3840 pontos
        xs = np.arange(centro - 95, centro + 96); topo = []
        for x in xs:                                         # onde o mato encontra o céu em cada coluna
            c = antes[:, x].astype(int)
            verde = (c[:, 1] > c[:, 2] - 30) & (c[:, 0] < 130) & (c.sum(1) < 390)
            topo.append(next((y for y in range(80, 145) if verde[y:y + 5].sum() >= 4), 145))
        liso = nd.gaussian_filter1d(nd.median_filter(np.array(topo, float), 21, mode="nearest"), 3)
        q = np.abs(xs - centro) / 95; sobe = np.round(32 * (1 - q * q) ** 2).astype(int); base = 141
        for x, y, h in zip(xs, liso.round().astype(int) - 7, sobe):
            de = y + (np.arange(y - h, base) - (y - h)) * (base - y) / (base - y + h)
            novo = antes[de.astype(int), x]; ceu = novo.astype(int).sum(1) > 440; ceu[14:] = False   # não carrega nuvem junto
            a[y - h:base, x] = np.where(ceu[:, None], antes[y - h:base, x], novo)
        pe = int(round(liso[95] - sobe[95])) + 3
        mato = a.copy(); img = Image.fromarray(a); img.paste(cristo, (centro - 23, pe - 53), cristo); a = np.array(img)
        for x in range(centro - 14, centro + 15):            # o mato do pico cobre o pé da estátua
            y = pe - 4 + (x * 7 % 3); a[y:pe + 1, x] = mato[y + 2:pe + 3, x]
    return Image.fromarray(a)


def cenarios():
    f = [Image.open(os.path.join(ORIG, "fundos", f"fase {i}.png")).convert("RGB") for i in (1, 2, 3)]
    f[0] = corcovado(f[0])
    vivo = lambda im: ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.1)).enhance(1.05)
    pedacos(vivo(f[0]), 1)
    pedacos(vivo(f[1]), 2)
    # fase 3: São Paulo de madrugada
    a = np.array(f[1]).astype(float) / 255
    n, ceu = noite(f[1], 7, True)
    r = np.random.default_rng(3)
    folha = nd.binary_dilation(a[..., 1] > np.maximum(a[..., 0], a[..., 2]) + 0.03, iterations=4)
    pred = (abs(a[..., 0] - a[..., 2]) < 0.35) & ~nd.binary_dilation(ceu, iterations=5) & (a.sum(-1) > 1.1) & ~folha
    n = acender(n, janelas(a, 60, 210, r, 0.16, pred), (1.0, 0.78, 0.36), 0.35, 5)
    n = acender(n, janelas(a, 225, 330, r, 0.02, pred), (1.0, 0.72, 0.32), 0.4, 9)
    pedacos(Image.fromarray((n * 255).astype(np.uint8)), 3)
    # fase 4: Paraná no pôr do sol
    a = np.array(f[2]).astype(float) / 255
    y = np.linspace(0, 1, 600)[:, None, None]
    ceu = achar_ceu(a)
    t = a * np.array([1.12, 0.86, 0.72]) + np.array([0.06, 0.01, 0.03])
    g = np.clip(y * 600 / 330, 0, 1)
    cor = np.where(g < .5, np.array([.36, .30, .62]) * (1 - g * 2) + np.array([.93, .48, .46]) * g * 2, np.array([.93, .48, .46]) * (2 - g * 2) + np.array([1, .80, .42]) * (g * 2 - 1))
    t = np.where(ceu[..., None], cor * 0.86 + a * 0.16, t)
    pedacos(Image.fromarray((np.clip(t, 0, 1) * 255).astype(np.uint8)), 4)
    # fase 5: a fronteira à noite
    n, ceu = noite(f[2], 11, True)
    pedacos(Image.fromarray((n * 255).astype(np.uint8)), 5)


def frente():
    """folhas de palmeira e galhos desfocados, que passam na frente da câmera"""
    f = Image.open(os.path.join(ORIG, "fundos", "fase 1.png")).convert("RGB").crop((500, 0, 790, 190))
    a = np.array(f).astype(int)
    m = Image.fromarray((((a[..., 1] > a[..., 2] + 18) | (a.sum(-1) < 190)) * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))
    f = f.convert("RGBA"); f.putalpha(m)
    g = Image.new("RGBA", (980, 660)); f = f.resize((900, 590), Image.LANCZOS); g.paste(f, (40, 30), f)
    v = np.array(g.filter(ImageFilter.GaussianBlur(7))).astype(float); v[..., :3] *= [.45, .5, .6]
    gravar(Image.fromarray(v.astype(np.uint8)), "fundos", "frente.png")


if __name__ == "__main__":
    heroi(); frente()
    for n, h in ALTURAS.items():
        animacao(n, h)
    # o Sapo-Mor e o Rei do Panfleto são chefes: as mesmas artes, em tamanho grande
    folha = "Ícones Pixelados_ Vida, Trabalho e Laser.png"
    figura(folha, (0, 0, 700, 724), 72, "vida.png")
    figura(folha, (1400, 0, 2172, 724), 80, "laser.png")
    figura("skins/caixa.png", None, 87, "caixa.png")
    figura("skins/ataque_sapo.png", None, 60, "esfera.png")
    cenarios()
