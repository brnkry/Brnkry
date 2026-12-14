# Thumbnail v4, Folge 1: Hitler-Redefoto (LOC cph.3a49682) links, Panzer beim Übergang über die Zora,
# Polen 1939 (LOC cph.3b45301) rechts, unscharf; Polens Farben als Trennstreifen.
# python3 make_thumbs4.py SRC_DIR OUT_DIR   (SRC_DIR: hitler_rede.jpg, panzer_zora.jpg, quarterback.otf)
import sys
sys.argv += []  # SRC/OUT werden von make_thumbs3 gelesen
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import importlib.util
spec = importlib.util.spec_from_file_location('t3', __file__.replace('make_thumbs4', 'make_thumbs3'))
src = open(spec.origin).read().split('\na(); b(); c()')[0]
exec(src)  # Hilfsfunktionen und P (Hitler-Foto) aus v3

def tank(w):
    im = Image.open(SRC + 'panzer_zora.jpg').convert('L').crop(TC)
    s = w / im.width; im = im.resize((w, int(im.height * s)), Image.LANCZOS)
    im = im.filter(ImageFilter.GaussianBlur(BLUR)); im = ImageEnhance.Contrast(im).enhance(1.15)
    im = ImageEnhance.Brightness(im).enhance(0.72)
    return im.convert('RGB')

TC = (0, 30, 640, 440); BLUR = 1.6; TW, TY = 1180, 150
def b2(name):
    can = Image.new('RGBA', (W, H), BG + (255,))
    T = tank(TW); th = T.height
    g = np.zeros((th, TW), np.float32); ys = np.arange(th)[:, None]
    g += np.clip((ys) / 160, 0, 1)                       # oberer Rand weich ins Dunkle
    a = np.clip(g, 0, 1) * np.clip((th - ys) / 120, 0, 1) ** 0.5
    T = T.convert('RGBA'); T.putalpha(Image.fromarray((a * 255).astype(np.uint8)))
    can.alpha_composite(T, (W - TW, TY))
    L = Image.new('RGBA', (W, H), BG + (0,)); yy = np.arange(H)[:, None] * np.ones((1, W))
    L.putalpha(Image.fromarray((np.clip((yy - 760) / 320, 0, 1) * 150).astype(np.uint8))); can.alpha_composite(L)
    # Hitler links: über dem Panzerfoto ausblenden
    M = Image.new('RGBA', (W, H), BG + (255,)); M.alpha_composite(fade_right(P, 1000, 1200), (-20, 0))
    a = np.zeros((H, W), np.uint8); xs = np.arange(W)[None, :]; yy = np.arange(H)[:, None]
    edge = 930 + 40 + (H - yy) * 220 / H   # links vom Streifen
    a[(xs < edge + 2)] = 255
    M.putalpha(Image.fromarray(a)); can.alpha_composite(M)
    stripes(can, 930, w=40, tilt=220)
    text(can, (W - 70, 105), 'DIE ERSTE WOCHE', qb(54), PW, anchor='rm')
    text(can, (W - 70, 175), 'DES ZWEITEN WELTKRIEGS', qb(54), PW, anchor='rm')
    text(can, (70, 950), 'ANGRIFF', anton(190), WHITE, anchor='lm')
    fa = anton(190); xp = W - 70 - ImageDraw.Draw(can).textlength('POLEN', font=fa)
    text(can, (W - 70, 950), 'POLEN', fa, PR, anchor='rm')
    text(can, (xp - 40, 950), 'AUF', fa, WHITE, anchor='rm')
    save(grain(can), name)

b2('Woche1_B_Angriff_auf_Polen')
