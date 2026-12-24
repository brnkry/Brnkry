# Woche 1, Hochformat 9:16 (Facebook/Reels): oben Schlagbaum (kühl), unten der Junge in Warschau (warm), Titel im Rauchübergang.
# Wie das aktuelle 16:9-Cover (make_thumb_diag2.py). python3 make_thumb_w1_916.py QB.otf SCHLAGBAUM.jpg JUNGE.jpg OUT.jpg
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
QB, TOP, BOT, OUT = sys.argv[1:5]; W, H = 1080, 1920
def lay(p, s, cx, y0):                       # Bildspalte cx mittig, Bildoberkante bei y0
    im = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB).astype(np.float32)/255
    return cv2.warpAffine(im, np.float32([[s, 0, W/2 - cx*s], [0, s, y0]]), (W, H), flags=cv2.INTER_AREA if s < .7 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
def grade(a, mul, sat):
    g = a.mean(2, keepdims=True); a = g + (a - g)*sat; return np.clip((np.clip(a*np.array(mul), 0, 1) - .5)*1.12 + .5, 0, 1)
def fbm(seed, o=5, base=260):
    out = 0; a = 1; tot = 0
    for i in range(o):
        s = max(2, base >> i); r = np.random.default_rng(seed + i).random((H//s + 2, W//s + 2)).astype(np.float32); out = out + a*cv2.resize(r, (W, H), interpolation=cv2.INTER_CUBIC); tot += a; a *= .5
    return out/tot
A = grade(lay(TOP, .70, 1010, -40), (.90, .97, 1.08), .85); B = grade(lay(BOT, .93, 1385, H - 1449*.93), (1.08, 1.0, .88), .95)
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
d = (y - (930 - (x - W/2)*.16))/H*1.5 + (fbm(7) - .5)*.26 + (fbm(9, 3, 60) - .5)*.05
m = np.clip(.5 + d/.16, 0, 1); m = (m*m*(3 - 2*m))[..., None]
a = A*(1 - m) + B*m; seam = np.exp(-(d/.10)**2)[..., None]; sm = fbm(21, 6, 180)[..., None]
a = a*(1 - .42*seam) + seam*sm*np.array([.30, .27, .25])*.45 + seam*np.clip(sm - .5, 0, 1)*2*np.array([.55, .20, .05])*.5
a *= (1 - .45*np.clip(np.sqrt(((x - W/2)/W)**2*1.2 + ((y - H/2)/H)**2*1.4) - .28, 0, 1)**1.3)[..., None]
a *= (1 - .55*np.clip((y - 1640)/280, 0, 1)**1.4)[..., None]       # Platz für die Facebook-Leiste unten
def tl(s, n, tr):
    f = ImageFont.truetype(QB, n); D = ImageDraw.Draw(Image.new('L', (1, 1))); w = int(sum(D.textlength(c, font=f) for c in s) + tr*len(s)); T = Image.new('L', (w + 60, n*2), 0); D = ImageDraw.Draw(T); xx = 30
    for c in s: D.text((xx, 30), c, font=f, fill=255); xx += D.textlength(c, font=f) + tr
    return T.crop(T.getbbox())
def fit(s, w, tr):
    n = 300
    while tl(s, n, tr).width > w: n -= 2
    return tl(s, n, tr)
T1, T2 = fit('DER ZWEITE WELTKRIEG', 860, 9), fit('WOCHE 1', 860, 10); t = Image.new('L', (W, H), 0); y1 = 800
t.paste(T1, ((W - T1.width)//2, y1)); t.paste(T2, ((W - T2.width)//2, y1 + T1.height + 24)); print('Titel', y1, y1 + T1.height + 24 + T2.height)
t = np.asarray(t).astype(np.float32)/255; sh = cv2.GaussianBlur(np.roll(t, (6, 4), (0, 1)), (0, 0), 11); ha = cv2.GaussianBlur(t, (0, 0), 34)
a *= (1 - .60*np.clip(ha*1.6, 0, 1))[..., None]; a *= (1 - .75*np.clip(sh*1.3, 0, 1))[..., None]
k = np.clip((x - 110)/860, 0, 1)[..., None]; col = (1 - k)*np.array([.86, .92, 1.0]) + k*np.array([1.0, .95, .88]); a = a*(1 - t[..., None]) + col*t[..., None]
a += np.random.default_rng(3).normal(0, .014, (H, W))[..., None]
Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)).save(OUT, quality=94)
