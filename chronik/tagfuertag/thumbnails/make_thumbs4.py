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
TITLE_FONTS = {}   # Titel in Quarterback (wie die Serienkennung)
# Sprachen: Titel links (weiß), rechts (rot, zwei Wörter), Serienkennung (erste Zeile kursiv, wechselt pro Woche)
ORD = {'de': ['ERSTE', 'ZWEITE', 'DRITTE', 'VIERTE', 'FÜNFTE', 'SECHSTE', 'SIEBTE', 'ACHTE', 'NEUNTE', 'ZEHNTE'],
       'en': ['FIRST', 'SECOND', 'THIRD', 'FOURTH', 'FIFTH', 'SIXTH', 'SEVENTH', 'EIGHTH', 'NINTH', 'TENTH'],
       'es': ['PRIMERA', 'SEGUNDA', 'TERCERA', 'CUARTA', 'QUINTA', 'SEXTA', 'SÉPTIMA', 'OCTAVA', 'NOVENA', 'DÉCIMA'],
       'pt': ['PRIMEIRA', 'SEGUNDA', 'TERCEIRA', 'QUARTA', 'QUINTA', 'SEXTA', 'SÉTIMA', 'OITAVA', 'NONA', 'DÉCIMA']}
def tag_lines(lang, n):
    o = ORD[lang][n - 1]
    return {'de': ['DIE ' + o + ' WOCHE', 'DES ZWEITEN', 'WELTKRIEGS'],
            'en': ['THE ' + o + ' WEEK', 'OF WORLD', 'WAR II'],
            'es': ['LA ' + o + ' SEMANA', 'DE LA SEGUNDA', 'GUERRA MUNDIAL'],
            'pt': ['A ' + o + ' SEMANA', 'DA SEGUNDA', 'GUERRA MUNDIAL']}[lang]
TITLES = {'de': ('ANGRIFF', 'AUF', 'POLEN'), 'en': ('ATTACK', 'ON', 'POLAND'),
          'es': ('ATAQUE', 'A', 'POLONIA'), 'pt': ('ATAQUE', 'À', 'POLÔNIA')}

def series_tag(can, lines, x, anchor='rm', y0=95, step=92, maxw=690):
    """Serienkennung (Quarterback), in jeder Folge gleich; nur die erste Zeile ist kursiv und wechselt"""
    n = 82
    while max(qb(n).getlength(t) for t in lines) > maxw: n -= 2
    f = qb(n); step = step * n / 82
    L = Image.new('RGBA', can.size, (0, 0, 0, 0))
    text(L, (x, y0), lines[0], f, PW, anchor=anchor)
    k = 0.2   # Schrägstellung um die Zeilenmitte
    L = L.transform(L.size, Image.AFFINE, (1, k, -k * y0, 0, 1, 0), Image.BICUBIC)
    can.alpha_composite(L)
    for i, t in enumerate(lines[1:]):
        text(can, (x, y0 + (i + 1) * step), t, f, PW, anchor=anchor)

def backdrop(can, box, a=225, blur=42):
    """weiche Abdunklung hinter einem Schriftzug"""
    L = Image.new('L', can.size, 0); x0, y0, x1, y1 = box
    ImageDraw.Draw(L).rounded_rectangle(box, radius=60, fill=a)
    sh = Image.new('RGBA', can.size, (5, 5, 7, 0)); sh.putalpha(L.filter(ImageFilter.GaussianBlur(blur)))
    can.alpha_composite(sh)

def fit(path, words, maxw, cap, tr=6):
    n = cap
    while n > 60:
        f = ImageFont.truetype(path, n)
        if all(f.getlength(w) + tr * (len(w) - 1) <= mw for w, mw in zip(words, maxw)): return f
        n -= 4
    return ImageFont.truetype(path, n)

SX = 850
def b2(name, tf='quarterback', week=1, tr=2, lang='de'):
    t1, t2, t3 = TITLES[lang]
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
    series_tag(can, tag_lines(lang, week), W - 60)
    fp = SRC + 'quarterback.otf' if tf == 'quarterback' else FD + TITLE_FONTS[tf]
    fa = fit(fp, [t1, t2 + ' ' + t3], [760, 860], 260, tr)
    wa = ImageDraw.Draw(can).textlength(t1, font=fa) + (len(t1) - 1) * tr
    bb = ImageDraw.Draw(can).textbbox((0, 1000), t1, font=fa, anchor='ls')
    backdrop(can, (SX - 100 - wa, bb[1] - 40, SX - 20, bb[3] + 30))
    ctext(can, (SX - 60, 1000), t1, fa, IV1, IV2, anchor='rs', track=tr)
    xa = SX + 165
    ctext(can, (xa, 1000), t2, fa, R1, R2, anchor='ls', track=tr)
    xp = xa + ImageDraw.Draw(can).textlength(t2, font=fa) + (len(t2) - 1) * tr + 40
    ctext(can, (xp, 1000), t3, fa, R1, R2, anchor='ls', track=tr)
    save(grain(can), name)

def v916(name, lang='de', week=1, tr=2):
    """Hochformat 1080x1920: oben Hitler, gerissener Streifen quer, unten Panzer"""
    global W, H
    W0, H0 = W, H
    t1, t2, t3 = TITLES[lang]
    # Streifen auf Querformat zeichnen und drehen
    S = Image.new('RGBA', (W0, H0), (0, 0, 0, 0)); cine_stripes(S, 860, 220)
    S = S.rotate(90, expand=True).crop((0, 0, 1080, 1920))   # 1080x1920, Band quer bei y ~ 750..1060
    sa = np.array(S.getchannel('A')); top = np.array([np.argmax(sa[:, x] > 200) for x in range(1080)])
    bot = np.array([sa.shape[0] - 1 - np.argmax(sa[::-1, x] > 200) for x in range(1080)])
    dy = 200; S2 = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); S2.alpha_composite(S, (0, dy)); top = top + dy; bot = bot + dy
    W, H = 1080, 1920
    can = Image.new('RGBA', (W, H), BG + (255,))
    T = tank(1560).convert('RGBA'); ty = 1000
    th = T.height; ys = np.arange(th)[:, None]
    a = np.clip(ys / 120, 0, 1) * np.ones((1, T.width))
    T.putalpha(Image.fromarray((a * 255).astype(np.uint8))); can.alpha_composite(T, (-330, ty))
    D = Image.new('RGBA', (W, H), BG + (0,)); yy = np.arange(H)[:, None] * np.ones((1, W))
    D.putalpha(Image.fromarray((np.clip((yy - 1560) / 360, 0, 1) * 200).astype(np.uint8))); can.alpha_composite(D)
    s = 1020 / P.height; HP = P.resize((int(P.width * s), 1020), Image.LANCZOS).convert('RGBA')
    hy = 280; M = Image.new('RGBA', (W, H), BG + (255,)); M.alpha_composite(HP, (-70, hy))
    fa_top = (np.clip((np.arange(H) - hy) / 280, 0, 1) ** 1.3)[:, None] * np.ones((1, W))   # oben weich aus dem Dunkel
    m = (np.arange(H)[:, None] < (top[None, :] + 6)).astype(np.float32)
    g2 = np.ones((H, W), np.float32); g2[:hy] = 0
    M.putalpha(Image.fromarray((np.maximum(m * fa_top, 0) * 255).astype(np.uint8)))
    base = Image.new('RGBA', (W, H), BG + (255,)); base.alpha_composite(can)
    can = Image.new('RGBA', (W, H), BG + (255,)); can.alpha_composite(base)
    # Hitler nur oberhalb des Streifens
    Hm = Image.new('RGBA', (W, H), BG + (0,)); Hm.alpha_composite(M)
    can.alpha_composite(Hm)
    D2 = Image.new('RGBA', (W, H), BG + (0,))
    D2.putalpha(Image.fromarray((np.clip((yy - 700) / 300, 0, 1) * m * 150).astype(np.uint8))); can.alpha_composite(D2)
    can.alpha_composite(S2)
    series_tag(can, tag_lines(lang, week), W // 2, anchor='mm', y0=90, step=86, maxw=960)
    IV1, IV2 = (246, 240, 226), (196, 186, 166); R1, R2 = (214, 34, 48), (150, 12, 26)
    fp = SRC + 'quarterback.otf'
    fa = fit(fp, [t1, t2 + ' ' + t3], [960, 980], 230, tr)
    # Schrift parallel zum Streifen: ANGRIFF auf der roten Kante, AUF POLEN unter der weißen Kante
    ang = np.degrees(np.arctan2(float(top[900] - top[180]), 720.0))
    def slanted(txt, fnt, c1, c2, y, anchor, bd=False):
        L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cx, cy = W // 2, H // 2
        if bd:
            bb = ImageDraw.Draw(L).textbbox((cx, cy), txt, font=fnt, anchor=anchor)
            backdrop(L, (bb[0] - 50, bb[1] - 40, bb[2] + 50, bb[3] + 30))
        ctext(L, (cx, cy), txt, fnt, c1, c2, anchor=anchor, track=tr)
        L = L.rotate(-ang, center=(cx, cy), resample=Image.BICUBIC)
        can.alpha_composite(L, (0, int(y - cy)))
    slanted(t1, fa, IV1, IV2, int(top[540]) - 28, 'ms', bd=True)
    slanted(t2 + ' ' + t3, fa, R1, R2, int(bot[540]) + 34, 'mt', bd=True)
    n = Image.effect_noise((W, H), 30).convert('RGB'); out = Image.blend(can.convert('RGB'), n, 0.05)
    out.save(OUT + name + '.jpg', quality=92); print(name)
    W, H = W0, H0

b2('Woche1_Angriff_auf_Polen', week=1, lang='de')
b2('Woche1_EN_Attack_on_Poland', week=1, lang='en')
b2('Woche1_ES_Ataque_a_Polonia', week=1, lang='es')
b2('Woche1_PT_Ataque_a_Polonia', week=1, lang='pt')
v916('Woche1_Angriff_auf_Polen_9x16', 'de')
