# Panther 16:9 covers (1280x720) in the channel layout (Anton, white / yellow lines, yellow plate with red rule, CDM logo),
# plus one cover in Boran's reference style: huge yellow PANTHER behind the gun barrel of a cut-out tank.
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
W, H = 1280, 720
E = '/tmp/claude-0/-home-user-Brnkry/20fcd4ae-a45e-586b-9e5a-d5e860e017bc/scratchpad/panther/'
K = os.path.dirname(os.path.abspath(__file__)) + '/'
O = os.path.dirname(K[:-1]) + '/thumbnails/'; os.makedirs(O, exist_ok=True)
FD = '/tmp/claude-0/fonts/'; anton = lambda z: ImageFont.truetype(FD + 'Anton.ttf', z)
YEL, RED, WHITE, DARK = (244, 196, 22), (200, 22, 26), (246, 244, 238), (14, 14, 16)
def cover(im, w, h, fx=.5, fy=.5, zoom=1.0):
    s = max(w / im.width, h / im.height) * zoom; im = im.resize((int(im.width * s + 1), int(im.height * s + 1)), Image.LANCZOS)
    x = int((im.width - w) * fx); y = int((im.height - h) * fy); return im.crop((x, y, x + w, y + h))
def tone(im): return ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.0)).enhance(1.1)
def st(c, xy, s, f, col, anchor='la'):
    T = Image.new('RGBA', c.size, (0, 0, 0, 0)); ImageDraw.Draw(T).text(xy, s, font=f, fill=col + (255,), anchor=anchor)
    S = Image.new('RGBA', c.size, (0, 0, 0, 0)); S.paste((0, 0, 0, 245), (0, 0), T.getchannel('A')); c.alpha_composite(S.filter(ImageFilter.GaussianBlur(10)), (4, 6)); c.alpha_composite(T)
    return ImageDraw.Draw(T).textbbox(xy, s, font=f, anchor=anchor)
def plate(c, xy, s, f, anchor='la'):
    d = ImageDraw.Draw(c); b = d.textbbox(xy, s, font=f, anchor=anchor); px, py = 16, 8
    sh = Image.new('RGBA', c.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((b[0] - px + 6, b[1] - py + 8, b[2] + px + 6, b[3] + py + 8), fill=(0, 0, 0, 190)); c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(c); d.rectangle((b[0] - px, b[1] - py, b[2] + px, b[3] + py), fill=YEL); d.text(xy, s, font=f, fill=DARK, anchor=anchor)
    d.rectangle((b[0] - px, b[3] + py + 10, b[0] - px + 120, b[3] + py + 18), fill=RED)
def logo(c, B='DM', x0=1144, y0=30):
    d = ImageDraw.Draw(c); fl = anton(44)
    d.rounded_rectangle((x0 - 12, y0 - 8, x0 + 120, y0 + 58), 6, fill=(8, 9, 11, 210)); d.text((x0, y0 + 25), 'C', font=fl, fill=WHITE, anchor='lm')
    bb = d.textbbox((x0 + 34, y0 + 25), B, font=fl, anchor='lm'); d.rectangle((bb[0] - 4, bb[1] - 4, bb[2] + 4, bb[3] + 4), fill=YEL); d.text((x0 + 34, y0 + 25), B, font=fl, fill=DARK, anchor='lm')
def shade(c, side='left', start=0.3, end=0.75, amax=225):
    x = np.arange(W)[None, :] / W
    a = np.clip((end - x) / (end - start), 0, 1) if side == 'left' else np.clip((x - start) / (end - start), 0, 1)
    if side == 'bottom': a = np.clip((np.arange(H)[:, None] / H - start) / (end - start), 0, 1).repeat(W, 1)
    else: a = a.repeat(H, 0)
    g = Image.new('RGBA', (W, H), (6, 7, 9, 0)); g.putalpha(Image.fromarray((a * amax).astype(np.uint8))); c.alpha_composite(g)
def fit(lines, size, maxw):
    f = anton(size)
    while max(f.getlength(s) for s in lines) > maxw: f = anton(f.size - 2)
    return f
def img(n): return Image.open(E + 'img/%02d.jpg' % n).convert('RGB')
def save(c, name): c.convert('RGB').save(O + name, quality=94); print(name)

import math
def arrow(c, a, ctl, b, col=YEL, w=10, head=34):
    pts = [((1 - v) ** 2 * a[0] + 2 * (1 - v) * v * ctl[0] + v * v * b[0], (1 - v) ** 2 * a[1] + 2 * (1 - v) * v * ctl[1] + v * v * b[1]) for v in np.linspace(0, 1, 40)]
    L = Image.new('RGBA', c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); e, q = pts[-1], pts[-4]; ang = math.atan2(e[1] - q[1], e[0] - q[0])
    tri = [(e[0] + 10 * math.cos(ang), e[1] + 10 * math.sin(ang)), (e[0] - head * math.cos(ang - .5), e[1] - head * math.sin(ang - .5)), (e[0] - head * math.cos(ang + .5), e[1] - head * math.sin(ang + .5))]
    for wd, cl in ((w + 8, (0, 0, 0, 190)), (w, col + (255,))):
        d.line(pts[:-3], fill=cl, width=wd, joint='curve'); d.polygon(tri, fill=cl)
    c.alpha_composite(L)
def A():
    """Panthers on rail cars: the word PANTHER on the leading tank, an arrow from the headline to it"""
    c = tone(cover(img(34), W, H, .5, .45, 1.05)).convert('RGBA'); shade(c, 'right', 0.45, 0.85, 225)
    f = fit(['ER SOLLTE KURSK', 'ENTSCHEIDEN'], 96, 560)
    b1 = st(c, (W - 40, 120), 'ER SOLLTE KURSK', f, WHITE, 'rt'); b2 = st(c, (W - 40, 120 + f.size + 16), 'ENTSCHEIDEN', f, YEL, 'rt')
    st(c, (470, 470), 'PANTHER', anton(110), YEL, 'mm')
    arrow(c, (b2[0] - 14, b2[1] + f.size * 0.45), (b2[0] - 160, b2[3] + 60), (640, 400))
    logo(c, x0=40, y0=30); save(c, 'Panther_A_Kursk_entscheiden.jpg')
def B():
    """200 to 10: two Panthers in Italy (photo 16), the numbers on the left, a large plate, an arrow to the tank"""
    c = tone(cover(img(16), W, H, .7, .5, 1.0)).convert('RGBA'); shade(c, 'left', 0.22, 0.62, 235)
    f = anton(150); st(c, (44, 250), '200', f, WHITE, 'ls')
    a = st(c, (44 + f.getlength('200') + 24, 250), '→', anton(110), YEL, 'ls')
    b10 = st(c, (a[2] + 24, 250), '10', f, YEL, 'ls')
    st(c, (48, 340), 'IN FÜNF TAGEN', anton(72), WHITE, 'ls')
    d = ImageDraw.Draw(c); fp = anton(84); s1, s2 = 'DAS DRAMA DES ', 'PANTHERS'
    x, y = 60, 470; w1 = fp.getlength(s1); bb = d.textbbox((x, y), s1 + s2, font=fp, anchor='ls'); px, py = 18, 10
    sh = Image.new('RGBA', c.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((bb[0] - px + 6, bb[1] - py + 8, bb[2] + px + 6, bb[3] + py + 8), fill=(0, 0, 0, 190)); c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(c); d.rectangle((bb[0] - px, bb[1] - py, bb[2] + px, bb[3] + py), fill=YEL)
    d.text((x, y), s1, font=fp, fill=DARK, anchor='ls'); d.text((x + w1, y), s2, font=fp, fill=RED, anchor='ls')
    d.rectangle((bb[0] - px, bb[3] + py + 10, bb[0] - px + 140, bb[3] + py + 18), fill=RED)
    arrow(c, (bb[2] - 60, bb[3] + py + 14), (bb[2] + 60, bb[3] + 140), (1010, 560))
    logo(c); save(c, 'Panther_B_200_zu_10.jpg')
def C():
    """the battle photo (Panther under fire, photo 31)"""
    c = tone(cover(img(31), W, H, .5, .55, 1.08)).convert('RGBA'); shade(c, 'bottom', 0.42, 0.92, 235)
    f = fit(['DER BESTE PANZER DES KRIEGES?'], 104, 1200)
    st(c, (W / 2, 560), 'DER BESTE PANZER DES KRIEGES?', f, WHITE, 'ms')
    plate(c, (W / 2, 650), 'DIE WAHRE GESCHICHTE DES PANTHERS', anton(48), 'ms'); logo(c); save(c, 'Panther_C_Bester_Panzer.jpg')
def D():
    """reference style on the real photo: giant words behind the tank, the tank (cut out of the same photo) in front, so its gun crosses the letters"""
    base = Image.open(E + 'img/25.jpg').convert('RGB'); m = Image.open(K + 'mask25.png').convert('L')
    sc = max(W / base.width, H / base.height); bw, bh = int(base.width * sc + 1), int(base.height * sc + 1)
    ph = ImageEnhance.Contrast(ImageEnhance.Color(base.resize((bw, bh), Image.LANCZOS)).enhance(1.12)).enhance(1.12).convert('RGBA')
    mk = m.resize((bw, bh), Image.LANCZOS); oy = bh - H; ph = ph.crop((0, oy, W, oy + H)); mk = mk.crop((0, oy, W, oy + H))
    c = ph.copy(); shade(c, 'bottom', 0.0, 0.0, 0)
    top = np.clip(1 - np.arange(H)[:, None] / 330, 0, 1).repeat(W, 1) * 150
    g = Image.new('RGBA', (W, H), (8, 9, 11, 0)); g.putalpha(Image.fromarray(top.astype(np.uint8))); c.alpha_composite(g)
    f = fit(['AKTE PANTHER'], 230, 1210); T = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(T).text((W / 2, 14), 'AKTE PANTHER', font=f, fill=YEL + (255,), anchor='mt')
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.paste((0, 0, 0, 170), (0, 0), T.getchannel('A')); c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)), (4, 8)); c.alpha_composite(T)
    tank = ph.copy(); tank.putalpha(mk); c.alpha_composite(tank)
    g = np.clip((np.arange(H)[:, None] - (H - 140)) / 90, 0, 1).repeat(W, 1) * 215
    G = Image.new('RGBA', (W, H), (8, 9, 11, 0)); G.putalpha(Image.fromarray(g.astype(np.uint8))); c.alpha_composite(G)
    st(c, (44, 700), 'PANZERKAMPFWAGEN V', anton(62), YEL, 'ls')
    logo(c, x0=1144, y0=640); save(c, 'Panther_D_Akte_Panther.jpg')
def A_en():
    """Panthers on rail cars: the word PANTHER on the leading tank, an arrow from the headline to it"""
    c = tone(cover(img(34), W, H, .5, .45, 1.05)).convert('RGBA'); shade(c, 'right', 0.45, 0.85, 225)
    f = fit(['BUILT TO WIN', 'THE BATTLE OF KURSK'], 96, 560)
    b1 = st(c, (W - 40, 120), 'BUILT TO WIN', f, WHITE, 'rt'); b2 = st(c, (W - 40, 120 + f.size + 16), 'THE BATTLE OF KURSK', f, YEL, 'rt')
    st(c, (470, 470), 'PANTHER', anton(110), YEL, 'mm')
    arrow(c, (b2[0] - 14, b2[1] + f.size * 0.45), (b2[0] - 160, b2[3] + 60), (640, 400))
    logo(c, x0=40, y0=30); save(c, 'EN_Panther_A_Built_for_Kursk.jpg')
def B_en():
    """200 to 10: two Panthers in Italy (photo 16), the numbers on the left, a large plate, an arrow to the tank"""
    c = tone(cover(img(16), W, H, .7, .5, 1.0)).convert('RGBA'); shade(c, 'left', 0.22, 0.62, 235)
    f = anton(150); st(c, (44, 250), '200', f, WHITE, 'ls')
    a = st(c, (44 + f.getlength('200') + 24, 250), '→', anton(110), YEL, 'ls')
    b10 = st(c, (a[2] + 24, 250), '10', f, YEL, 'ls')
    st(c, (48, 340), 'IN FIVE DAYS', anton(72), WHITE, 'ls')
    d = ImageDraw.Draw(c); fp = anton(84); s1, s2 = 'THE DOWNFALL OF THE ', 'PANTHER'
    x, y = 60, 470; w1 = fp.getlength(s1); bb = d.textbbox((x, y), s1 + s2, font=fp, anchor='ls'); px, py = 18, 10
    sh = Image.new('RGBA', c.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((bb[0] - px + 6, bb[1] - py + 8, bb[2] + px + 6, bb[3] + py + 8), fill=(0, 0, 0, 190)); c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(c); d.rectangle((bb[0] - px, bb[1] - py, bb[2] + px, bb[3] + py), fill=YEL)
    d.text((x, y), s1, font=fp, fill=DARK, anchor='ls'); d.text((x + w1, y), s2, font=fp, fill=RED, anchor='ls')
    d.rectangle((bb[0] - px, bb[3] + py + 10, bb[0] - px + 140, bb[3] + py + 18), fill=RED)
    arrow(c, (bb[2] - 60, bb[3] + py + 14), (bb[2] + 60, bb[3] + 140), (1010, 560))
    logo(c); save(c, 'EN_Panther_B_200_to_10.jpg')
def C_en():
    c = tone(cover(img(31), W, H, .5, .55, 1.08)).convert('RGBA'); shade(c, 'bottom', 0.42, 0.92, 235)
    f = fit(['THE BEST TANK OF THE WAR?'], 110, 1200)
    st(c, (W / 2, 548), 'THE BEST TANK OF THE WAR?', f, WHITE, 'ms')
    d = ImageDraw.Draw(c); fp = anton(64); s1, s2 = 'THE TRUE STORY OF THE ', 'PANTHER'
    tw = fp.getlength(s1 + s2); x = W / 2 - tw / 2; y = 668; bb = d.textbbox((x, y), s1 + s2, font=fp, anchor='ls'); px, py = 18, 10
    sh = Image.new('RGBA', c.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((bb[0] - px + 6, bb[1] - py + 8, bb[2] + px + 6, bb[3] + py + 8), fill=(0, 0, 0, 190)); c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(c); d.rectangle((bb[0] - px, bb[1] - py, bb[2] + px, bb[3] + py), fill=YEL)
    d.text((x, y), s1, font=fp, fill=DARK, anchor='ls'); d.text((x + fp.getlength(s1), y), s2, font=fp, fill=RED, anchor='ls')
    logo(c); save(c, 'EN_Panther_C_Best_Tank.jpg')
if __name__ == '__main__':
    for fn in (A, B, C, D): fn()

# ---------- 9:16 Shorts cover in the fixed layout (logo y 340, lines y 1110 / 1250, plate y 1400, text width <= 780 so it clears the Shorts buttons) ----------
def S916(n, cx, l1, l2, sub, name, zoom=1.0):
    VW, VH = 1080, 1920
    im = img(n); s = max(VW / im.width, VH / im.height) * zoom; im = im.resize((int(im.width * s + 1), int(im.height * s + 1)), Image.LANCZOS)
    x0 = int(min(max(cx * im.width - VW / 2, 0), im.width - VW)); y0 = (im.height - VH) // 2
    c = tone(im.crop((x0, y0, x0 + VW, y0 + VH))).convert('RGBA')
    g = np.clip(np.minimum((np.arange(VH) - 1050 + 160) / 160, (1400 + 160 - np.arange(VH)) / 160), 0, 1) * 215
    B_ = Image.new('RGBA', c.size, (6, 7, 9, 0)); B_.putalpha(Image.fromarray(np.repeat(g.astype(np.uint8)[:, None], VW, 1))); c.alpha_composite(B_)
    d = ImageDraw.Draw(c); fl = anton(70); w1 = fl.getlength('C'); w2 = fl.getlength('DM'); x = VW / 2 - (w1 + 30 + w2) / 2; y = 340
    d.rounded_rectangle((x - 20, y - 14, x + w1 + 30 + w2 + 26, y + 94), 10, fill=(8, 9, 11, 200)); d.text((x, y + 40), 'C', font=fl, fill=WHITE, anchor='lm')
    bb = d.textbbox((x + w1 + 22, y + 40), 'DM', font=fl, anchor='lm'); d.rectangle((bb[0] - 6, bb[1] - 6, bb[2] + 6, bb[3] + 6), fill=YEL); d.text((x + w1 + 22, y + 40), 'DM', font=fl, fill=DARK, anchor='lm')
    for yy, (s_, col) in zip((1110, 1250), (l1, l2)):
        f = anton(140)
        while f.getlength(s_) > 780: f = anton(f.size - 4)
        st(c, (VW / 2, yy), s_, f, col, 'mm')
    f = anton(80)
    while f.getlength(sub) > 724: f = anton(f.size - 4)
    plate(c, (VW / 2, 1400), sub, f, 'mm')
    c.convert('RGB').save(O + name, quality=94); print(name)
def shorts_covers():
    S916(34, .42, ('200 PANTHER', WHITE), ('5 TAGE SPÄTER: 10', YEL), 'KURSK 1943', 'Panther_Short_A.jpg', 1.0)
    S916(25, .40, ('ER SOLLTE KURSK', WHITE), ('ENTSCHEIDEN', YEL), 'DER PANTHER 1943', 'Panther_Short_B.jpg', 1.0)

# ---------- Shorts covers like the long-video covers (9:16; text inside x 140..930, nothing below y 1560) ----------
VW_, VH_ = 1080, 1920
def base916(n, cx, cy=.5, zoom=1.0):
    im = img(n); s = max(VW_ / im.width, VH_ / im.height) * zoom; im = im.resize((int(im.width * s + 1), int(im.height * s + 1)), Image.LANCZOS)
    x0 = int(min(max(cx * im.width - VW_ / 2, 0), im.width - VW_)); y0 = int(min(max(cy * im.height - VH_ / 2, 0), im.height - VH_))
    return tone(im.crop((x0, y0, x0 + VW_, y0 + VH_))).convert('RGBA')
def band916(c, y0, y1, amax=225):
    yy = np.arange(VH_)[:, None]; a = np.clip(np.minimum((yy - y0 + 180) / 180, (y1 + 180 - yy) / 180), 0, 1).repeat(VW_, 1) * amax
    g = Image.new('RGBA', c.size, (6, 7, 9, 0)); g.putalpha(Image.fromarray(a.astype(np.uint8))); c.alpha_composite(g)
def logo916(c):
    d = ImageDraw.Draw(c); fl = anton(70); w1 = fl.getlength('C'); w2 = fl.getlength('DM'); x = VW_ / 2 - (w1 + 30 + w2) / 2; y = 300
    d.rounded_rectangle((x - 20, y - 14, x + w1 + 30 + w2 + 26, y + 94), 10, fill=(8, 9, 11, 200)); d.text((x, y + 40), 'C', font=fl, fill=WHITE, anchor='lm')
    bb = d.textbbox((x + w1 + 22, y + 40), 'DM', font=fl, anchor='lm'); d.rectangle((bb[0] - 6, bb[1] - 6, bb[2] + 6, bb[3] + 6), fill=YEL); d.text((x + w1 + 22, y + 40), 'DM', font=fl, fill=DARK, anchor='lm')
CXS = 535                                     # text centre: the block 140..930 stays clear of the Shorts buttons
def fitw(s, size, maxw=780):
    f = anton(size)
    while f.getlength(s) > maxw: f = anton(f.size - 4)
    return f
def SA():
    c = base916(34, .40); band916(c, 1120, 1330)
    st(c, (500, 820), 'PANTHER', anton(150), YEL, 'mm')
    f = fitw('ER SOLLTE KURSK', 120); b1 = st(c, (CXS, 1160), 'ER SOLLTE KURSK', f, WHITE, 'mm'); b2 = st(c, (CXS, 1300), 'ENTSCHEIDEN', fitw('ENTSCHEIDEN', 140), YEL, 'mm')
    arrow(c, (b1[2] - 10, b1[1] - 18), (b1[2] + 30, 930), (770, 800), w=12, head=40)
    logo916(c); save(c, 'Panther_Short_A_Kursk.jpg')
def SB():
    c = base916(14, .64); band916(c, 1000, 1400)
    f = anton(190); w = f.getlength('200') + 40 + anton(140).getlength('→') + 40 + f.getlength('10'); x = CXS - w / 2
    a = st(c, (x, 1100), '200', f, WHITE, 'ls'); b = st(c, (a[2] + 40, 1080), '→', anton(140), YEL, 'ls'); st(c, (b[2] + 40, 1100), '10', f, YEL, 'ls')
    st(c, (CXS, 1200), 'IN FÜNF TAGEN', fitw('IN FÜNF TAGEN', 96), WHITE, 'mm')
    d = ImageDraw.Draw(c); fp = fitw('DAS DRAMA DES PANTHERS', 76, 740); s1, s2 = 'DAS DRAMA DES ', 'PANTHERS'
    tw = fp.getlength(s1 + s2); x = CXS - tw / 2; y = 1370; bb = d.textbbox((x, y), s1 + s2, font=fp, anchor='ls'); px, py = 18, 10
    sh = Image.new('RGBA', c.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((bb[0] - px + 6, bb[1] - py + 8, bb[2] + px + 6, bb[3] + py + 8), fill=(0, 0, 0, 190)); c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(c); d.rectangle((bb[0] - px, bb[1] - py, bb[2] + px, bb[3] + py), fill=YEL)
    d.text((x, y), s1, font=fp, fill=DARK, anchor='ls'); d.text((x + fp.getlength(s1), y), s2, font=fp, fill=RED, anchor='ls')
    d.rectangle((bb[0] - px, bb[3] + py + 10, bb[0] - px + 140, bb[3] + py + 18), fill=RED)
    arrow(c, (bb[2] + 10, bb[1] - py - 10), (bb[2] + 80, 860), (780, 720), w=12, head=40)
    logo916(c); save(c, 'Panther_Short_B_200_zu_10.jpg')
def SC():
    c = base916(31, .30); band916(c, 1100, 1380)
    st(c, (CXS, 1150), 'DER BESTE PANZER', fitw('DER BESTE PANZER', 130), WHITE, 'mm')
    st(c, (CXS, 1285), 'DES KRIEGES?', fitw('DES KRIEGES?', 150), YEL, 'mm')
    plate(c, (CXS, 1420), 'DIE WAHRE GESCHICHTE', fitw('DIE WAHRE GESCHICHTE', 70, 700), 'mm')
    logo916(c); save(c, 'Panther_Short_C_Bester_Panzer.jpg')

# ---------- "word behind the gun" covers: big word behind the tank, the tank (cut out of the same photo) in front ----------
def behind(n, fx, fy, zoom, word, wy, sub, name, wsize=270, wcol=YEL, top=150, wx=W / 2, maxw=1220, center=False, subsize=62):
    if isinstance(n, str): im = Image.open(E + 'cm/' + n + '.jpg').convert('RGB'); m = Image.open(K + 'm' + n + '.png').convert('L')
    else: im = img(n); m = Image.open(K + 'm%02d.png' % n).convert('L')
    im.thumbnail((2000, 2000)); m = m.resize(im.size, Image.LANCZOS)
    s = max(W / im.width, H / im.height) * zoom; bw, bh = int(im.width * s + 1), int(im.height * s + 1)
    x0 = int((bw - W) * fx); y0 = int((bh - H) * fy)
    ph = ImageEnhance.Contrast(ImageEnhance.Color(im.resize((bw, bh), Image.LANCZOS)).enhance(1.12)).enhance(1.1).crop((x0, y0, x0 + W, y0 + H)).convert('RGBA')
    mk = m.resize((bw, bh), Image.LANCZOS).crop((x0, y0, x0 + W, y0 + H))
    c = ph.copy()
    g = np.clip(1 - np.arange(H)[:, None] / (wy + top), 0, 1).repeat(W, 1) * 150
    G = Image.new('RGBA', (W, H), (8, 9, 11, 0)); G.putalpha(Image.fromarray(g.astype(np.uint8))); c.alpha_composite(G)
    f = anton(wsize)
    while f.getlength(word) > maxw: f = anton(f.size - 4)
    T = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(T).text((wx, wy), word, font=f, fill=wcol + (255,), anchor='mt')
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.paste((0, 0, 0, 170), (0, 0), T.getchannel('A')); c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)), (4, 8)); c.alpha_composite(T)
    tank = ph.copy(); tank.putalpha(mk); c.alpha_composite(tank)
    g = np.clip((np.arange(H)[:, None] - (H - 160)) / 100, 0, 1).repeat(W, 1) * 220
    G = Image.new('RGBA', (W, H), (8, 9, 11, 0)); G.putalpha(Image.fromarray(g.astype(np.uint8))); c.alpha_composite(G)
    if center: st(c, (W / 2, 698), sub, fit([sub], subsize, 1000), YEL, 'ms')
    else: st(c, (44, 700), sub, fit([sub], subsize, 1050), YEL, 'ls')
    logo(c, x0=1144, y0=640); save(c, name)
BEHIND = [  # n, fx, fy, zoom, (EN word, EN sub), (DE word, DE sub), word y
    (14, .0, .35, 1.0, ('PANTHER', 'PANZERKAMPFWAGEN V'), ('PANTHER', 'PANZERKAMPFWAGEN V'), 70),
    (16, .2, .0, 1.0, ('KURSK 1943', "THE PANTHER'S FIRST BATTLE"), ('KURSK 1943', 'DIE ERSTE SCHLACHT DES PANTHERS'), 165),
    (17, .45, .2, 1.35, ('WONDER WEAPON?', 'THE TRUTH ABOUT THE PANTHER'), ('WUNDERWAFFE?', 'DIE WAHRHEIT ÜBER DEN PANTHER'), 150),
    (13, .55, .25, 1.15, ('PANZER V', 'THE PANTHER STORY'), ('PANZER V', 'DIE GESCHICHTE DES PANTHERS'), 70),
    (30, .5, .1, 1.1, ('PANTHER', 'BEST TANK OF WW2?'), ('PANTHER', 'BESTER PANZER DES KRIEGES?'), 10),
    (21, .5, .25, 1.15, ('THE PANTHER', 'FROM KURSK TO COLOGNE'), ('DER PANTHER', 'VON KURSK BIS KÖLN'), 100)]
def behind_all():
    for k, (n, fx, fy, z, en, de, wy) in enumerate(BEHIND):
        kw = dict(wx=430, maxw=800) if n == 14 else {}
        behind(n, fx, fy, z, en[0], wy, en[1], 'EN_Panther_Gun_%d.jpg' % (k + 1), **kw)
        behind(n, fx, fy, z, de[0], wy, de[1], 'Panther_Namlu_%d.jpg' % (k + 1), **kw)

def behind_extra():
    behind(21, .5, .25, 1.15, 'THE PANTHER', 65, 'BEST TANK OF WW2?', 'EN_Panther_Gun_6b.jpg', center=True, subsize=92)
    behind(36, .5, .3, 1.15, 'LAST STAND', 40, 'THE PANTHER IN 1945', 'EN_Panther_Gun_7.jpg', center=True, subsize=86)
    behind('mun2', .5, .35, 1.1, 'STILL HERE', 30, 'ONLY 28 PANTHERS SURVIVE', 'EN_Panther_Gun_8.jpg', center=True, subsize=86)

def SA_en():
    c = base916(34, .40); band916(c, 1120, 1330)
    st(c, (500, 820), 'PANTHER', anton(150), YEL, 'mm')
    f = fitw('BUILT TO WIN', 120); b1 = st(c, (CXS, 1160), 'BUILT TO WIN', f, WHITE, 'mm'); b2 = st(c, (CXS, 1300), 'THE BATTLE OF KURSK', fitw('THE BATTLE OF KURSK', 140), YEL, 'mm')
    arrow(c, (b1[2] - 10, b1[1] - 18), (b1[2] + 30, 930), (770, 800), w=12, head=40)
    logo916(c); save(c, 'EN_Panther_Short_A_Kursk.jpg')
def SB_en():
    c = base916(14, .64); band916(c, 1000, 1400)
    f = anton(190); w = f.getlength('200') + 40 + anton(140).getlength('→') + 40 + f.getlength('10'); x = CXS - w / 2
    a = st(c, (x, 1100), '200', f, WHITE, 'ls'); b = st(c, (a[2] + 40, 1080), '→', anton(140), YEL, 'ls'); st(c, (b[2] + 40, 1100), '10', f, YEL, 'ls')
    st(c, (CXS, 1200), 'IN FIVE DAYS', fitw('IN FIVE DAYS', 96), WHITE, 'mm')
    d = ImageDraw.Draw(c); fp = fitw('THE DOWNFALL OF THE PANTHER', 76, 740); s1, s2 = 'THE DOWNFALL OF THE ', 'PANTHER'
    tw = fp.getlength(s1 + s2); x = CXS - tw / 2; y = 1370; bb = d.textbbox((x, y), s1 + s2, font=fp, anchor='ls'); px, py = 18, 10
    sh = Image.new('RGBA', c.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((bb[0] - px + 6, bb[1] - py + 8, bb[2] + px + 6, bb[3] + py + 8), fill=(0, 0, 0, 190)); c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(c); d.rectangle((bb[0] - px, bb[1] - py, bb[2] + px, bb[3] + py), fill=YEL)
    d.text((x, y), s1, font=fp, fill=DARK, anchor='ls'); d.text((x + fp.getlength(s1), y), s2, font=fp, fill=RED, anchor='ls')
    d.rectangle((bb[0] - px, bb[3] + py + 10, bb[0] - px + 140, bb[3] + py + 18), fill=RED)
    arrow(c, (bb[2] + 10, bb[1] - py - 10), (bb[2] + 80, 860), (780, 720), w=12, head=40)
    logo916(c); save(c, 'EN_Panther_Short_B_200_to_10.jpg')
def SC_en():
    c = base916(31, .30); band916(c, 1100, 1380)
    st(c, (CXS, 1150), 'THE BEST TANK', fitw('THE BEST TANK', 130), WHITE, 'mm')
    st(c, (CXS, 1285), 'OF WW2?', fitw('OF WW2?', 150), YEL, 'mm')
    plate(c, (CXS, 1420), 'THE TRUE STORY', fitw('THE TRUE STORY', 70, 700), 'mm')
    logo916(c); save(c, 'EN_Panther_Short_C_Best_Tank.jpg')
