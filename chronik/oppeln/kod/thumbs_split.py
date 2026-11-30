# 16:9 covers: horse photo (1936) and portrait (1944) side by side, each text line with an arrow to its photo
import sys, math
sys.path.insert(0, '/tmp/claude-0/-home-user-Brnkry/20fcd4ae-a45e-586b-9e5a-d5e860e017bc/scratchpad/oppeln/kod')
import blur
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
W, H = 1280, 720; FD = '/tmp/claude-0/fonts/'; anton = lambda z: ImageFont.truetype(FD + 'Anton.ttf', z)
YEL, RED, WHITE, DARK = (244, 196, 22), (200, 22, 26), (246, 244, 238), (14, 14, 16)
O = '/home/user/Brnkry/chronik/oppeln/thumbnails/'
def cover(im, w, h, fx=.5, fy=.5, zoom=1.0):
    s = max(w / im.width, h / im.height) * zoom; im = im.resize((int(im.width * s + 1), int(im.height * s + 1)), Image.LANCZOS)
    x = int((im.width - w) * fx); y = int((im.height - h) * fy); return im.crop((x, y, x + w, y + h))
def tone(im): return ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(0.9)).enhance(1.08)
def st(c, xy, s, f, col, anchor='la'):
    T = Image.new('RGBA', c.size, (0, 0, 0, 0)); ImageDraw.Draw(T).text(xy, s, font=f, fill=col + (255,), anchor=anchor)
    S = Image.new('RGBA', c.size, (0, 0, 0, 0)); S.paste((0, 0, 0, 245), (0, 0), T.getchannel('A')); c.alpha_composite(S.filter(ImageFilter.GaussianBlur(10)), (4, 6)); c.alpha_composite(T)
    return ImageDraw.Draw(T).textbbox(xy, s, font=f, anchor=anchor)
def arrow(c, a, ctl, b, col=YEL, w=10, head=34):
    pts = [((1 - v) ** 2 * a[0] + 2 * (1 - v) * v * ctl[0] + v * v * b[0], (1 - v) ** 2 * a[1] + 2 * (1 - v) * v * ctl[1] + v * v * b[1]) for v in np.linspace(0, 1, 40)]
    L = Image.new('RGBA', c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); e, q = pts[-1], pts[-4]; ang = math.atan2(e[1] - q[1], e[0] - q[0])
    tri = [(e[0] + 10 * math.cos(ang), e[1] + 10 * math.sin(ang)), (e[0] - head * math.cos(ang - .5), e[1] - head * math.sin(ang - .5)), (e[0] - head * math.cos(ang + .5), e[1] - head * math.sin(ang + .5))]
    for wd, cl in ((w + 8, (0, 0, 0, 190)), (w, col + (255,))):
        d.line(pts[:-3], fill=cl, width=wd, joint='curve'); d.polygon(tri, fill=cl)
    c.alpha_composite(L)
def logo(c, B='DM'):
    d = ImageDraw.Draw(c); fl = anton(44); x0, y0 = 1144, 30
    d.rounded_rectangle((x0 - 12, y0 - 8, x0 + 120, y0 + 58), 6, fill=(8, 9, 11, 210)); d.text((x0, y0 + 25), 'C', font=fl, fill=WHITE, anchor='lm')
    bb = d.textbbox((x0 + 34, y0 + 25), B, font=fl, anchor='lm'); d.rectangle((bb[0] - 4, bb[1] - 4, bb[2] + 4, bb[3] + 4), fill=YEL); d.text((x0 + 34, y0 + 25), B, font=fl, fill=DARK, anchor='lm')
def make(name, port, pfx, l1, l2, chin, B='DM'):
    c = Image.new('RGBA', (W, H), (10, 10, 12, 255))
    horse = tone(cover(blur.load(0), 700, H, .08, .5, 1.0)).convert('RGBA')
    p = tone(cover(blur.load(port), 640, H, pfx, 0.0)).convert('RGBA')
    c.paste(horse, (0, 0))
    m = np.clip((np.arange(640)[None, :] - 0) / 90, 0, 1).repeat(H, 0); c.paste(p, (W - 640, 0), Image.fromarray((m * 255).astype(np.uint8)))
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); yy = np.arange(H)[:, None]
    a = np.clip((yy - 430) / 200, 0, 1).repeat(W, 1) * 235
    g.putalpha(Image.fromarray(a.clip(0, 255).astype(np.uint8))); c.alpha_composite(g)
    (y1, t1), (y2, t2) = l1, l2
    f1 = anton(76)
    while max(f1.getlength(t1), f1.getlength(t2)) > 590: f1 = anton(f1.size - 2)
    s1 = st(c, (34, H - 112), y1, anton(54), YEL, 'ld'); b1 = st(c, (34, H - 26), t1, f1, WHITE, 'ld')
    s2 = st(c, (W - 30, H - 112), y2, anton(54), YEL, 'rd'); b2 = st(c, (W - 30, H - 26), t2, f1, WHITE, 'rd')
    arrow(c, (s1[2] + 16, s1[1] + 6), (s1[2] + 140, s1[1] - 5), (370, 360))       # up to the rider on Gimpel
    arrow(c, (s2[0] - 16, s2[1] + 6), (chin[0] + 20, s2[1] + 10), chin)    # up to his face
    logo(c, B); c.convert('RGB').save(O + name, quality=94); print(name)
if __name__ == '__main__': make('Oppeln_D1_Gold_dann_Panzer.jpg', 24, .55, ('1936', 'OLYMPIA-GOLD'), ('1944', 'PANZER AM D-DAY'), (1000, 455))
if __name__ == '__main__': make('Oppeln_D2_Erst_Olympiasieger.jpg', 18, .5, ('ERST', 'OLYMPIASIEGER'), ('DANN', 'PANZERKOMMANDEUR'), (1010, 375))
if __name__ == '__main__': make('Oppeln_D3_Pferd_Panzer.jpg', 5, .5, ('1936', 'MIT DEM PFERD ZU GOLD'), ('1944', 'MIT PANZERN IN DEN D-DAY'), (935, 370))

if 'en' in sys.argv: make('EN_Oppeln_D1_Gold_then_Tanks.jpg', 24, .55, ('1936', 'OLYMPIC GOLD'), ('1944', 'TANKS ON D-DAY'), (1000, 455), 'P')
