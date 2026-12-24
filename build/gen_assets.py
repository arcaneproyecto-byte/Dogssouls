#!/usr/bin/env python3
"""Genera todos los assets pixel-art de Dogssouls (sprites, fondos, barras, SFX)."""
import math, os, shutil, struct, wave, zlib, random
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
os.makedirs(ASSETS, exist_ok=True)

# ---------------------------------------------------------------- paleta
STONE      = (42, 39, 49)
STONE_HI   = (58, 54, 72)
STONE_LO   = (26, 24, 34)
STONE_DARK = (18, 16, 24)
MOSS       = (79, 107, 63)
STEEL      = (125, 132, 148)
STEEL_HI   = (158, 166, 184)
STEEL_LO   = (74, 79, 92)
ARMOR      = (59, 63, 77)
ARMOR_DK   = (35, 37, 47)
EYE        = (255, 59, 48)
GOLD1      = (255, 211, 77)
GOLD2      = (232, 160, 32)
GOLD3      = (138, 90, 16)
DOOR_GLOW1 = (255, 179, 71)
DOOR_GLOW2 = (255, 123, 46)
SLASH1     = (255, 247, 214)
SLASH2     = (255, 211, 77)
BAR_RED    = (179, 34, 34)
BAR_RED_HI = (217, 74, 74)
BAR_BG     = (16, 16, 24)
BAR_BORDER = (0, 0, 0)

def save(img, name):
    img.save(os.path.join(ASSETS, name))
    print("->", name, img.size)

# ---------------------------------------------------------------- perro (hoja del usuario)
src_dog = "/tmp/arena-coding-uploads/image-1.png"
if os.path.exists(src_dog):
    shutil.copy(src_dog, os.path.join(ASSETS, "perro.png"))
    print("-> perro.png (hoja del usuario, 6 frames 64x32)")
else:
    raise SystemExit("no se encontro la hoja del perro")

# ---------------------------------------------------------------- enemigo 32x32
def gen_enemigo():
    W, H = 32, 32
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # casco
    d.rectangle([10, 3, 22, 12], fill=ARMOR)
    d.rectangle([10, 3, 22, 4], fill=ARMOR_DK)
    d.rectangle([9, 7, 23, 9], fill=ARMOR_DK)          # visera
    d.point((10, 2), fill=ARMOR_DK); d.point((22, 2), fill=ARMOR_DK)
    # ojos rojos
    d.rectangle([12, 7, 14, 8], fill=EYE)
    d.rectangle([18, 7, 20, 8], fill=EYE)
    # hombros
    d.rectangle([7, 12, 12, 16], fill=ARMOR_DK)
    d.rectangle([20, 12, 25, 16], fill=ARMOR_DK)
    # torso con coraza
    d.rectangle([10, 12, 22, 24], fill=ARMOR)
    d.rectangle([13, 14, 19, 22], fill=ARMOR_DK)
    d.line([13, 16, 19, 16], fill=STEEL_LO)
    d.line([13, 19, 19, 19], fill=STEEL_LO)
    # capa roja trasera (guiño al perro)
    d.rectangle([8, 13, 10, 25], fill=(140, 40, 36))
    # piernas
    d.rectangle([11, 24, 14, 31], fill=ARMOR_DK)
    d.rectangle([18, 24, 21, 31], fill=ARMOR_DK)
    d.rectangle([10, 30, 15, 31], fill=STEEL_LO)
    d.rectangle([17, 30, 22, 31], fill=STEEL_LO)
    # espada a la derecha
    d.rectangle([25, 6, 27, 22], fill=STEEL)
    d.rectangle([25, 6, 25, 21], fill=STEEL_HI)
    d.rectangle([24, 22, 28, 24], fill=GOLD3)          # guarda
    d.rectangle([25, 24, 27, 28], fill=(90, 60, 30))   # mango
    # brillo helmete
    d.point((11, 4), fill=STEEL_HI); d.point((12, 4), fill=STEEL_HI)
    save(img, "enemigo.png")

# ---------------------------------------------------------------- moneda 4 frames 16x16
def gen_moneda():
    frames = []
    widths = [14, 10, 4, 10]   # giro
    for w in widths:
        img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        cx, cy, r = 8, 8, 7
        rx = max(2, w // 2)
        d.ellipse([cx - rx, cy - r, cx + rx, cy + r], fill=GOLD2, outline=GOLD3)
        d.ellipse([cx - rx + 2, cy - r + 2, cx + rx - 2, cy + r - 2], fill=GOLD1)
        if w >= 10:
            d.rectangle([cx - 1, cy - 4, cx + 1, cy + 4], fill=GOLD3)  # marca central
            d.point((cx - rx + 2, cy - 4), fill=(255, 240, 180))
        frames.append(img)
    sheet = Image.new("RGBA", (16 * 4, 16), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        sheet.paste(f, (i * 16, 0), f)
    save(sheet, "moneda.png")

# ---------------------------------------------------------------- pinchos 32x16
def gen_pinchos():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i in range(4):
        x0 = i * 8
        d.polygon([(x0, 15), (x0 + 4, 1), (x0 + 7, 15)], fill=STEEL)
        d.polygon([(x0 + 3, 15), (x0 + 4, 3), (x0 + 5, 15)], fill=STEEL_HI)
        d.line([(x0, 15), (x0 + 7, 15)], fill=STEEL_LO)
    save(img, "pinchos.png")

# ---------------------------------------------------------------- suelo 32x32
def gen_suelo():
    img = Image.new("RGBA", (32, 32), STONE)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 31, 3], fill=STONE_HI)
    d.rectangle([0, 4, 31, 5], fill=(50, 46, 60))
    # ladrillos
    for y in (8, 16, 24):
        d.line([(0, y), (31, y)], fill=STONE_DARK)
    d.line([(16, 8), (16, 15)], fill=STONE_DARK)
    d.line([(8, 16), (8, 23)], fill=STONE_DARK)
    d.line([(24, 16), (24, 23)], fill=STONE_DARK)
    d.line([(16, 24), (16, 31)], fill=STONE_DARK)
    # musgo puntual arriba
    for x in (3, 11, 21, 28):
        d.point((x, 1), fill=MOSS)
    d.rectangle([0, 30, 31, 31], fill=STONE_DARK)
    save(img, "suelo.png")

# ---------------------------------------------------------------- plataforma 32x16
def gen_plataforma():
    img = Image.new("RGBA", (32, 16), STONE)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 31, 2], fill=STONE_HI)
    d.rectangle([0, 3, 31, 4], fill=(50, 46, 60))
    for x in (5, 17, 27):
        d.point((x, 1), fill=MOSS); d.point((x + 1, 1), fill=MOSS)
    d.line([(10, 8), (10, 14)], fill=STONE_DARK)
    d.line([(22, 7), (22, 13)], fill=STONE_DARK)
    d.rectangle([0, 14, 31, 15], fill=STONE_DARK)
    save(img, "plataforma.png")

# ---------------------------------------------------------------- puerta 48x64
def gen_puerta():
    W, H = 48, 64
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # arco exterior de piedra
    d.rectangle([2, 20, 45, 63], fill=STONE_HI)
    d.rectangle([4, 22, 43, 63], fill=STONE)
    d.pieslice([4, 0, 43, 42], 180, 360, fill=STONE_HI)
    d.pieslice([7, 4, 40, 40], 180, 360, fill=STONE)
    # hueco interior brillante
    d.rectangle([11, 24, 36, 63], fill=DOOR_GLOW2)
    d.pieslice([11, 8, 36, 44], 180, 360, fill=DOOR_GLOW2)
    # degradado del brillo
    for i, y in enumerate(range(24, 64, 4)):
        f = 1 - i / 12
        c = (int(255 * f + 60), int(179 * f + 30), int(71 * f + 20), 255)
        d.rectangle([12, y, 35, y + 3], fill=c)
    d.pieslice([12, 10, 35, 42], 180, 360, fill=(255, 214, 130))
    d.pieslice([15, 13, 32, 39], 180, 360, fill=(255, 240, 200))
    # dintel y pilastras
    d.rectangle([0, 20, 47, 25], fill=STONE_HI)
    d.rectangle([0, 60, 47, 63], fill=STONE_LO)
    d.rectangle([0, 20, 3, 63], fill=STONE_LO)
    d.rectangle([44, 20, 47, 63], fill=STONE_LO)
    # runa central
    d.rectangle([22, 27, 25, 30], fill=(255, 244, 214))
    save(img, "puerta.png")

# ---------------------------------------------------------------- golpe 48x48
def gen_golpe():
    W = 48
    img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # arco de ataque
    d.arc([4, 4, 44, 44], start=-70, end=70, fill=SLASH1, width=5)
    d.arc([8, 8, 40, 40], start=-60, end=60, fill=SLASH2, width=3)
    # destellos
    for ang in (-50, -20, 15, 45):
        a = math.radians(ang)
        cx, cy = 24 + 19 * math.cos(a), 24 + 19 * math.sin(a)
        d.line([(cx, cy), (cx + 5 * math.cos(a), cy + 5 * math.sin(a))], fill=SLASH1, width=2)
    save(img, "golpe.png")

# ---------------------------------------------------------------- barras
def gen_barras():
    bg = Image.new("RGBA", (8, 8), BAR_BORDER)
    bd = ImageDraw.Draw(bg)
    bd.rectangle([1, 1, 6, 6], fill=BAR_BG)
    save(bg, "barra_fondo.png")
    red = Image.new("RGBA", (8, 8), BAR_RED)
    rd = ImageDraw.Draw(red)
    rd.rectangle([0, 0, 7, 1], fill=BAR_RED_HI)
    rd.rectangle([0, 6, 7, 7], fill=(120, 22, 22))
    save(red, "barra_roja.png")

# ---------------------------------------------------------------- mercader 48x48
def gen_mercader():
    W, H = 48, 48
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # capa
    d.polygon([(24, 4), (8, 44), (40, 44)], fill=(47, 42, 61))
    d.polygon([(24, 8), (13, 42), (35, 42)], fill=(36, 32, 48))
    # capucha con sombra
    d.ellipse([14, 2, 34, 22], fill=(47, 42, 61))
    d.ellipse([17, 6, 31, 20], fill=(12, 10, 18))
    # ojos dorados
    d.rectangle([20, 11, 22, 13], fill=GOLD1)
    d.rectangle([26, 11, 28, 13], fill=GOLD1)
    # bolsa de monedas
    d.ellipse([28, 30, 42, 44], fill=GOLD3)
    d.ellipse([30, 32, 40, 42], fill=GOLD2)
    d.rectangle([33, 27, 37, 31], fill=(90, 60, 30))
    d.point((33, 35), fill=GOLD1); d.point((36, 38), fill=GOLD1)
    # mano extendida con moneda
    d.ellipse([6, 26, 16, 36], fill=(58, 52, 74))
    d.ellipse([7, 27, 13, 33], fill=GOLD1)
    save(img, "mercader.png")

# ---------------------------------------------------------------- huesos decoracion
def gen_huesos():
    img = Image.new("RGBA", (24, 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    bone = (222, 216, 199)
    d.line([(3, 8), (20, 5)], fill=bone, width=2)
    for x, y in ((3, 8), (20, 5)):
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=bone)
    d.line([(6, 10), (16, 9)], fill=(190, 184, 168), width=2)
    save(img, "huesos.png")

# ---------------------------------------------------------------- fondos 1280x720
def vgrad(size, top, bot):
    w, h = size
    img = Image.new("RGB", size)
    px = img.load()
    for y in range(h):
        f = y / max(1, h - 1)
        c = tuple(int(top[i] + (bot[i] - top[i]) * f) for i in range(3))
        for x in range(w):
            px[x, y] = c
    return img

def gen_fondos():
    random.seed(7)
    # ---- Fondo 1: Cripta (azul oscuro)
    img = vgrad((1280, 720), (14, 17, 28), (28, 34, 52)).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    # luna tenue
    d.ellipse([980, 60, 1100, 180], fill=(70, 80, 110, 255))
    d.ellipse([995, 72, 1085, 162], fill=(96, 106, 138, 255))
    # columnas lejanas
    for x in range(40, 1280, 170):
        d.rectangle([x, 180, x + 54, 720], fill=(10, 12, 20, 255))
        d.rectangle([x - 8, 170, x + 62, 196], fill=(13, 15, 24, 255))
        d.rectangle([x - 6, 400, x + 60, 424], fill=(13, 15, 24, 255))
    # arcos superiores
    for x in range(40, 1280, 170):
        d.arc([x + 4, 60, x + 50, 180], 180, 360, fill=(16, 18, 30, 255), width=14)
    # niebla baja
    for i, y in enumerate(range(430, 720, 46)):
        d.rectangle([0, y, 1280, y + 46], fill=(40, 50, 74, 46 - i * 6))
    # motas de polvo
    for _ in range(90):
        x, y = random.randrange(1280), random.randrange(720)
        d.point((x, y), fill=(150, 165, 200, 110))
    save(img, "fondo1.png")

    # ---- Fondo 2: Foso (verde pantanoso)
    img = vgrad((1280, 720), (11, 17, 14), (22, 36, 28)).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([140, 70, 280, 210], fill=(54, 74, 60, 255))
    d.ellipse([160, 90, 260, 190], fill=(74, 96, 78, 255))
    # arboles muertos
    for x in range(60, 1280, 210):
        h = random.randrange(160, 300)
        d.line([(x, 640), (x + random.randrange(-20, 20), 640 - h)], fill=(8, 12, 10, 255), width=7)
        bx, by = x, 640 - h + 40
        d.line([(bx, by), (bx - 40, by - 46)], fill=(8, 12, 10, 255), width=5)
        d.line([(bx, by - 30), (bx + 36, by - 70)], fill=(8, 12, 10, 255), width=5)
    # colinas
    d.ellipse([-200, 470, 700, 900], fill=(14, 24, 18, 255))
    d.ellipse([600, 500, 1500, 940], fill=(12, 21, 16, 255))
    # niebla verde
    for i, y in enumerate(range(440, 720, 40)):
        d.rectangle([0, y, 1280, y + 40], fill=(46, 74, 56, 52 - i * 7))
    for _ in range(70):
        x, y = random.randrange(1280), random.randrange(300, 720)
        d.point((x, y), fill=(120, 190, 140, 90))
    save(img, "fondo2.png")

    # ---- Fondo 3: Atalaya (cielo carmesi)
    img = vgrad((1280, 720), (26, 10, 18), (66, 24, 34)).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    # luna enorme rojiza
    d.ellipse([840, 40, 1140, 340], fill=(140, 60, 66, 255))
    d.ellipse([866, 66, 1114, 314], fill=(176, 84, 84, 255))
    d.ellipse([900, 90, 1010, 200], fill=(150, 68, 72, 255))
    # castillo silhouette
    base = 660
    towers = [(60, 240, 130), (180, 320, 90), (300, 200, 140), (470, 300, 100),
              (600, 170, 150), (760, 280, 110), (900, 230, 130), (1060, 310, 100), (1170, 250, 120)]
    for x, top, w in towers:
        d.rectangle([x, top, x + w, base], fill=(16, 8, 14, 255))
        # almenas
        for ax in range(x, x + w, 18):
            d.rectangle([ax, top - 12, ax + 9, top], fill=(16, 8, 14, 255))
    # muralla
    d.rectangle([0, 520, 1280, base], fill=(18, 9, 15, 255))
    for ax in range(0, 1280, 26):
        d.rectangle([ax, 508, ax + 13, 520], fill=(18, 9, 15, 255))
    # ventanas encendidas
    for _ in range(26):
        x = random.randrange(40, 1240); y = random.randrange(360, 640)
        d.rectangle([x, y, x + 6, y + 10], fill=(255, 170, 80, 230))
    # brasas
    for _ in range(110):
        x, y = random.randrange(1280), random.randrange(720)
        d.point((x, y), fill=(255, 140 + random.randrange(80), 60, 130))
    for i, y in enumerate(range(470, 720, 44)):
        d.rectangle([0, y, 1280, y + 44], fill=(70, 26, 36, 44 - i * 6))
    save(img, "fondo3.png")

    # ---- Fondo tienda (interior calido)
    img = vgrad((1280, 720), (24, 16, 12), (44, 30, 20)).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    # estanterias
    for x in (60, 340, 620, 900, 1160):
        d.rectangle([x, 160, x + 90, 640], fill=(30, 20, 14, 255))
        for y in range(190, 640, 80):
            d.rectangle([x, y, x + 90, y + 8], fill=(48, 32, 20, 255))
            for j in range(4):
                bx = x + 8 + j * 21
                col = random.choice([(120, 60, 40), (60, 90, 60), (140, 120, 50), (70, 60, 110)])
                d.rectangle([bx, y - 34, bx + 14, y - 2], fill=col + (255,))
    # velas
    for x in (250, 560, 860, 1120):
        d.rectangle([x, 300, x + 8, 330], fill=(220, 210, 180, 255))
        d.ellipse([x - 3, 286, x + 11, 304], fill=(255, 190, 90, 255))
        d.ellipse([x, 290, x + 6, 300], fill=(255, 240, 190, 255))
    # alfombra
    d.rectangle([0, 620, 1280, 720], fill=(52, 24, 28, 255))
    d.rectangle([0, 636, 1280, 648], fill=(90, 44, 44, 255))
    save(img, "fondo_tienda.png")

# ---------------------------------------------------------------- SFX (wav)
def write_wav(name, samples, rate=22050):
    path = os.path.join(ASSETS, name)
    with wave.open(path, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        w.writeframes(b"".join(struct.pack("<h", max(-32767, min(32767, int(s * 32767)))) for s in samples))
    print("->", name)

def env(i, n, attack=0.01):
    t = i / n
    a = min(1.0, (i / max(1, attack * n)) if t < attack else 1.0)
    return a * (1 - t) ** 1.4

def tone(freq_fn, dur, wave_fn="square", vol=0.5):
    rate = 22050; n = int(dur * rate); out = []
    phase = 0.0
    for i in range(n):
        f = freq_fn(i / n)
        phase += f / rate
        if wave_fn == "square":
            s = 1.0 if (phase % 1.0) < 0.5 else -1.0
        elif wave_fn == "tri":
            p = phase % 1.0
            s = 4 * abs(p - 0.5) - 1
        else:
            s = math.sin(2 * math.pi * phase)
        out.append(s * vol * env(i, n))
    return out

def sfx_coin():
    return [a + b for a, b in zip(
        tone(lambda t: 988, 0.09, "square", 0.32),
        tone(lambda t: 1319, 0.09, "square", 0.3))] + tone(lambda t: 1760, 0.16, "square", 0.3)

def sfx_hurt():
    return tone(lambda t: 300 - 180 * t, 0.28, "square", 0.4)

def sfx_jump():
    return tone(lambda t: 320 + 380 * t, 0.18, "tri", 0.4)

def sfx_slash():
    rate = 22050; n = int(0.14 * rate); out = []
    random.seed(3)
    prev = 0.0
    for i in range(n):
        white = random.uniform(-1, 1)
        prev = prev * 0.55 + white * 0.45           # ruido filtrado
        sweep = 0.4 + 0.6 * (i / n)
        out.append(prev * sweep * env(i, n) * 0.55)
    return out

def sfx_buy():
    seq = [(659, 0.08), (880, 0.08), (1175, 0.16)]
    out = []
    for f, d in seq:
        out += tone(lambda t, f=f: f, d, "tri", 0.42)
    return out

def sfx_death():
    return tone(lambda t: 420 * (1 - 0.85 * t), 0.9, "tri", 0.45) + \
           tone(lambda t: 110, 0.5, "square", 0.25)

def sfx_door():
    seq = [(523, 0.1), (659, 0.1), (784, 0.1), (1047, 0.28)]
    out = []
    for f, d in seq:
        out += tone(lambda t, f=f: f, d, "square", 0.3)
    return out

def sfx_step_pit():
    return tone(lambda t: 180 - 120 * t, 0.3, "square", 0.4)

if __name__ == "__main__":
    gen_enemigo()
    gen_moneda()
    gen_pinchos()
    gen_suelo()
    gen_plataforma()
    gen_puerta()
    gen_golpe()
    gen_barras()
    gen_mercader()
    gen_huesos()
    gen_fondos()
    write_wav("moneda.wav", sfx_coin())
    write_wav("dano.wav", sfx_hurt())
    write_wav("salto.wav", sfx_jump())
    write_wav("golpe.wav", sfx_slash())
    write_wav("compra.wav", sfx_buy())
    write_wav("muerte.wav", sfx_death())
    write_wav("puerta.wav", sfx_door())
    write_wav("precipicio.wav", sfx_step_pit())
    print("Assets listos en", ASSETS)