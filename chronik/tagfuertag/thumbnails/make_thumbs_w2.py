# Thumbnail Woche 2 (8. bis 14. September 1939): Kader aus Julien Bryans "Siege" (Warschau, September 1939),
# gleicher Stil wie Woche 1 v9 (Schwarzweiß, Titel weiß zentriert, Schlüsselwort halb weiß halb rot).
# python3 make_thumbs_w2.py SIEGE.mov QB.otf OUT_DIR
import sys, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
SRC, QB, OUT = sys.argv[1:4]
W, H = 1280, 720
WHITE, RED, IVORY = (246, 244, 238), (220, 20, 60), (236, 232, 222)
def frame(t):  # 4:3-Bild aus dem 960x540-Film (Pillarbox entfernt); das Wasserzeichen liegt bei y > 445
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', SRC, '-frames:v', '1', '-vf', 'crop=720:540:120:0',
                          '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(540, 720).astype(np.float32) / 255
def grade(g, x0, y0, cw, lift=0.0, gain=1.0):
    ch = cw * 9 // 16
    assert y0 + ch <= 445, 'Wasserzeichen im Ausschnitt'
    g = g[y0:y0 + ch, x0:x0 + cw]
    g = cv2.fastNlMeansDenoising((g * 255).astype(np.uint8), None, 5, 7, 21).astype(np.float32) / 255
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC)
    g = np.clip(g + (g - cv2.GaussianBlur(g, (0, 0), 2.0)) * 0.8, 0, 1)
    g = np.clip((g - 0.5) * 1.12 * gain + 0.47 + lift, 0, 1)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    vig = 1 - 0.75 * np.clip(np.sqrt(((x - W * 0.5) / W) ** 2 * 1.1 + ((y - H * 0.55) / H) ** 2 * 1.5) - 0.2, 0, 1) ** 1.2
    top = 1 - 0.6 * np.clip(1 - y / 190, 0, 1) ** 1.5
    bot = 1 - 0.35 * np.clip((y - (H - 100)) / 100, 0, 1) ** 1.5
    g = g * vig * top * bot
    rgb = g[..., None] * (np.array([0.95, 0.98, 1.04]) * (1 - g[..., None]) + np.array([1.03, 1.0, 0.96]) * g[..., None])
    rgb = rgb + np.random.default_rng(7).normal(0, 0.02, (H, W))[..., None]
    return Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
def qb(n): return ImageFont.truetype(QB, n)
def tl(s, font, track=0):
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    wid = int(sum(d.textlength(c, font=font) for c in s) + track * (len(s) - 1))
    a, de = font.getmetrics(); T = Image.new('L', (wid + 40, a + de + 40), 0); dd = ImageDraw.Draw(T); xx = 20
    for c in s: dd.text((xx, 20), c, font=font, fill=255); xx += dd.textlength(c, font=font) + track
    return T.crop(T.getbbox())
def put(c, T, xy, col, shadow=220, blur=10):
    x0, y0 = int(xy[0]), int(xy[1])
    mm = Image.new('L', c.size, 0); mm.paste(T, (x0 + 3, y0 + 5))
    sh = Image.new('RGBA', c.size, (0, 0, 0, 0)); sh.putalpha(mm.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v * shadow // 255)); c.alpha_composite(sh)
    t = Image.new('RGBA', c.size, col + (0,)); mm = Image.new('L', c.size, 0); mm.paste(T, (x0, y0)); t.putalpha(mm); c.alpha_composite(t)
def flag(c, T, xy):  # obere Hälfte weiß, untere rot (Polens Flagge)
    put(c, T, xy, WHITE)
    hm = Image.new('L', T.size, 0); ImageDraw.Draw(hm).rectangle([0, T.height // 2, T.width, T.height], fill=255)
    half = Image.composite(T, Image.new('L', T.size, 0), hm)
    t = Image.new('RGBA', c.size, RED + (0,)); mm = Image.new('L', c.size, 0); mm.paste(half, (int(xy[0]), int(xy[1]))); t.putalpha(mm); c.alpha_composite(t)
def title(c, plain, key, size=96, key_first=False):
    f = qb(size); A = tl(plain, f, 5); K = tl(key, f, 5)
    gap = int(ImageDraw.Draw(Image.new('L', (1, 1))).textlength(' ', font=f)) + 5
    x0 = (W - (A.width + gap + K.width)) / 2; y = 26
    if key_first: flag(c, K, (x0, y)); put(c, A, (x0 + K.width + gap, y + K.height - A.height), WHITE)
    else: put(c, A, (x0, y), WHITE); flag(c, K, (x0 + A.width + gap, y + A.height - K.height))
def plate(c, s):
    S = tl(s, qb(30), 4); put(c, S, (40, H - 34 - S.height), IVORY, shadow=240)
VAR = [  # name, Zeit (s), Ausschnitt x0, y0, Breite, Titel ohne Schlüsselwort, Schlüsselwort, Schlüsselwort zuerst
    ('A_Allein', 583.4, 40, 60, 680, 'POLEN KÄMPFT', 'ALLEIN', False),
    ('B_Warschau_haelt_stand', 66.0, 0, 30, 720, 'HÄLT STAND', 'WARSCHAU', True),
]
for name, t, x0, y0, cw, plain, key, kf in VAR:
    c = grade(frame(t), x0, y0, cw)
    title(c, plain, key, key_first=kf)
    plate(c, 'WARSCHAU, SEPTEMBER 1939')
    c.convert('RGB').save(f'{OUT}/Woche2_{name}_1280.jpg', quality=93); print(name)
