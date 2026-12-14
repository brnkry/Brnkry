# Intro: Erde aus dem All, Annäherung, Fokus Polen. Ohne Sprecher.
import sys, os, math, numpy as np, cv2, subprocess
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
from globe import Globe
WK = sys.argv[1]; MODE = sys.argv[2] if len(sys.argv) > 2 else 'test'
FPS, DUR = 30, 17.0
FONT = f'{WK}/fonts/Quarterback.otf'; STAMP = f'{WK}/fonts/QuarterbackStamp.otf'
TXT = (236, 236, 232); COOL = (168, 186, 204)
def ss(a, b, t):  # smootherstep
    x = min(max((t-a)/(b-a), 0), 1); return x*x*x*(x*(6*x-15)+10)
def lerp(a, b, k): return a + (b-a)*k
def cam(t):
    # Anflug: Höhe logarithmisch, Drehung läuft aus
    k = ss(0.0, 15.5, t)
    alt = math.exp(lerp(math.log(9.0), math.log(0.36), k))
    # Drehung: anfangs gleichmäßige Rotation, die sanft auf Polen einläuft
    rot = ss(0.0, 13.5, t)
    lon = lerp(-95, 19.6, rot) 
    lat = lerp(12, 51.6, ss(1.5, 14.0, t))
    return lon, lat, 1+alt
def state(t):
    lon, lat, D = cam(t)
    flags = ss(6.8, 10.2, t)*0.92
    dim = ss(11.2, 13.8, t)
    flat = ss(9.0, 14.0, t)*0.75
    return dict(lon0=lon, lat0=lat, D=D, flags=flags, dim=dim, flat=flat, focus={'PL': 1.0}, lift=dim)
G = None
def text_layer(t, W, H, g, st):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    # Titel: Datum, langsam aufziehende Laufweite, weiches Einblenden
    a = ss(2.2, 3.6, t)*(1-ss(7.6, 8.6, t))
    if a > 0:
        f = ImageFont.truetype(FONT, 104)
        s = '1. SEPTEMBER 1939'; track = lerp(10, 22, ss(2.2, 8.6, t))
        ws = [d.textlength(c, font=f) for c in s]; tw = sum(ws) + track*(len(s)-1)
        x = W/2 - tw/2; y = H*0.74
        for c, w in zip(s, ws):
            d.text((x, y), c, font=f, fill=TXT+(int(255*a),), anchor='ls'); x += w + track
        f2 = ImageFont.truetype(FONT, 34); a2 = ss(3.4, 4.6, t)*(1-ss(7.6, 8.6, t))
        s2 = 'EUROPA AM MORGEN DES KRIEGES'
        ws = [d.textlength(c, font=f2) for c in s2]; tr = 9; tw = sum(ws)+tr*(len(s2)-1); x = W/2-tw/2
        for c, w in zip(s2, ws):
            d.text((x, y+58), c, font=f2, fill=COOL+(int(235*a2),), anchor='ls'); x += w + tr
    # Ortsmarke Polen
    a3 = ss(12.6, 13.8, t)
    if a3 > 0:
        p = g.project(19.4, 52.1, st['lon0'], st['lat0'], st['D'])
        if p:
            f = ImageFont.truetype(FONT, 92)
            d.text((p[0]+3, p[1]+4), 'POLEN', font=f, fill=(0, 0, 0, int(150*a3)), anchor='mm')
            d.text(p, 'POLEN', font=f, fill=TXT+(int(255*a3),), anchor='mm')
    # Weichzeichnen beim Einblenden (filmischer)
    blur = (1-ss(2.2, 3.4, t))*6 if t < 3.6 else 0
    if blur > 0.3: lay = lay.filter(ImageFilter.GaussianBlur(blur))
    return lay
def frame(i):
    global G
    if G is None: G = Globe(WK)
    t = i/FPS; st = state(t)
    img = G.render(**st)
    # Licht-Bloom auf dem Atmosphärenrand
    bl = cv2.GaussianBlur(np.clip(img-0.55, 0, 1), (0, 0), 14)
    img = np.clip(img + bl*0.6, 0, 1)
    # Vignette + leichtes Korn
    H, W = img.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx-W/2)/(W/2))**2 + ((yy-H/2)/(H/2))**2)
    img = img*(1-0.35*np.clip(r-0.55, 0, 1)[..., None])
    rng = np.random.default_rng(i)
    img = np.clip(img + rng.normal(0, 0.012, img.shape[:2])[..., None], 0, 1)
    # Einblenden aus Schwarz in den ersten 0.8 s (Sterne sind schon da)
    img = img*(0.25+0.75*ss(0, 0.8, t))
    im = Image.fromarray((img*255).astype(np.uint8)).convert('RGBA')
    im.alpha_composite(text_layer(t, W, H, G, st))
    return np.array(im.convert('RGB'))
if __name__ == '__main__':
    if MODE == 'test':
        ts = [float(x) for x in sys.argv[3].split(',')]
        with Pool(4) as p:
            for t, fr in zip(ts, p.map(frame, [int(t*FPS) for t in ts])):
                Image.fromarray(fr).save(f'{WK}/t_{t:05.2f}.jpg', quality=90)
    else:
        n = int(DUR*FPS); out = sys.argv[3]
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        with Pool(4) as p:
            for k, fr in enumerate(p.imap(frame, range(n), chunksize=2)):
                ff.stdin.write(fr.tobytes())
                if k % 30 == 0: print(f'{k}/{n}', flush=True)
        ff.stdin.close(); ff.wait(); print('done', out)
