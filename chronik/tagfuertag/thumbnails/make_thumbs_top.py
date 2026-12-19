# Woche 2: 12 Thumbnails nach dem Muster der meistgesehenen WW2-Videos auf YouTube (eigene Bilder, eigene Gestaltung).
# python3 make_thumbs_top.py GEO QB.otf FRAMES FLAGS OUT [NUMMERN]
import sys, os, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); CH = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'kod')); sys.path.insert(0, HERE)
from borders1939 import borders
from serie import serie
GEO, QB, FR, FLAGS, OUT = sys.argv[1:6]; ONLY = set(sys.argv[6:])
W, H = 1280, 720
WHITE, RED, IVORY, BLACK = (250, 248, 242), (220, 20, 60), (236, 232, 222), (12, 12, 14)
SERIF_B = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
SANS_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
B = borders(GEO)

def qb(n): return ImageFont.truetype(QB, n)
def tl(s, font, track=0):
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    wid = int(sum(d.textlength(c, font=font) for c in s) + track*(len(s) - 1))
    a, de = font.getmetrics(); T = Image.new('L', (wid + 60, a + de + 60), 0); dd = ImageDraw.Draw(T); xx = 30
    for c in s: dd.text((xx, 30), c, font=font, fill=255); xx += dd.textlength(c, font=font) + track
    return T.crop(T.getbbox())
def put(c, T, xy, col, shadow=235, blur=10, off=(4, 6), stroke=0):
    x0, y0 = int(xy[0]), int(xy[1])
    if stroke:
        st = T.filter(ImageFilter.MaxFilter(stroke*2 + 1)); mm = Image.new('L', c.size, 0); mm.paste(st, (x0 - 0, y0 - 0))
        # MaxFilter behält Größe: zentriert
        t = Image.new('RGBA', c.size, (0, 0, 0, 0)); t.putalpha(mm); c.alpha_composite(t)
    if shadow:
        mm = Image.new('L', c.size, 0); mm.paste(T, (x0 + off[0], y0 + off[1]))
        sh = Image.new('RGBA', c.size, (0, 0, 0, 0)); sh.putalpha(mm.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v*shadow//255)); c.alpha_composite(sh)
    t = Image.new('RGBA', c.size, col + (0,)); mm = Image.new('L', c.size, 0); mm.paste(T, (x0, y0)); t.putalpha(mm); c.alpha_composite(t)
def word(c, s, size, xy, col=WHITE, track=4, maxw=None, anchor='l', **k):
    while True:
        T = tl(s, qb(size), track)
        if maxw is None or T.width <= maxw or size < 20: break
        size -= 4
    x, y = xy
    if anchor == 'c': x = x - T.width/2
    if anchor == 'r': x = x - T.width
    put(c, T, (x, y), col, **k); return T, x
def toRGBA(a): return Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)).convert('RGBA')
def arr(im): return np.asarray(im.convert('RGB')).astype(np.float32)/255
def cover(im, w, h, cx=0.5, cy=0.5):
    s = max(w/im.width, h/im.height); im = im.resize((int(im.width*s + 1), int(im.height*s + 1)), Image.LANCZOS)
    x = int((im.width - w)*cx); y = int((im.height - h)*cy); return im.crop((x, y, x + w, y + h))
def noise(h, w, s, seed):
    r = np.random.default_rng(seed).random((h//s + 2, w//s + 2)).astype(np.float32)
    return cv2.resize(r, (w, h), interpolation=cv2.INTER_CUBIC)
def fbm(h, w, seed, o=5, base=128):
    out = 0; a = 1; tot = 0
    for i in range(o): out = out + a*noise(h, w, max(2, base >> i), seed + i); tot += a; a *= 0.5
    return out/tot
def vignette(a, k=0.7):
    h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    v = 1 - k*np.clip(np.sqrt(((x - w/2)/w)**2*1.3 + ((y - h/2)/h)**2*1.8) - 0.15, 0, 1)**1.4
    return a*v[..., None]
def grain(c, k=0.02):
    a = arr(c); a = a + np.random.default_rng(3).normal(0, k, a.shape[:2])[..., None]; return toRGBA(a)
def fire(h=H, w=W, seed=1, top=0.25):
    y = np.linspace(0, 1, h)[:, None]
    n = fbm(h, w, seed, 6, 160); n2 = fbm(h, w, seed + 9, 4, 40)
    hot = np.clip((y - top)*1.3 + (n - 0.55)*1.6 + (n2 - 0.5)*0.5, 0, 1)**1.6
    col = np.stack([np.clip(hot*1.9, 0, 1), np.clip(hot*1.5 - 0.45, 0, 1)*0.85, np.clip(hot*2.2 - 1.6, 0, 1)*0.6], -1)
    smoke = (1 - hot)[..., None]*fbm(h, w, seed + 20, 5, 220)[..., None]*0.22
    return col + smoke
def cut(name, h):
    p = os.path.join(HERE, name) if os.path.exists(os.path.join(HERE, name)) else os.path.join(CH, 'serie', 'thumbs_personen', name)
    im = Image.open(p).convert('RGBA'); bb = im.split()[3].getbbox(); im = im.crop(bb)
    s = h/im.height; return im.resize((int(im.width*s), h), Image.LANCZOS)
def paste_cut(c, im, xy, rim=None, glow=0):
    x, y = int(xy[0]), int(xy[1]); a = im.split()[3]
    sh = Image.new('RGBA', c.size, (0, 0, 0, 0)); m = Image.new('L', c.size, 0); m.paste(a, (x + 10, y + 8))
    sh.putalpha(m.filter(ImageFilter.GaussianBlur(16)).point(lambda v: v*200//255)); c.alpha_composite(sh)
    if rim:
        m = Image.new('L', c.size, 0); m.paste(a.filter(ImageFilter.MaxFilter(9)), (x, y))
        r = Image.new('RGBA', c.size, rim + (0,)); r.putalpha(m.filter(ImageFilter.GaussianBlur(glow or 8))); c.alpha_composite(r)
    t = Image.new('RGBA', c.size, (0, 0, 0, 0)); t.paste(im, (x, y), im); c.alpha_composite(t)
def frame(name): return Image.open(os.path.join(FR, name)).convert('RGB')
GIRL = os.path.join(HERE, 'quellen', 'Woche2_H_Bryan_0934_farbig_Boran.jpg')

# --------- Karte (flach)
def mapper(lon0, lon1, lat0, lat1, w, h):
    kx = math.cos(math.radians((lat0 + lat1)/2))
    sx = w/((lon1 - lon0)*kx); sy = h/(lat1 - lat0); s = min(sx, sy)
    ox = (w - (lon1 - lon0)*kx*s)/2; oy = (h - (lat1 - lat0)*s)/2
    return lambda lon, lat: (ox + (lon - lon0)*kx*s, oy + (lat1 - lat)*s)
def polys(geom, XY):
    for q in getattr(geom, 'geoms', [geom]):
        yield np.int32([XY(*c) for c in q.exterior.coords])
def mask(geom, XY, w, h, dil=0):
    m = np.zeros((h, w), np.uint8)
    for p in polys(geom, XY): cv2.fillPoly(m, [p], 255, cv2.LINE_AA)
    return m.astype(np.float32)/255
FLAGF = {'DE': 'Flag_of_Germany_(1935–1945).png', 'PL': 'Flag_of_Poland.png', 'SU': 'Flag_of_the_Soviet_Union_(1936–1955).png', 'FR': 'Flag_of_France.png',
         'GB': 'Flag_of_the_United_Kingdom.png', 'IT': 'Flag_of_Italy_(1861–1946).png', 'SK': 'Flag_of_Slovakia_(1939–1945).png', 'HU': 'Flag_of_Hungary_(1915–1918,_1919–1946).png',
         'RO': 'Flag_of_Romania.png', 'LT': 'Flag_of_Lithuania_(1918–1940).png', 'LV': 'Flag_of_Latvia.png', 'EE': 'Flag_of_Estonia.png', 'SE': 'Flag_of_Sweden.png', 'NO': 'Flag_of_Norway.png',
         'FI': 'Flag_of_Finland.png', 'DK': 'Flag_of_Denmark.png', 'NL': 'Flag_of_the_Netherlands.png', 'BE': 'Flag_of_Belgium.png', 'CH': 'Flag_of_Switzerland.png', 'ES': 'Flag_of_Spain_(1938–1945).png',
         'PT': 'Flag_of_Portugal.png', 'YU': 'Flag_of_the_Kingdom_of_Yugoslavia.png', 'BG': 'Flag_of_Bulgaria.png', 'GR': 'Flag_of_Greece_(1822-1978).png', 'TR': 'Flag_of_Turkey.png',
         'IE': 'Flag_of_Ireland.png', 'LU': 'Flag_of_Luxembourg.png', 'AL': 'Flag_of_Albania_(1939–1943).png', 'DZ': 'Flag_of_the_Free_City_of_Danzig.png'}
def flag_img(code, w, h):
    f = Image.open(os.path.join(FLAGS, FLAGF[code])).convert('RGB')
    if code in ('DE', 'AL'):
        # Hakenkreuz bzw. Wappen nicht zeigen: Scheibe weich verwischen
        a = np.asarray(f).astype(np.float32); fh, fw = a.shape[:2]
        cx = fw*(0.45 if code == 'DE' else 0.5); cy = fh/2; r = fh*(0.24 if code == 'DE' else 0.36)
        yy, xx = np.mgrid[0:fh, 0:fw]; m = np.clip(1 - (np.sqrt((xx - cx)**2 + (yy - cy)**2) - r)/(r*0.25), 0, 1)[..., None]
        bl = cv2.GaussianBlur(a, (0, 0), fh*0.08); f = Image.fromarray((a*(1 - m) + bl*m).astype(np.uint8))
    return f
def flagmap(XY, w, h, codes, sea=(0.10, 0.20, 0.32), land=(0.55, 0.55, 0.53), grey=False, borderw=3):
    a = np.ones((h, w, 3), np.float32)*np.array(sea)
    allm = np.zeros((h, w), np.float32)
    for k, g in B.items(): allm = np.maximum(allm, mask(g, XY, w, h))
    a = a*(1 - allm[..., None]) + allm[..., None]*np.array(land)
    for k in codes:
        m = mask(B[k], XY, w, h)
        ys, xs = np.nonzero(m > 0.5)
        if len(xs) == 0: continue
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); bw, bh = x1 - x0 + 1, y1 - y0 + 1
        f = flag_img(k, 0, 0).resize((bw, bh), Image.LANCZOS)
        tile = np.zeros((h, w, 3), np.float32); tile[y0:y1 + 1, x0:x1 + 1] = np.asarray(f).astype(np.float32)/255
        a = a*(1 - m[..., None]) + tile*m[..., None]
    e = np.zeros((h, w), np.uint8)
    for k, g in B.items():
        for p in polys(g, XY): cv2.polylines(e, [p], True, 255, borderw, cv2.LINE_AA)
    e = e.astype(np.float32)/255
    return a*(1 - 0.85*e[..., None]) + e[..., None]*0.08
def arrow(c, pts, col, width=26, head=60, outline=(0, 0, 0)):
    d = ImageDraw.Draw(c); pts = [tuple(map(float, p)) for p in pts]
    # glatte Kurve
    P = np.array(pts); t = np.linspace(0, 1, 60)
    if len(P) == 3: C = ((1 - t)**2)[:, None]*P[0] + (2*(1 - t)*t)[:, None]*P[1] + (t**2)[:, None]*P[2]
    else: C = (1 - t)[:, None]*P[0] + t[:, None]*P[-1]
    dvec = C[-1] - C[-4]; dvec = dvec/np.linalg.norm(dvec); n = np.array([-dvec[1], dvec[0]])
    body = C[:-6]; tip = C[-1] + dvec*head*0.4; base = C[-6]
    tri = [tuple(tip), tuple(base + n*head*0.75), tuple(base - n*head*0.75)]
    for wdt, colr in ((width + 10, outline), (width, col)):
        for i in range(len(body) - 1): d.line([tuple(body[i]), tuple(body[i + 1])], fill=colr + (255,), width=wdt)
        d.ellipse([body[0][0] - wdt/2, body[0][1] - wdt/2, body[0][0] + wdt/2, body[0][1] + wdt/2], fill=colr + (255,))
        if wdt == width + 10:
            big = [tuple(tip + dvec*8), tuple(base + n*(head*0.75 + 8) - dvec*5), tuple(base - n*(head*0.75 + 8) - dvec*5)]; d.polygon(big, fill=colr + (255,))
        else: d.polygon(tri, fill=colr + (255,))
def badge(c, x=40, y=40, size=46):
    T = tl('WOCHE 2', qb(size), 4); p = 10
    ImageDraw.Draw(c).rectangle([x, y, x + T.width + 2*p, y + T.height + 2*p], fill=RED + (255,)); put(c, T, (x + p, y + p), WHITE, shadow=0)

# ===================================================================== Varianten
def T01():   # nach Dhruv Rathee: Feuer, Anführer, Riesentitel, Gegenfigur hinter diagonaler Kante
    a = fire(seed=4, top=0.05); a = a*0.95
    c = toRGBA(a)
    pl = flag_img('PL', 0, 0).resize((520, 330)); pa = arr(pl)
    yy, xx = np.mgrid[0:330, 0:520]; off = (np.sin(xx/70)*14).astype(int)
    pa = np.stack([np.roll(pa[:, i], off[0, i], axis=0) for i in range(520)], 1)*(0.75 + 0.25*np.sin(xx/70)[..., None])
    c.alpha_composite(toRGBA(pa).rotate(8, expand=True, resample=Image.BICUBIC).resize((560, 400)), (330, 300)) if False else None
    rgt = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(rgt)
    d.polygon([(820, 0), (W, 0), (W, H), (700, H)], fill=(24, 24, 28, 255)); c.alpha_composite(rgt)
    ImageDraw.Draw(c).line([(820, 0), (700, H)], fill=WHITE + (255,), width=10)
    ch = cut('Teil1_Chamberlain_freigestellt.png', 560); paste_cut(c, ch, (W - ch.width + 40, H - ch.height))
    hi = cut('hitler_cut.png', 470); paste_cut(c, hi, (300, H - hi.height + 10), rim=(255, 200, 120), glow=10)
    T, x = word(c, 'POLEN', 150, (40, 30), WHITE, track=6, shadow=255)
    T2, x = word(c, 'ALLEIN', 150, (40, 185), WHITE, track=6, shadow=255)
    ImageDraw.Draw(c).rectangle([40, 185 + T2.height + 18, 40 + T2.width, 185 + T2.height + 34], fill=RED + (255,))
    return c

def T02():   # nach "FALL OF HITLER": Feuer + Flagge, Titel oben in zwei Farben, Figur links
    a = fire(seed=7, top=0.15)
    pl = arr(flag_img('PL', 0, 0).resize((700, 440)))
    yy, xx = np.mgrid[0:440, 0:700]
    shade = (0.7 + 0.3*np.sin(xx/60 + yy/200))[..., None]
    flag = pl*shade
    c = toRGBA(a)
    fl = toRGBA(flag).rotate(-6, expand=True, resample=Image.BICUBIC)
    m = fl.split()[3].point(lambda v: v*200//255); fl.putalpha(m)
    c.alpha_composite(fl, (560, 230))
    a = arr(c); a = a + fire(seed=11, top=0.55)*0.6; c = toRGBA(vignette(a, 0.5))
    hi = cut('Teil1_Hitler_freigestellt.png', 520); paste_cut(c, hi, (30, H - hi.height))
    word(c, 'WARSCHAU', 150, (W - 40, 26), WHITE, anchor='r', maxw=760)
    T = tl('HÄLT STAND', qb(110), 4); x = W - 40 - T.width - 24
    ImageDraw.Draw(c).rectangle([x, 182, W - 40, 182 + T.height + 28], fill=RED + (255,)); put(c, T, (x + 12, 196), WHITE, shadow=0)
    badge(c, W - 230, 360)
    return c

def T03():   # nach SPIEGEL TV: Archivbild, großes Datum, roter Rahmen
    bg = cover(frame('s339.png'), W, H, 0.5, 0.4); a = arr(bg)
    lum = a.mean(2, keepdims=True); a = lum*np.array([0.85, 0.92, 0.95]); a = vignette(a*0.8, 0.6)
    a[380:] *= np.linspace(1, 0.45, H - 380)[:, None, None]
    c = toRGBA(a); d = ImageDraw.Draw(c); d.rectangle([24, 24, W - 24, H - 24], outline=RED + (255,), width=5)
    d.rectangle([60, 60, 300, 120], fill=RED + (255,)); d.text((180, 90), 'WOCHE 2', font=ImageFont.truetype(SANS_B, 38), fill=WHITE, anchor='mm')
    f = ImageFont.truetype(SERIF_B, 100); T = Image.new('L', (W, 200), 0); ImageDraw.Draw(T).text((W/2, 100), '8. September 1939', font=f, fill=255, anchor='mm'); T = T.crop(T.getbbox())
    put(c, T, ((W - T.width)/2, 420), WHITE, shadow=255, blur=8)
    f2 = ImageFont.truetype(SERIF_B, 50); T2 = Image.new('L', (W, 120), 0); ImageDraw.Draw(T2).text((W/2, 60), 'Deutsche Panzer vor Warschau', font=f2, fill=255, anchor='mm'); T2 = T2.crop(T2.getbbox())
    put(c, T2, ((W - T2.width)/2, 420 + T.height + 26), WHITE, shadow=255, blur=6)
    return c

def T04():   # nach World at War: ein starkes Farbbild, fast kein Text
    c = cover(Image.open(GIRL).convert('RGB'), W, H, 0.25, 0.9).convert('RGBA')
    c = toRGBA(vignette(arr(c), 0.45)); serie(c, 2, qb, tl, put); return c

def T05():   # nach Best Documentary: zwei Gegner in Farbe, Rauch
    a = fbm(H, W, 30, 5, 260)[..., None]*np.array([0.42, 0.40, 0.38]) + 0.08
    a = vignette(a, 0.8); c = toRGBA(a)
    hi = cut('hitler_cut.png', 560); hi = ImageOps.mirror(hi) if False else hi
    rz = cut('rydz_cut.png', 700); rz = ImageOps.mirror(rz)
    paste_cut(c, rz, (W - rz.width + 60, H - rz.height + 120)); paste_cut(c, hi, (-30, H - hi.height + 30))
    word(c, 'POLEN', 120, (W/2 - 40, 40), WHITE, anchor='c')
    word(c, 'WEHRT SICH', 120, (W/2 - 40, 160), RED, anchor='c', shadow=255)
    serie(c, 2, qb, tl, put); return c

def T06():   # nach "World War II with Flags": Flaggenkarte
    XY = mapper(-10, 40, 35, 62, W, H)
    a = flagmap(XY, W, H, ['DE', 'PL', 'SU', 'FR', 'GB', 'IT', 'SK', 'HU', 'RO', 'LT', 'LV', 'EE', 'SE', 'NO', 'FI', 'DK', 'NL', 'BE', 'CH', 'ES', 'PT', 'YU', 'BG', 'GR', 'TR', 'IE', 'LU', 'AL', 'DZ'])
    a = vignette(a, 0.4); c = toRGBA(a)
    for code in ('FR', 'GB'):
        pass
    pts = [XY(14.0, 51.3), XY(17.5, 52.2), XY(20.6, 52.2)]; arrow(c, pts, (30, 30, 30), width=22, head=56, outline=WHITE)
    p = XY(21.0, 52.23); d = ImageDraw.Draw(c); d.ellipse([p[0] - 16, p[1] - 16, p[0] + 16, p[1] + 16], fill=WHITE + (255,), outline=BLACK + (255,), width=5)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([0, 0, W, 150], fill=(0, 0, 0, 170)); c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(40)))
    word(c, '8. BIS 14. SEPTEMBER 1939', 74, (W/2, 34), WHITE, anchor='c', maxw=1200)
    serie(c, 2, qb, tl, put); return c

def T07():   # nach "Army Sizes": graue Karte, Figuren, Zahlen/Wörter groß
    XY = mapper(-5, 30, 42, 58, W, H)
    a = flagmap(XY, W, H, [], sea=(0.62, 0.70, 0.78), land=(0.78, 0.78, 0.76), borderw=2)
    for k, col in (('DE', (0.35, 0.35, 0.35)), ('PL', (0.80, 0.35, 0.33)), ('FR', (0.40, 0.55, 0.85)), ('GB', (0.40, 0.55, 0.85))):
        m = mask(B[k], XY, W, H); a = a*(1 - m[..., None]) + m[..., None]*np.array(col)
    c = toRGBA(a); d = ImageDraw.Draw(c)
    def man(x, y, col, s=1.0):
        d.ellipse([x - 7*s, y - 22*s, x + 7*s, y - 8*s], fill=col); d.rounded_rectangle([x - 10*s, y - 7*s, x + 10*s, y + 18*s], 4, fill=col)
    fx, fy = XY(2.5, 48.8)
    for i in range(5):
        for j in range(4): man(fx - 90 + i*36, fy - 40 + j*46, (25, 55, 140, 255))
    gx, gy = XY(8.2, 50.6)
    for i in range(2): man(gx + i*36, gy, (30, 30, 30, 255))
    for p0, p1, p2 in (((11.5, 51.0), (15.5, 52.5), (19.0, 52.3)), ((12.5, 53.6), (16.5, 54.0), (19.4, 53.0))):
        arrow(c, [XY(*p0), XY(*p1), XY(*p2)], (30, 30, 30), width=18, head=46, outline=WHITE)
    sx, sy = XY(6.6, 49.2); d.ellipse([sx - 46, sy - 46, sx + 46, sy + 46], fill=RED + (255,), outline=WHITE + (255,), width=6)
    T = tl('STOPP', qb(26), 1); put(c, T, (sx - T.width/2, sy - T.height/2), WHITE, shadow=0)
    T = tl('FRANKREICH', qb(96), 4); T2 = tl('WARTET', qb(96), 4)
    ImageDraw.Draw(c).rectangle([0, 0, T.width + 80, T.height + T2.height + 70], fill=WHITE + (255,))
    put(c, T, (40, 26), BLACK, shadow=0); ImageDraw.Draw(c).rectangle([30, 40 + T.height, 50 + T2.width, 54 + T.height + T2.height], fill=RED + (255,))
    put(c, T2, (40, 47 + T.height), WHITE, shadow=0)
    serie(c, 2, qb, tl, put); return c

def T08():   # nach Historigraph: dunkles Infografik-Blau, wenige Formen, große Wörter
    a = np.ones((H, W, 3), np.float32)*np.array([0.07, 0.12, 0.24]); y, x = np.mgrid[0:H, 0:W]
    a = a + 0.08*np.exp(-(((x - 640)/500)**2 + ((y - 400)/300)**2))[..., None]; c = toRGBA(a)
    XY = mapper(10, 32, 46, 57, 900, 620); ox, oy = 190, 90
    m = mask(B['PL'], XY, 900, 620); pl = np.zeros((620, 900, 3), np.float32)
    ys, xs = np.nonzero(m > 0.5); mid = (ys.min() + ys.max())/2
    pl[:] = np.where((np.arange(620) < mid)[:, None, None], np.array([0.97, 0.97, 0.97]), np.array([0.86, 0.08, 0.24]))
    al = Image.fromarray((m*255).astype(np.uint8)); pim = toRGBA(pl); pim.putalpha(al)
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gm = Image.new('L', (W, H), 0); gm.paste(al.filter(ImageFilter.MaxFilter(15)), (ox, oy)); gl = Image.new('RGBA', (W, H), (255, 255, 255, 0)); gl.putalpha(gm.filter(ImageFilter.GaussianBlur(18)).point(lambda v: v*120//255)); c.alpha_composite(gl)
    c.alpha_composite(pim, (ox, oy))
    P = lambda lon, lat: (XY(lon, lat)[0] + ox, XY(lon, lat)[1] + oy)
    arrow(c, [P(11.0, 51.5), P(14.0, 52.6), P(18.4, 52.2)], (25, 25, 30), width=26, head=64, outline=WHITE)
    # Osten: gestrichelt, Fragezeichen
    d = ImageDraw.Draw(c); a0, a1 = np.array(P(31.5, 52.0)), np.array(P(26.6, 52.2))
    for t in np.linspace(0, 1, 7)[:-1]:
        p = a0 + (a1 - a0)*t; q = a0 + (a1 - a0)*(t + 0.09); d.line([tuple(p), tuple(q)], fill=(200, 40, 50, 255), width=18)
    so = flag_img('SU', 0, 0).resize((110, 55)); c.alpha_composite(so.convert('RGBA'), (W - 150, 330))
    for i, k in enumerate(('GB', 'FR')):
        f = flag_img(k, 0, 0).resize((150, 76)).convert('RGBA'); c.alpha_composite(f, (60 + i*170, 560))
    word(c, '?', 120, (400, 520), WHITE)
    word(c, 'WER HILFT', 112, (W - 40, 30), WHITE, anchor='r')
    word(c, 'POLEN?', 112, (W - 40, 150), (255, 80, 100), anchor='r', shadow=255)
    badge(c, 40, 40, 40); return c

def T09():   # nach Simple History: Bild + breites Titelband unten
    p = os.path.join(HERE, 'cine', 'Woche2_cine3_Orbit_1280.jpg')
    im = Image.open(p).convert('RGB'); a = arr(im); c = toRGBA(a)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).rectangle([0, 470, W, H], fill=(8, 8, 10, 255)); c.alpha_composite(ov)
    ImageDraw.Draw(c).rectangle([0, 470, W, 478], fill=RED + (255,))
    word(c, 'POLEN KÄMPFT ALLEIN', 118, (W/2, 520), WHITE, anchor='c', maxw=1200)
    word(c, 'WOCHE 2', 54, (W - 36, 36), WHITE, anchor='r')
    return c

def T10():   # nach Armchair Historian: Flaggenkarte + Pfeile + Figur rechts
    XY = mapper(9, 30, 47, 57, 1000, H)
    a = flagmap(XY, 1000, H, ['PL'], sea=(0.25, 0.38, 0.52), land=(0.62, 0.62, 0.60))
    m = mask(B['DE'], XY, 1000, H); yy, xx = np.mgrid[0:H, 0:1000]; hatch = (((xx + yy)//14) % 2).astype(np.float32)
    a = a*(1 - m[..., None]) + m[..., None]*np.array([0.28, 0.28, 0.30])*(1 - 0.25*hatch[..., None])
    full = np.zeros((H, W, 3), np.float32); full[:, :1000] = a; full[:, 1000:] = a[:, -1:]
    c = toRGBA(full)
    for p0, p1, p2 in (((15.0, 51.0), (18.5, 51.2), (20.6, 51.95)), ((20.5, 54.0), (21.5, 53.2), (21.05, 52.45))):
        arrow(c, [XY(*p0), XY(*p1), XY(*p2)], WHITE, width=24, head=60, outline=(20, 20, 20))
    p = XY(21.0, 52.23); d = ImageDraw.Draw(c)
    st = [(p[0] + 30*math.cos(math.radians(-90 + i*36))*(1 if i % 2 == 0 else 0.45), p[1] + 30*math.sin(math.radians(-90 + i*36))*(1 if i % 2 == 0 else 0.45)) for i in range(10)]
    d.polygon(st, fill=RED + (255,), outline=WHITE + (255,))
    T = tl('WARSCHAU', qb(34), 3); put(c, T, (p[0] - T.width/2, p[1] + 34), WHITE, shadow=255, blur=4)
    rz = cut('rydz_cut.png', 760); paste_cut(c, rz, (W - rz.width + 120, H - rz.height + 170), rim=(255, 255, 255), glow=6)
    word(c, 'WARSCHAU', 120, (40, 30), WHITE)
    word(c, 'HÄLT STAND', 120, (40, 150), WHITE)
    serie(c, 2, qb, tl, put); return c

def T11():   # nach "Poland's last message": reiner Text auf der Flagge
    a = np.zeros((H, W, 3), np.float32); a[:H//2] = 0.97; a[H//2:] = np.array([0.86, 0.08, 0.24]); c = toRGBA(a)
    f = ImageFont.truetype(SANS_B, 118)
    for i, (s, col) in enumerate((('Wo bleibt', (20, 30, 80)), ('die Hilfe', (20, 30, 80)), ('für Polen?', (250, 250, 250)))):
        T = Image.new('L', (W, 200), 0); ImageDraw.Draw(T).text((10, 100), s, font=f, fill=255, anchor='lm'); T = T.crop(T.getbbox())
        put(c, T, (40, (60, 200, 460)[i]), col, shadow=0)
    badge(c, W - 230, 40, 40); return c

def T12():   # Zitat-Thumbnail: Moskau gratuliert
    bg = cover(frame('s323.png'), W, H, 0.5, 0.6); a = arr(bg).mean(2, keepdims=True)*np.array([1.0, 0.55, 0.45])*0.8
    a = vignette(a, 0.6); c = toRGBA(a)
    so = flag_img('SU', 0, 0).resize((300, 150)).convert('RGBA'); c.alpha_composite(so, (W - 340, 40))
    word(c, 'MOSKAU', 150, (40, 200), WHITE)
    word(c, 'GRATULIERT', 120, (40, 360), RED, shadow=255)
    f = ImageFont.truetype(SERIF_B, 34); T = Image.new('L', (W, 100), 0)
    ImageDraw.Draw(T).text((10, 50), '„Meine Glückwünsche und Grüße.“  Molotow, 9.9.1939', font=f, fill=255, anchor='lm'); T = T.crop(T.getbbox())
    put(c, T, (44, 520), IVORY, shadow=255, blur=6)
    serie(c, 2, qb, tl, put); return c

V = [T01, T02, T03, T04, T05, T06, T07, T08, T09, T10, T11, T12]
for i, fn in enumerate(V, 1):
    if ONLY and str(i) not in ONLY: continue
    c = grain(fn(), 0.015); c.convert('RGB').save(f'{OUT}/Woche2_T{i:02d}_1280.jpg', quality=93); print(i, flush=True)
