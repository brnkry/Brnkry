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

def A():
    """Panthers on rail cars: Hitler waited for this tank"""
    c = tone(cover(img(34), W, H, .5, .45, 1.05)).convert('RGBA'); shade(c, 'left', 0.25, 0.70, 230)
    f = fit(['HITLER WARTETE', 'AUF DIESEN PANZER'], 96, 600)
    st(c, (44, 250), 'HITLER WARTETE', f, WHITE, 'ls'); st(c, (44, 250 + f.size + 14), 'AUF DIESEN PANZER', f, YEL, 'ls')
    plate(c, (60, 250 + 2 * f.size + 60), 'KURSK 1943', anton(54), 'ls'); logo(c); save(c, 'Panther_A_Hitler_wartete.jpg')
def B():
    """200 to 10: the colourised Panther (photo 25) on the right, the numbers on the left"""
    c = tone(cover(img(16), W, H, .7, .5, 1.0)).convert('RGBA'); shade(c, 'left', 0.22, 0.62, 235)
    f = anton(150); st(c, (44, 300), '200', f, WHITE, 'ls')
    a = st(c, (44 + f.getlength('200') + 24, 300), '→', anton(110), YEL, 'ls')
    st(c, (a[2] + 24, 300), '10', f, YEL, 'ls')
    st(c, (48, 390), 'IN FÜNF TAGEN', anton(72), WHITE, 'ls')
    plate(c, (62, 480), 'DAS DRAMA DES PANTHERS', anton(50), 'ls'); logo(c); save(c, 'Panther_B_200_zu_10.jpg')
def C():
    """the battle photo (Panther under fire, photo 31): Hitler's wonder weapon?"""
    c = tone(cover(img(31), W, H, .5, .55, 1.08)).convert('RGBA'); shade(c, 'bottom', 0.42, 0.92, 235)
    f = fit(['HITLERS WUNDERWAFFE?'], 112, 1180)
    st(c, (W / 2, 560), 'HITLERS WUNDERWAFFE?', f, WHITE, 'ms')
    plate(c, (W / 2, 650), 'DIE WAHRE GESCHICHTE DES PANTHERS', anton(48), 'ms'); logo(c); save(c, 'Panther_C_Wunderwaffe.jpg')
def D():
    """reference style: warm sky, giant PANTHER in yellow, the cut-out Panther in front so its gun crosses the letters"""
    y = np.arange(H)[:, None] / H; x = np.arange(W)[None, :] / W
    top = np.array([46, 74, 112]); mid = np.array([196, 150, 82]); low = np.array([60, 52, 30])
    sky = np.where(y < 0.62, top + (mid - top) * (y / 0.62) ** 1.4, mid + (low - mid) * ((y - 0.62) / 0.38))
    glow = np.exp(-(((x - 0.12) / 0.35) ** 2 + ((y - 0.78) / 0.30) ** 2))[..., None] * np.array([90, 60, 10])
    bg = np.clip(sky[:, None, :].repeat(W, 1) + glow, 0, 255).astype(np.uint8)
    c = Image.fromarray(bg).convert('RGBA')
    n = np.random.default_rng(3).normal(0, 7, (H, W, 1)); c = Image.fromarray(np.clip(np.asarray(c.convert('RGB')).astype(np.float32) + n, 0, 255).astype(np.uint8)).convert('RGBA')
    # words behind the tank
    f = anton(270); T = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(T).text((W / 2, 6), 'PANTHER', font=f, fill=YEL + (255,), anchor='mt')
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.paste((0, 0, 0, 160), (0, 0), T.getchannel('A')); c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)), (4, 8)); c.alpha_composite(T)
    # the tank, mirrored so the gun points up to the right across the letters
    tk = Image.open(K + 'panther_cut.png').convert('RGBA').transpose(Image.FLIP_LEFT_RIGHT)
    tk = ImageEnhance.Contrast(ImageEnhance.Color(tk).enhance(1.15)).enhance(1.12)
    w = 1150; tk = tk.resize((w, int(tk.height * w / tk.width)), Image.LANCZOS)
    tx, ty = 40, H - tk.height - 70
    shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sm = Image.new('RGBA', tk.size, (0, 0, 0, 200)); sm.putalpha(tk.getchannel('A').point(lambda v: int(v * 0.8)))
    shadow.alpha_composite(sm, (tx + 16, ty + 18)); c.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(18)))
    c.alpha_composite(tk, (tx, ty))
    # ground: dark grass band hides the lower tracks a little, like the reference
    g = np.clip((np.arange(H)[:, None] - (H - 150)) / 70, 0, 1).repeat(W, 1) * 235
    G = Image.new('RGBA', (W, H), (24, 26, 12, 0)); G.putalpha(Image.fromarray(g.astype(np.uint8))); c.alpha_composite(G)
    st(c, (44, 700), 'PANZERKAMPFWAGEN V', anton(62), YEL, 'ls')
    logo(c, x0=1144, y0=640); save(c, 'Panther_D_Panzerkampfwagen_V.jpg')
if __name__ == '__main__':
    for fn in (A, B, C, D): fn()
