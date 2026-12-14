# Thumbnail v4, Folge 1: Hitler-Redefoto (LOC cph.3a49682) links, Panzer beim Übergang über die Zora,
# Polen 1939 (LOC cph.3b45301) rechts, unscharf; Polens Farben als Trennstreifen.
# python3 make_thumbs4.py SRC_DIR OUT_DIR   (SRC_DIR: hitler_rede.jpg, panzer_zora.jpg, quarterback.otf)
import sys
sys.argv += []  # SRC/OUT werden von make_thumbs3 gelesen
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont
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

TC = (0, 30, 640, 440); BLUR = 1.6; TW, TY = 1180, 210
def cine_stripes(can, x0, tilt, ww=42, wr=42, gap=10, seed=7):
    """filmischer Trenner: gerissene Kanten, Textur, gedämpftes Elfenbein und tiefes Rot mit Glühen"""
    rng = np.random.default_rng(seed)
    def wob(amp, sm):
        n = rng.standard_normal(H + 200); k = np.exp(-np.linspace(-3, 3, sm) ** 2); k /= k.sum()
        n = np.convolve(n, k, 'same')[100:100 + H]; return n / (np.abs(n).max() + 1e-6) * amp
    ys = np.arange(H)[:, None]; xs = np.arange(W)[None, :]
    c = x0 + (H - ys) * tilt / H
    def band(l, r):
        L = c + l + (wob(5, 61) + wob(2.5, 9) + rng.uniform(-1.2, 1.2, H))[:, None]
        R = c + r + (wob(5, 61) + wob(2.5, 9) + rng.uniform(-1.2, 1.2, H))[:, None]
        m = np.clip(xs - L + 0.5, 0, 1) * np.clip(R - xs + 0.5, 0, 1); return m.astype(np.float32)
    mw = band(0, ww); mr = band(ww + gap, ww + gap + wr)
    tex = np.array(Image.effect_noise((W, H), 60).filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255
    streak = np.array(Image.effect_noise((W // 8, H), 80).resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2)), np.float32) / 255
    light = (0.78 + 0.32 * np.exp(-((ys - 430) / 420) ** 2)).astype(np.float32)   # Licht in der Mitte, Enden dunkler
    t = (0.82 + 0.22 * tex * 0.5 + 0.18 * streak)[..., None] * light[..., None]
    col_w = np.array([226, 218, 200], np.float32); col_r = np.array([158, 14, 30], np.float32)
    rgb = np.zeros((H, W, 3), np.float32)
    rgb += mw[..., None] * col_w * t; rgb += mr[..., None] * col_r * t * 1.08
    a = np.clip(mw + mr, 0, 1)
    # rotes Glühen
    G = Image.fromarray((mr * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(26))
    g = np.array(G, np.float32) / 255 * 0.55
    glow = Image.new('RGBA', (W, H), (190, 20, 35, 0)); glow.putalpha(Image.fromarray((g * 255).astype(np.uint8)))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.putalpha(Image.fromarray((a * 200).astype(np.uint8)))
    can.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)), (12, 0))
    can.alpha_composite(glow)
    out = np.dstack([np.clip(rgb / np.maximum(a, 1e-3)[..., None], 0, 255), a * 255]).astype(np.uint8)
    can.alpha_composite(Image.fromarray(out, 'RGBA'))

BEBAS = '/home/user/Brnkry/chronik/fonts/BebasNeue.ttf'
def bebas(n): return ImageFont.truetype(BEBAS, n)
def ctext(can, xy, s, font, top, bot, anchor='ls', track=0):
    """Filmtitel: Verlauf von oben nach unten, weicher Schatten, leichtes Glühen"""
    L = Image.new('L', can.size, 0); d = ImageDraw.Draw(L)
    wid = sum(d.textlength(c, font=font) for c in s) + track * (len(s) - 1)
    x, y = xy
    if anchor[0] == 'r': x -= wid
    elif anchor[0] == 'm': x -= wid / 2
    for c in s:
        d.text((x, y), c, font=font, fill=255, anchor='l' + anchor[1]); x += d.textlength(c, font=font) + track
    bb = L.getbbox(); m = np.array(L, np.float32) / 255
    t = np.clip((np.arange(H)[:, None] - bb[1]) / max(1, bb[3] - bb[1]), 0, 1)
    rgb = np.array(top, np.float32) * (1 - t)[..., None] + np.array(bot, np.float32) * t[..., None]
    rgb = np.broadcast_to(rgb, (H, W, 3))
    sh = Image.new('RGBA', can.size, (0, 0, 0, 0)); sh.putalpha(Image.fromarray((m * 230).astype(np.uint8)))
    can.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)), (6, 10))
    gl = Image.new('RGBA', can.size, tuple(int(v) for v in top) + (0,)); gl.putalpha(Image.fromarray((m * 70).astype(np.uint8)))
    can.alpha_composite(gl.filter(ImageFilter.GaussianBlur(22)))
    can.alpha_composite(Image.fromarray(np.dstack([rgb, m * 255]).astype(np.uint8), 'RGBA'))

FD = '/home/user/Brnkry/chronik/fonts/'
TITLE_FONTS = {'oswald': 'Oswald700.ttf', 'bigshoulders': 'BigSh800.ttf', 'saira': 'SairaXC800.ttf', 'bebas': 'BebasNeue.ttf'}
WOCHE = ['ERSTE', 'ZWEITE', 'DRITTE', 'VIERTE', 'FÜNFTE', 'SECHSTE', 'SIEBTE', 'ACHTE', 'NEUNTE', 'ZEHNTE']

def series_tag(can, n):
    """Serienkennung oben rechts, in jeder Folge gleich, nur die Wochenzahl wechselt"""
    f1 = ImageFont.truetype(FD + 'BarlowC800i.ttf', 108); f2 = ImageFont.truetype(FD + 'BarlowC600i.ttf', 50)
    l1 = 'DIE ' + WOCHE[n - 1] + ' WOCHE'; l2 = 'DES ZWEITEN WELTKRIEGS'
    xr = W - 60
    ctext(can, (xr, 140), l1, f1, (246, 240, 226), (214, 206, 188), anchor='rs', track=2)
    w1 = ImageDraw.Draw(can).textlength(l1, font=f1) + 2 * (len(l1) - 1)
    d = ImageDraw.Draw(can); y = 168
    d.polygon([(xr - w1 + 14, y), (xr, y), (xr - 4, y + 7), (xr - w1 + 10, y + 7)], fill=(206, 22, 45, 255))
    ctext(can, (xr, 236), l2, f2, (226, 220, 206), (190, 182, 164), anchor='rs', track=7)

def backdrop(can, box, a=225, blur=42):
    """weiche Abdunklung hinter einem Schriftzug"""
    L = Image.new('L', can.size, 0); x0, y0, x1, y1 = box
    ImageDraw.Draw(L).rounded_rectangle(box, radius=60, fill=a)
    sh = Image.new('RGBA', can.size, (5, 5, 7, 0)); sh.putalpha(L.filter(ImageFilter.GaussianBlur(blur)))
    can.alpha_composite(sh)

def fit(path, words, maxw, cap):
    n = cap
    while n > 60:
        f = ImageFont.truetype(path, n)
        if all(f.getlength(w) + 6 * (len(w) - 1) <= mw for w, mw in zip(words, maxw)): return f
        n -= 4
    return ImageFont.truetype(path, n)

SX = 850
def b2(name, tf='bebas', week=1):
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
    edge = SX + 40 + (H - yy) * 220 / H   # links vom Streifen
    a[(xs < edge + 2)] = 255
    M.putalpha(Image.fromarray(a)); can.alpha_composite(M)
    D = Image.new('RGBA', (W, H), BG + (0,)); yy2 = np.arange(H)[:, None] * np.ones((1, W))
    D.putalpha(Image.fromarray((np.clip((yy2 - 780) / 300, 0, 1) * 140).astype(np.uint8))); can.alpha_composite(D)
    cine_stripes(can, SX, 220)
    IV1, IV2 = (246, 240, 226), (196, 186, 166); R1, R2 = (214, 34, 48), (150, 12, 26)
    series_tag(can, week)
    fa = fit(FD + TITLE_FONTS[tf], ['ANGRIFF', 'AUF POLEN'], [740, 780], 250)
    wa = ImageDraw.Draw(can).textlength('ANGRIFF', font=fa) + 36
    bb = ImageDraw.Draw(can).textbbox((0, 1000), 'ANGRIFF', font=fa, anchor='ls')
    backdrop(can, (SX - 100 - wa, bb[1] - 40, SX - 20, bb[3] + 30))
    ctext(can, (SX - 60, 1000), 'ANGRIFF', fa, IV1, IV2, anchor='rs', track=6)
    xa = SX + 180
    ctext(can, (xa, 1000), 'AUF', fa, R1, R2, anchor='ls', track=6)
    xp = xa + ImageDraw.Draw(can).textlength('AUF', font=fa) + 12 + 40
    ctext(can, (xp, 1000), 'POLEN', fa, R1, R2, anchor='ls', track=6)
    save(grain(can), name)

if len(sys.argv) > 3:   # Schriftvarianten zum Vergleich
    for k in TITLE_FONTS: b2('var_' + k, k)
else:
    b2('Woche1_B_Angriff_auf_Polen', 'oswald')
