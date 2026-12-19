# Woche 2, Thumbnail H "WO BLEIBT DIE HILFE?": Borans farbige Fassung (Julien Bryan, Siege, 9:34; Mädchen und Frau farbig,
# Umgebung schwarzweiß), Titel ganz weiß, links unten Serienkennung DER ZWEITE WELTKRIEG / WOCHE 2.
# python3 make_thumb_w2_H.py quellen/Woche2_H_Bryan_0934_farbig_Boran.jpg QB.otf OUT_DIR
import sys, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from serie import serie
SRC, QB, OUT = sys.argv[1:4]
W, H = 1280, 720
im = cv2.cvtColor(cv2.imread(SRC), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
h, w = im.shape[:2]; ch = w * 9 // 16
im = im[h - ch:, :]                                            # unten bündig: Gesichter wie im bisherigen Ausschnitt
im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
vig = 1 - 0.6 * np.clip(np.sqrt(((x - W * 0.5) / W) ** 2 * 1.1 + ((y - H * 0.55) / H) ** 2 * 1.5) - 0.22, 0, 1) ** 1.2
top = 1 - 0.55 * np.clip(1 - y / 190, 0, 1) ** 1.6
bl = 1 - 0.45 * np.clip(1 - np.sqrt(((x - 0) / 620) ** 2 + ((y - H) / 230) ** 2), 0, 1) ** 1.4   # links unten für die Kennung
out = im * (vig * top * bl)[..., None]
out = out + np.random.default_rng(5).normal(0, 0.012, (H, W))[..., None]
c = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
def qb(n): return ImageFont.truetype(QB, n)
def tl(s, font, track=0):
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    wid = int(sum(d.textlength(ch_, font=font) for ch_ in s) + track * (len(s) - 1))
    a, de = font.getmetrics(); T = Image.new('L', (wid + 40, a + de + 40), 0); dd = ImageDraw.Draw(T); xx = 20
    for ch_ in s: dd.text((xx, 20), ch_, font=font, fill=255); xx += dd.textlength(ch_, font=font) + track
    return T.crop(T.getbbox())
def put(c, T, xy, col, shadow=220, blur=10):
    x0, y0 = int(xy[0]), int(xy[1])
    if shadow:
        mm = Image.new('L', c.size, 0); mm.paste(T, (x0 + 3, y0 + 5))
        sh = Image.new('RGBA', c.size, (0, 0, 0, 0)); sh.putalpha(mm.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v * shadow // 255)); c.alpha_composite(sh)
    t = Image.new('RGBA', c.size, col + (0,)); mm = Image.new('L', c.size, 0); mm.paste(T, (x0, y0)); t.putalpha(mm); c.alpha_composite(t)
T = tl('WO BLEIBT DIE HILFE?', qb(92), 5); put(c, T, ((W - T.width) / 2, 26), (246, 244, 238))
serie(c, 2, qb, tl, put)
c.convert('RGB').save(f'{OUT}/Woche2_H_Wo_bleibt_die_Hilfe_farbig_1280.jpg', quality=93); print('ok')
