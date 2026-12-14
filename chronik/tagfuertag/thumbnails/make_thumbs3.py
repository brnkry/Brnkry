# Thumbnails v3, Folge 1 (1. bis 8. September 1939): Hitler-Redefoto (LOC cph.3a49682) + Polens Farben, wenig Text.
# python3 make_thumbs3.py SRC_DIR OUT_DIR   (SRC_DIR: hitler_rede.jpg, quarterback.otf)
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
SRC, OUT = sys.argv[1] + '/', sys.argv[2] + '/'
ANTON = '/home/user/Brnkry/chronik/fonts/Anton.ttf'
W, H = 1920, 1080
BG, PW, PR, WHITE = (13, 14, 17), (238, 236, 230), (206, 22, 45), (246, 246, 242)
def anton(s): return ImageFont.truetype(ANTON, s)
def qb(s): return ImageFont.truetype(SRC + 'quarterback.otf', s)

def photo():
    im = Image.open(SRC + 'hitler_rede.jpg').convert('L')
    # Hakenkreuz auf der Armbinde (unten rechts) weich unkenntlich machen
    x, y, d = 551, 467, 58; box = (x - d, y - d, x + d, y + d); reg = im.crop(box)
    bl = reg.resize((reg.width // 8, reg.height // 8), Image.BILINEAR).resize(reg.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(5))
    m = Image.new('L', reg.size, 0); ImageDraw.Draw(m).ellipse((d - 30, d - 30, d + 30, d + 30), fill=255)
    im.paste(Image.composite(bl, reg, m.filter(ImageFilter.GaussianBlur(7))), box[:2])
    im = im.crop((52, 24, 572, 486))
    s = H / im.height; im = im.resize((int(im.width * s), H), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(3, 90, 2)); im = ImageEnhance.Contrast(im).enhance(1.18)
    return im.convert('RGB')
def fade_right(P, x0, x1):
    a = np.ones((P.height, P.width), np.float32); xs = np.arange(P.width)
    a *= np.clip((x1 - xs) / (x1 - x0), 0, 1)[None, :] ** 1.4
    out = P.convert('RGBA'); out.putalpha(Image.fromarray((a * 255).astype(np.uint8))); return out
def shadowed(can, L, off=(8, 12), blur=14, a=210):
    sh = Image.new('RGBA', can.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, a), (0, 0), L.getchannel('A'))
    can.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)), off); can.alpha_composite(L)
def text(can, xy, s, font, fill, anchor='lm', sh=True):
    L = Image.new('RGBA', can.size, (0, 0, 0, 0)); ImageDraw.Draw(L).text(xy, s, font=font, fill=fill + (255,), anchor=anchor)
    if sh: shadowed(can, L)
    else: can.alpha_composite(L)
def grain(can, k=0.05):
    n = Image.effect_noise((W, H), 30).convert('RGB'); c = can.convert('RGB'); return Image.blend(c, n, k).convert('RGBA')
def save(can, name):
    can.convert('RGB').save(OUT + name + '.jpg', quality=92)
    can.convert('RGB').resize((1280, 720), Image.LANCZOS).save(OUT + name + '_1280.jpg', quality=90); print(name)
def stripes(can, x, w=46, tilt=260):
    """zwei schräge Bänder in Polens Farben (weiß, rot) als Trenner"""
    L = Image.new('RGBA', can.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.polygon([(x, H), (x + tilt, 0), (x + tilt + w, 0), (x + w, H)], fill=PW + (255,))
    d.polygon([(x + w, H), (x + tilt + w, 0), (x + tilt + 2 * w, 0), (x + 2 * w, H)], fill=PR + (255,))
    shadowed(can, L, (10, 0), 18, 180)

P = photo()

# A ★: "DIE WELT AM ABGRUND"
def a():
    can = Image.new('RGBA', (W, H), BG + (255,)); can.alpha_composite(fade_right(P, 1000, 1200), (-20, 0))
    stripes(can, 930, w=40, tilt=220)
    text(can, (1250, 255), '1. SEPTEMBER 1939', qb(54), PW)
    text(can, (1240, 465), 'DIE WELT', anton(170), WHITE)
    text(can, (1240, 670), 'AM', anton(170), WHITE)
    text(can, (1240, 875), 'ABGRUND', anton(170), PR)
    save(grain(can), 'Woche1_A_Welt_am_Abgrund')

# B: "ANGRIFF AUF POLEN", 1. bis 8. September
def b():
    can = Image.new('RGBA', (W, H), BG + (255,)); can.alpha_composite(fade_right(P, 1000, 1200), (-20, 0))
    stripes(can, 930, w=40, tilt=220)
    text(can, (1250, 240), '1. BIS 7. SEPTEMBER 1939', qb(42), PW)
    text(can, (1240, 465), 'ANGRIFF', anton(175), WHITE)
    text(can, (1240, 670), 'AUF', anton(175), WHITE)
    text(can, (1240, 880), 'POLEN', anton(175), PR)
    save(grain(can), 'Woche1_B_Angriff_auf_Polen')

# C: Polens Farben als Fläche rechts (weiß oben, rot unten), Text dazwischen
def c():
    can = Image.new('RGBA', (W, H), BG + (255,))
    L = Image.new('RGBA', can.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.polygon([(1100, 0), (W, 0), (W, H // 2), (1030, H // 2)], fill=PW + (255,))
    d.polygon([(1030, H // 2), (W, H // 2), (W, H), (960, H)], fill=PR + (255,))
    can.alpha_composite(L)
    can.alpha_composite(fade_right(P, 930, 1140), (-40, 0))
    text(can, (1500, 280), '1939', anton(280), (20, 20, 24), anchor='mm', sh=False)
    text(can, (1460, 800), 'POLEN', anton(260), WHITE, anchor='mm')
    save(grain(can, 0.04), 'Woche1_C_Polen_1939')

a(); b(); c()
