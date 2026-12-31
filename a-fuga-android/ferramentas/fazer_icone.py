# Gera o ícone e a tela de abertura do aplicativo a partir do desenho do Caju.
import glob, os
from PIL import Image, ImageDraw
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI)
RES = os.path.join(RAIZ, "android/app/src/main/res")
FUNDO = (255, 200, 40, 255); ESCURO = (13, 10, 26)
caju = Image.open(os.path.join(RAIZ, "arte/caju/boca.png")).convert("RGBA")
inteiro = caju.crop(caju.getbbox())
CABECA = (120, 28, 236, 108)          # onde fica a cabeça dentro do desenho

def montar(lado, parte, fundo, corpo=False):
    """Quadrado de 'lado' pixels. A cabeça ocupa 'parte' da largura e o corpo sai pela borda (corpo=True mostra o Caju inteiro)."""
    base = Image.new("RGBA", (1024, 1024), fundo)
    fig = inteiro if corpo else caju; x0, y0, x1, y1 = (0, 0) + inteiro.size if corpo else CABECA
    z = 1024 * parte / (x1 - x0)
    grande = fig.resize((fig.width * 8, fig.height * 8), Image.NEAREST).resize((int(fig.width * z), int(fig.height * z)), Image.LANCZOS)
    camada = Image.new("RGBA", base.size); camada.paste(grande, (int(512 - z * (x0 + x1) / 2), int(512 - z * (y0 + y1) / 2)))
    base.alpha_composite(camada); return base.resize((lado, lado), Image.LANCZOS)

def redondo(img):
    m = Image.new("L", (1024, 1024), 0); ImageDraw.Draw(m).ellipse((0, 0, 1023, 1023), fill=255)
    img = img.copy(); img.putalpha(m.resize(img.size, Image.LANCZOS)); return img

for nome, k in {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}.items():
    p = f"{RES}/mipmap-{nome}/"
    montar(int(48 * k), .8, FUNDO).save(p + "ic_launcher.png"); redondo(montar(int(48 * k), .75, FUNDO)).save(p + "ic_launcher_round.png")
    montar(int(108 * k), .5, (0, 0, 0, 0)).save(p + "ic_launcher_foreground.png")
open(f"{RES}/values/ic_launcher_background.xml", "w").write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">#FFC828</color>\n</resources>\n')
for f in glob.glob(f"{RES}/drawable*/splash.png"):
    t = Image.new("RGB", Image.open(f).size, ESCURO); l = min(t.size) // 2; c = montar(l, .9, (0, 0, 0, 0), True); t.paste(c, ((t.width - l) // 2, (t.height - l) // 2), c); t.save(f)
os.makedirs(os.path.join(RAIZ, "loja-google"), exist_ok=True)
montar(512, .8, FUNDO).save(os.path.join(RAIZ, "loja-google/icone-512.png"))
