# Thumbnail v8, Folge 1: Rydz-Śmigły links (gespiegelt), Hitler rechts (blickt im Original nach links), sie sehen sich an;
# Borans kolorierte Freisteller (PNG mit Alpha), Hintergrund: Panzer beim Übergang über die Zora 1939 (LOC), unscharf.
# python3 make_thumbs8.py SRC_DIR OUT_DIR   (SRC_DIR: hitler_cut.png, rydz_cut.png, panzer_zora.jpg, hitler_rede.jpg, quarterback.otf)
import sys
src = open(__file__.replace('make_thumbs8', 'make_thumbs4')).read().split("\nb2('Woche1_Angriff_auf_Polen'")[0]
__file__ = __file__.replace('make_thumbs8', 'make_thumbs4')
exec(src)
from PIL import ImageOps

def person(path, s, mirror=True):
    im = Image.open(SRC + path).convert('RGBA')
    if mirror: im = ImageOps.mirror(im)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    rgb = ImageEnhance.Contrast(im.convert('RGB')).enhance(1.05); rgb.putalpha(im.getchannel('A')); return rgb

def background():
    im = Image.open(SRC + 'panzer_zora.jpg').convert('L')
    s = max(W / im.width, H / im.height); im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x0 = (im.width - W) // 2; y0 = (im.height - H) // 2; im = im.crop((x0, y0, x0 + W, y0 + H))
    im = im.filter(ImageFilter.GaussianBlur(4)); a = np.asarray(im).astype(np.float32) / 255
    ys = np.arange(H)[:, None] / H; xs = np.arange(W)[None, :] / W
    vig = 1 - 0.75 * (((xs - 0.5) / 0.6) ** 2 + ((ys - 0.45) / 0.7) ** 2).clip(0, 1)
    a = a * 0.42 * vig
    tint = np.array([1.0, 0.96, 0.9], np.float32)   # leicht warmes Archivgrau
    rgb = (a[..., None] * 255 * tint + np.array(BG, np.float32) * (1 - a[..., None])).clip(0, 255)
    return Image.fromarray(rgb.astype(np.uint8)).convert('RGBA')

def shadow_under(can, im, at, blur=24, a=200):
    sh = Image.new('RGBA', can.size, (0, 0, 0, 0)); m = Image.new('L', can.size, 0); m.paste(im.getchannel('A'), at)
    sh.putalpha(m.point(lambda v: v * a // 255)); can.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)), (14, 6))

def v8(name, t1='WAS GESCHAH', t23=('AM ERSTEN', 'TAG?'), tr=-3, lang='de', joined=False, white=False):
    can = background()
    SX = 860
    # Rydz links, gespiegelt: Originalgesicht bei (749, 749), Mützenoberkante y 12 in 1728x2304
    # Hitler etwas größer als Rydz; Oberkante Haar (Hitler, Original y ~80, gemessen) = Oberkante Mütze (Rydz, Original y 6)
    TOP, K, HDOWN = 255, 0.85, 15   # beide gemeinsam verkleinert (K), Hitler minimal tiefer (HDOWN), Platz für die Serienkennung oben rechts
    RS = 0.52 * K; R = person('rydz_cut.png', RS); rx = 360 - int((1728 - 749) * RS); ry = TOP - int(6 * RS)
    HS = 0.66 * K; Hh = person('hitler_cut.png', HS, mirror=False); hx = 1320 - int(1198 * HS); hy = TOP + HDOWN - int(80 * HS)
    shadow_under(can, R, (rx, ry)); can.alpha_composite(R, (rx, ry))
    cine_stripes(can, SX, 220)
    shadow_under(can, Hh, (hx, hy)); can.alpha_composite(Hh, (hx, hy))
    # untere Abdunklung für den Titel
    D = Image.new('RGBA', (W, H), BG + (0,)); yy = np.arange(H)[:, None] * np.ones((1, W))
    D.putalpha(Image.fromarray((np.clip((yy - 760) / 300, 0, 1) * 170).astype(np.uint8))); can.alpha_composite(D)
    series_tag(can, tag_lines(lang, 1), W - 60, anchor='rm', y0=70, step=66, maxw=560)
    IV1, IV2 = (246, 240, 226), (196, 186, 166); R1, R2 = (214, 34, 48), (150, 12, 26)
    t2, t3 = t23; fp = SRC + 'quarterback.otf'
    if not joined:
        fa = fit(fp, [t1, t2 + ' ' + t3], [790, 880], 320, tr)
        wa = ImageDraw.Draw(can).textlength(t1, font=fa) + (len(t1) - 1) * tr
        bb = ImageDraw.Draw(can).textbbox((0, 1000), t1, font=fa, anchor='ls')
        backdrop(can, (SX - 100 - wa, bb[1] - 40, SX - 20, bb[3] + 30))
        ctext(can, (SX - 46, 1000), t1, fa, IV1, IV2, anchor='rs', track=tr)
        xa = SX + 150
        ctext(can, (xa, 1000), t2, fa, R1, R2, anchor='ls', track=tr)
        xp = xa + ImageDraw.Draw(can).textlength(t2, font=fa) + (len(t2) - 1) * tr + 30
        ctext(can, (xp, 1000), t3, fa, R1, R2, anchor='ls', track=tr)
    else:
        # ein durchgehender Satz, mittig unten; white=True: alles weiß, sonst Frageteil rot
        first, second = t1 + ' ', t2 + ' ' + t3
        def wid(t, f): return ImageDraw.Draw(can).textlength(t, font=f) + (len(t) - 1) * tr
        n = 260
        while wid(first + second, ImageFont.truetype(fp, n)) > W - 140: n -= 4
        fa = ImageFont.truetype(fp, n); w1 = wid(first, fa); wt = wid(first + second, fa)
        x0 = (W - wt) / 2; base = 1010
        bb = ImageDraw.Draw(can).textbbox((x0, base), first + second, font=fa, anchor='ls')
        backdrop(can, (x0 - 60, bb[1] - 40, x0 + wt + 60, bb[3] + 30))
        ctext(can, (x0, base), first.strip(), fa, IV1, IV2, anchor='ls', track=tr)
        c1, c2 = (IV1, IV2) if white else (R1, R2)
        ctext(can, (x0 + w1 + tr, base), second, fa, c1, c2, anchor='ls', track=tr)
    save(grain(can, 0.04), name)

v8('Woche1_Rydz_Hitler_Was_geschah')
v8('Woche1_Rydz_Hitler_Satz_weiss', joined=True, white=True)
v8('Woche1_Rydz_Hitler_Satz_weiss_rot', joined=True, white=False)
