# Eine Minute vor ... | Folge 2: 20. Juli 1944, Wolfsschanze. Bild + Ton, 1080x1920, 30 fps.
# Vor der Explosion: gezeichneter Lageplan der Baracke (kein Filmmaterial vorhanden); danach Wochenschau Nr. 725 (27.7.1944).
# python3 juli20.py ARCH(Wochenschau 725) AUDDIR(voice/amb/fire(=Explosion)/tick .raw f32 48k mono) MUSIC_A MUSIC_B TW1 QB WORK OUT_MP4
import sys, os, json, subprocess, numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
HCUT = '../tagfuertag/thumbnails/hitler_cut.png'
ARCH, AUD, MUSA, MUSB, TW1, QB, WORK, OUT = sys.argv[1:9]
W, H, FPS, SR = 1080, 1920, 30, 48000
IV, RED, GR = (236, 232, 222), (178, 22, 34), (150, 148, 142)
os.makedirs(WORK, exist_ok=True)

# ---------- Zeitachse aus den Wortzeiten (words.json der Aufnahme) ----------
WS = [w for w in json.load(open(f'{AUD}/words.json'))['words'] if w['type'] == 'word' and not w['text'].startswith('[') and w['end'] > 0.2]
def widx(txt, n=0):
    k = [i for i, w in enumerate(WS) if w['text'] == txt]; return k[n]
def WT(txt, n=0): return WS[widx(txt, n)]['start']
def WTE(txt, n=0): return WS[widx(txt, n)]['end']
_vo = np.fromfile(f'{AUD}/voice.raw', np.float32)
_en = np.sqrt(np.convolve(_vo ** 2, np.ones(480) / 480, 'same'))
_db = 20 * np.log10(np.sqrt((_vo[:len(_vo) // 480 * 480].reshape(-1, 480) ** 2).mean(1)) + 1e-9)   # 10-ms-Pegel
def quiet(t0, t1):
    """Schnittpunkt zwischen zwei Wörtern: Mitte der längsten echten Stille. Die Wortzeiten der Transkription
    sind am Satzende oft zu spät (Ende = Beginn des nächsten Worts), daher großzügig vor t0 suchen."""
    a, b = max(0, int((t0 - 0.8) * 100)), int((t1 + 0.02) * 100)
    sil = _db[a:b] < _db.max() - 50
    best, cur, bi = 0, 0, None
    for i, q in enumerate(sil):
        cur = cur + 1 if q else 0
        if cur > best: best, bi = cur, i
    if best >= 5: return (a + bi - best / 2 + 0.5) / 100
    i0, i1 = int(t0 * SR), max(int(t0 * SR) + 1, int(t1 * SR)); return (i0 + int(np.argmin(_en[i0:i1]))) / SR
def is_end(w): return w['text'].endswith(('.', '?', ':')) and not w['text'][:-1].replace(':', '').isdigit()
i_min, i_zehn, i_sek, i_licht, i_dann = widx('Minute.'), widx('zehn') - 1, widx('Sekunden.'), widx('entfernt.'), widx('Dann')
TS = WS[i_min]['start']
T0 = TS + 60
pre = [i for i in range(i_min, i_zehn) if is_end(WS[i])]
G = (T0 - 10 - WS[i_zehn]['start']) / len(pre)
CUTS = [(quiet(WS[i]['end'], WS[i + 1]['start']), G) for i in pre]
E9 = 2.4
E10 = (T0 + 1.3) - (WS[i_dann]['start'] + G * len(pre) + E9)
if E10 < 0.6: E9 += E10 - 0.6; E10 = 0.6
CUTS += [(quiet(WS[i_sek]['end'], WS[i_sek + 1]['start']), E9), (quiet(WS[i_licht]['end'], WS[i_licht + 1]['start']), E10)]
VOICE_LEN = len(_vo) / SR
def V(t): return t + sum(g for c, g in CUTS if c <= t)
DUR = V(WS[-1]['end']) + 1.4
NF = int(DUR * FPS)
print('G', round(G, 3), 'E9', round(E9, 2), 'E10', round(E10, 2), 'Noch zehn ->', round(V(WS[i_zehn]['start']), 2), '(soll', T0 - 10, ')  Dann ->', round(V(WT('Dann')), 2), '(soll', T0 + 1.3, ')  Dauer', round(DUR, 2))
assert G > 0.3, 'Sprecher zu langsam für 50 s'

# ---------- Einstellungen (Video-Start, Video-Ende, Quelle-Start, Zoom0, Zoom1, cx, cy) ----------
PLAN = -1.0
HIT = -2.0
SH = [(0.0, 4.3, 95.6, 1.00, 1.07, .5, .5),
      (4.3, V(WT('Holzbaracke')) - 0.8, 104.7, 1.02, 1.09, .45, .5),
      (V(WT('Holzbaracke')) - 0.8, V(WT('Adolf')) - 0.1, PLAN, 1, 1, .5, .5),
      (V(WT('Adolf')) - 0.1, V(WT('General')) - 0.15, HIT, 1, 1, .5, .5),
      (V(WT('General')) - 0.15, V(WT('Doch')) - 0.1, PLAN, 1, 1, .5, .5),
      (V(WT('Doch')) - 0.1, V(WT('Mussolini')) - 0.15, 69.0, 1.00, 1.06, .55, .5),
      (V(WT('Mussolini')) - 0.15, V(WT('Stauffenberg', 0)) - 0.1, 79.3, 1.04, 1.10, .5, .45),
      (V(WT('Stauffenberg', 0)) - 0.1, T0, PLAN, 1, 1, .5, .5),
      (T0, T0 + 4.4, 40.3, 1.00, 1.08, .5, .5),
      (T0 + 4.4, V(WT('überlebt')) - 0.1, 45.45, 1.04, 1.10, .5, .5),
      (V(WT('überlebt')) - 0.1, V(WT('Vier')) - 0.1, 91.25, 1.00, 1.05, .92, .4),
      (V(WT('Vier')) - 0.1, V(WT('derselben')) - 0.4, 52.6, 1.02, 1.08, .5, .5),
      (V(WT('derselben')) - 0.4, DUR + 0.1, 60.5, 1.00, 1.06, .5, .5)]
SRC_END = {95.6: 99.9, 104.7: 108.2, 69.0: 78.9, 79.3: 83.5, 40.3: 45.3, 45.45: 47.85, 91.25: 93.7, 52.6: 56.9, 60.5: 67.5}
def extract(k):
    v0, v1, s0 = SH[k][:3]
    if s0 < 0: return None
    s1 = SRC_END[s0]
    n = int(np.ceil((v1 - v0) * FPS)) + 2
    sp = min(1.0, (s1 - s0) / (v1 - v0))
    p = f'{WORK}/sh{k:02d}.raw'
    if not os.path.exists(p):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(s0), '-t', str(s1 - s0), '-i', ARCH,
                        '-vf', f'crop=1440:1080:240:0,scale=1200:900,setpts=PTS/{sp:.4f},fps={FPS},format=gray', '-frames:v', str(n),
                        '-f', 'rawvideo', p], check=True)
    return p

# ---------- Texte ----------
def at(t): return V(t)
LY = 1150                        # Textmitte über Filmbildern
LP = 1430                        # Textmitte unter dem Lageplan
LAB = [  # (start, ende, [(text, größe, farbe)], y)
    (at(WT('24')), at(WT('Adolf')) - 0.15, [('24 MÄNNER', 150, IV)], LP),
    (at(WT('Adolf')), at(WT('General')) - 0.2, [('ADOLF HITLER', 120, IV)], LP),
    (at(WT('General')), at(WT('Unter')) - 0.15, [('LAGEVORTRAG', 52, GR), ('OSTFRONT', 130, IV)], LP),
    (at(WT('Kilogramm')) - 0.3, at(WTE('läuft.')) + 0.4, [('1 KG SPRENGSTOFF', 120, IV), ('DER ZEITZÜNDER LÄUFT', 46, GR)], LP),
    (at(WT('Oberst')), at(WTE('Telefonat.')) + 0.3, [('OBERST', 48, GR), ('CLAUS SCHENK', 100, IV), ('GRAF VON STAUFFENBERG', 74, IV)], LP),
    (at(WT('Geplant')), at(WT('Doch')) - 0.15, [('2 LADUNGEN GEPLANT', 92, IV)], LP),
    (at(WT('Doch')), at(WT('Mussolini')) - 0.2, [('BESPRECHUNG', 52, GR), ('30 MINUTEN FRÜHER', 92, IV)], LY),
    (at(WT('Mussolini')), at(WTE('wird.')) + 0.4, [('BENITO MUSSOLINI', 100, IV), ('AM NACHMITTAG ERWARTET', 46, GR)], LY),
    (at(WT('nur')), at(WT('Zwischen')) - 0.15, [('NUR 1 LADUNG SCHARF', 92, IV)], LP),
    (at(WT('massiver')) - 0.2, at(WTE('Tischsockel.')) + 0.5, [('MASSIVER TISCHSOCKEL', 92, IV), ('ZWISCHEN TASCHE UND HITLER', 46, GR)], LP),
    (at(WT('200')), T0 - 0.4, [('200 METER', 150, IV), ('VON DER BARACKE ENTFERNT', 46, GR)], LP),
    (at(WT('überlebt')) - 0.3, at(WTE('Verletzungen.')) + 0.3, [('HITLER', 96, IV), ('LEICHT VERLETZT', 60, GR)], LY),
    (at(WT('Vier')), at(WTE('Folgen.')) + 0.3, [('4 TOTE', 150, IV), ('AN DEN FOLGEN DES ANSCHLAGS', 46, GR)], LY),
    (at(WT('derselben')) - 0.3, DUR + 1, [('21. JULI 1944, NACHTS', 52, GR), ('BENDLERBLOCK, BERLIN', 92, IV), ('STAUFFENBERG ERSCHOSSEN', 56, GR)], LY),
]
# keine Überlappung: jede Tafel ist weg, bevor die nächste kommt
LAB = [(a, min(b, LAB[i + 1][0] - 0.12) if i + 1 < len(LAB) else b, it, y) for i, (a, b, it, y) in enumerate(LAB)]
MAXW = 760                       # rechts frei für Like/Kommentar-Knöpfe
CARD = [('WOLFSSCHANZE, OSTPREUSSEN', 58, IV, WT('Wolfsschanze,'), WTE('Ostpreußen,')), ('20. JULI 1944', 110, IV, WT('20.'), WTE('1944,')),
        ('12:41 UHR', 62, GR, WT('12:41'), WTE('Uhr.') - 0.3)]
CARD_END = at(WTE('Minute.')) + 0.5

_f = {}
def F(s):
    if s not in _f: _f[s] = ImageFont.truetype(QB, s)
    return _f[s]
def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)

def lines(d, items, y, a, rise=0):
    prev = None
    for txt, s, c in items:
        while s > 30 and d.textlength(txt, font=F(s)) > MAXW: s -= 4
        if prev: y += prev * 0.62 + s * 0.62
        al = int(255 * a)
        d.text((W / 2 + 3, y + 4 + rise), txt, font=F(s), fill=(0, 0, 0, int(al * 0.8)), anchor='mm')
        d.text((W / 2, y + rise), txt, font=F(s), fill=c + (al,), anchor='mm')
        prev = s

_cache = {}
def src_frame(k, i):
    p = extract(k)
    if k not in _cache:
        if len(_cache) > 1: _cache.pop(min(_cache))
        _cache[k] = np.fromfile(p, np.uint8).reshape(-1, 900, 1200)
    a = _cache[k]; return a[min(i, len(a) - 1)]

YY = np.arange(H)[:, None].astype(np.float32); XX = np.arange(W)[None, :].astype(np.float32)
FADE = np.clip((YY - 540) / 300, 0, 1) ** 1.4
VIG = np.clip(1 - 0.45 * (((XX - W / 2) / (W * .75)) ** 2 + ((YY - 1150) / (H * .6)) ** 2), 0, 1)
TEXTSHADE = None

# ---------- Lageplan (Weltkoordinaten in Metern), realistischer Look ----------
# Lagebaracke schematisch: Raum 12,5 x 5 m, schwerer Eichentisch mit zwei Sockeln, Tür links. Hitler Mitte Längsseite,
# rechts von ihm der Sockel, dahinter die Tasche. Keine exakte Rekonstruktion, nur Anordnung (so im Text: "Zwischen der Tasche und Hitler steht ein massiver Tischsockel").
# Texturen (Wald, Kies, Dach, Dielen, Eichentisch, Karten) werden einmal vorberechnet; Figuren von oben mit Schatten;
# leichte Perspektive (Kamera schräg von oben) und Tiefenunschärfe oben. Nur Grautöne, Akzente rot und weiß.
from PIL import ImageFilter
PW, PH = 1080, 1380                  # Bildbereich
IW, IH = 1400, 1560                  # Leinwand vor der Perspektive
RD = (196, 34, 40); WH = (236, 232, 222)
ROOM = (0.0, 0.0, 12.5, 5.0); TABLE = (3.4, 1.85, 9.1, 3.15); PLINTHS = [(4.2, 1.95, 4.6, 3.05), (8.0, 1.95, 8.4, 3.05)]
HITLER, GENERAL, CASE = (5.9, 3.6), (5.15, 3.6), (8.75, 2.85)
DOOR, STAUF0 = (0.0, 4.2), (8.9, 3.65)
_men = [HITLER, GENERAL] + [(x, 3.6) for x in (4.4, 6.65, 7.4, 8.15)] + [(x, 1.4) for x in (3.8, 4.55, 5.3, 6.05, 6.8, 7.55, 8.3, 9.05)] \
       + [(2.85, 2.2), (2.85, 2.9), (9.65, 2.15), (9.65, 2.85)] + [(x, 4.35) for x in (4.9, 5.75, 6.95, 7.8, 9.4, 10.6)]
MEN = _men[:24]
ANG = np.radians(134); RDIR = (np.cos(ANG), np.sin(ANG))
_rng = np.random.default_rng(20)

def vnoise(h, w, sy, sx, rng):
    a = rng.normal(0, 1, (h // sy + 3, w // sx + 3)).astype(np.float32)
    return np.asarray(Image.fromarray(a, 'F').resize((w // sx * sx + 3 * sx, h // sy * sy + 3 * sy), Image.BICUBIC))[:h, :w]

# --- Außen: 8 px/m ---
EX0, EY0, EPX = -300.0, -220.0, 8
EW, EH = 540 * EPX, 540 * EPX
def _road_d(x, y):   # Abstand zur Straße (von der Tür nach links unten)
    px, py = x - DOOR[0], y - DOOR[1]; u = px * RDIR[0] + py * RDIR[1]
    if u < 0: return np.hypot(px, py)
    return abs(px * RDIR[1] - py * RDIR[0])
BUNKERS = [(38, -42, 22, 13), (-62, -48, 16, 24), (58, 52, 15, 9), (-150, -20, 24, 14), (110, -120, 18, 18), (-40, 150, 20, 12), (150, 90, 14, 22)]
def _ext():
    g = 36 + 8 * vnoise(EH, EW, 48, 48, _rng) + 5 * vnoise(EH, EW, 6, 6, _rng)
    yy, xx = np.mgrid[0:EH, 0:EW].astype(np.float32); wx = xx / EPX + EX0; wy = yy / EPX + EY0
    # Lichtung und Straße (Kies)
    cl = np.clip(np.minimum.reduce([wx + 14, 27 - wx, wy + 10, 15 - wy]) / 4, 0, 1)
    px, py = wx - DOOR[0], wy - DOOR[1]; u = px * RDIR[0] + py * RDIR[1]
    rd = np.where(u < 0, np.hypot(px, py), np.abs(px * RDIR[1] - py * RDIR[0]))
    road = np.clip((2.6 - rd) / 1.2, 0, 1)
    grav = 92 + 7 * vnoise(EH, EW, 4, 4, _rng)
    g = g * (1 - np.maximum(cl, road)) + grav * np.maximum(cl, road)
    del yy, xx, wx, wy, px, py, u, rd
    img = Image.fromarray(g.clip(0, 255).astype(np.uint8), 'L')
    def E(x, y): return ((x - EX0) * EPX, (y - EY0) * EPX)
    # Schatten: Bäume, Bunker, Baracke
    sh = Image.new('L', (EW, EH), 0); ds = ImageDraw.Draw(sh)
    trees = []
    while len(trees) < 4100:
        x, y = _rng.uniform(-305, 245), _rng.uniform(-225, 325)
        if -16 < x < 29 and -12 < y < 17: continue
        if _road_d(x, y) < 6: continue
        if any(bx - 3 < x < bx + bw + 3 and by - 3 < y < by + bh + 3 for bx, by, bw, bh in BUNKERS): continue
        trees.append((x, y, _rng.uniform(3.0, 6.5)))
    trees.sort(key=lambda q: q[1])
    for x, y, r in trees:
        a, b = E(x + 0.45 * r - r, y + 0.6 * r - r); c, e = E(x + 0.45 * r + r, y + 0.6 * r + r); ds.ellipse([a, b, c, e], fill=255)
    for bx, by, bw, bh in BUNKERS + [(0, 0, 12.5, 5.0)]:
        ds.rectangle([E(bx + 0.9, by + 1.2), E(bx + bw + 0.9, by + bh + 1.2)], fill=255)
    sh = np.asarray(sh.filter(ImageFilter.GaussianBlur(7))).astype(np.float32) / 255
    g = np.asarray(img).astype(np.float32) * (1 - 0.55 * sh)
    img = Image.fromarray(g.clip(0, 255).astype(np.uint8), 'L'); d = ImageDraw.Draw(img)
    # Bunker: Betondach
    for bx, by, bw, bh in BUNKERS:
        d.rectangle([E(bx, by), E(bx + bw, by + bh)], fill=118)
        d.rectangle([E(bx + 0.6, by + 0.6), E(bx + bw - 0.6, by + bh - 0.6)], fill=128)
    # Baracke: Dachpappe in Bahnen, First in der Mitte
    d.rectangle([E(-0.3, -0.3), E(12.8, 5.3)], fill=104)
    for yb in np.arange(-0.3, 5.3, 0.9): d.line([E(-0.3, yb), E(12.8, yb)], fill=92, width=1)
    d.rectangle([E(-0.3, -0.3), E(12.8, 2.5)], fill=None)
    # Baumkronen: mehrere Klumpen, Licht von links oben
    for x, y, r in trees:
        base = _rng.uniform(62, 88)
        for _ in range(6):
            ox, oy = _rng.uniform(-0.45, 0.45) * r, _rng.uniform(-0.45, 0.45) * r; rr = r * _rng.uniform(0.42, 0.62)
            d.ellipse([E(x + ox - rr, y + oy - rr), E(x + ox + rr, y + oy + rr)], fill=int(base - 14))
            rh = rr * 0.62
            d.ellipse([E(x + ox - rr * 0.3 - rh, y + oy - rr * 0.3 - rh), E(x + ox - rr * 0.3 + rh, y + oy - rr * 0.3 + rh)], fill=int(base + 8))
    a = np.asarray(img.filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32)
    a += 9 * vnoise(EH, EW, 2, 2, _rng) + 5 * _rng.normal(0, 1, a.shape)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), 'L')
EXT = _ext()

# --- Nah: 40 px/m (Kies, Dach scharf) ---
MX0, MY0, MPX = -30.0, -25.0, 40
MW, MH = 75 * MPX, 60 * MPX
def _mid():
    a = np.asarray(EXT.resize((MW, MH), Image.BICUBIC, box=((MX0 - EX0) * EPX, (MY0 - EY0) * EPX, (MX0 + 75 - EX0) * EPX, (MY0 + 60 - EY0) * EPX))).astype(np.float32)
    a += 7 * vnoise(MH, MW, 2, 2, _rng) + 4 * vnoise(MH, MW, 10, 10, _rng)
    img = Image.fromarray(a.clip(0, 255).astype(np.uint8), 'L'); d = ImageDraw.Draw(img)
    def M(x, y): return ((x - MX0) * MPX, (y - MY0) * MPX)
    d.rectangle([M(-0.3, -0.3), M(12.8, 5.3)], fill=106)
    for yb in np.arange(-0.3, 5.3, 0.9):
        d.rectangle([M(-0.3, yb), M(12.8, yb + 0.06)], fill=86)
    d.rectangle([M(-0.3, 2.42), M(12.8, 2.58)], fill=126)
    d.rectangle([M(-0.3, -0.3), M(12.8, 2.42)], outline=None)
    a = np.asarray(img).astype(np.float32)
    rr = (slice(int((-0.3 - MY0) * MPX), int((5.3 - MY0) * MPX)), slice(int((-0.3 - MX0) * MPX), int((12.8 - MX0) * MPX)))
    a[rr] += 6 * vnoise(a[rr].shape[0], a[rr].shape[1], 3, 30, _rng)
    yy = np.arange(MH)[:, None] / MPX + MY0; xx = np.arange(MW)[None, :] / MPX + MX0
    al = np.clip(np.minimum.reduce([np.broadcast_to(xx - MX0, (MH, MW)), np.broadcast_to(MX0 + 75 - xx, (MH, MW)),
                                    np.broadcast_to(yy - MY0, (MH, MW)), np.broadcast_to(MY0 + 60 - yy, (MH, MW))]) / 5, 0, 1)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), 'L'), Image.fromarray((al * 255).astype(np.uint8), 'L')
MID, MIDA = _mid()

# --- Innen: 160 px/m ---
IX0, IY0, IPX = -0.15, -0.15, 160
IWt, IHt = int(12.8 * IPX), int(5.3 * IPX)
def _int():
    def I(x, y): return ((x - IX0) * IPX, (y - IY0) * IPX)
    h, w = IHt, IWt
    # Dielen längs
    a = np.zeros((h, w), np.float32); pw_ = int(0.19 * IPX)
    grain = 5 * vnoise(h, w, 2, 90, _rng) + 3 * vnoise(h, w, 1, 25, _rng)
    for r0 in range(0, h, pw_):
        a[r0:r0 + pw_] = _rng.uniform(78, 96)
        a[r0:r0 + 2] -= 22
        x = -_rng.uniform(0, 3) * IPX
        while x < w:
            x += _rng.uniform(2.2, 4.2) * IPX
            if 0 < x < w: a[r0:r0 + pw_, int(x):int(x) + 2] -= 18
    a += grain
    # Licht durch die Fenster (Nordwand)
    L = Image.new('L', (w, h), 0); dl = ImageDraw.Draw(L)
    for wx in (1.5, 3.5, 5.5, 7.5, 9.5, 11.5):
        dl.polygon([I(wx - 0.55, 0), I(wx + 0.55, 0), I(wx + 1.0, 2.3), I(wx - 0.1, 2.3)], fill=255)
    a += 30 * np.asarray(L.filter(ImageFilter.GaussianBlur(28))).astype(np.float32) / 255
    img = Image.fromarray(a.clip(0, 255).astype(np.uint8), 'L')
    # Schatten des Tisches
    S_ = Image.new('L', (w, h), 0); ImageDraw.Draw(S_).rectangle([I(TABLE[0] + 0.1, TABLE[1] + 0.14), I(TABLE[2] + 0.16, TABLE[3] + 0.22)], fill=255)
    sa = np.asarray(S_.filter(ImageFilter.GaussianBlur(14))).astype(np.float32) / 255
    a = np.asarray(img).astype(np.float32) * (1 - 0.6 * sa)
    # Tischplatte Eiche
    x0, y0 = map(int, I(TABLE[0], TABLE[1])); x1, y1 = map(int, I(TABLE[2], TABLE[3]))
    tw, th = x1 - x0, y1 - y0
    top = 104 + 9 * vnoise(th, tw, 2, 70, _rng) + 4 * vnoise(th, tw, 1, 12, _rng)
    for yb in range(0, th, int(0.33 * IPX)): top[yb:yb + 2] -= 20
    top[:3] += 30; top[:, :3] += 22; top[-4:] -= 30; top[:, -4:] -= 26
    a[y0:y1, x0:x1] = top
    img = Image.fromarray(a.clip(0, 255).astype(np.uint8), 'L'); d = ImageDraw.Draw(img)
    # Karten auf dem Tisch
    for mx, my, mw, mh, rot in [(4.3, 2.05, 1.25, 0.85, -3), (5.75, 2.0, 1.5, 0.95, 2), (7.4, 2.1, 1.1, 0.8, -6), (6.4, 2.55, 0.9, 0.55, 8)]:
        m = Image.new('L', (int(mw * IPX), int(mh * IPX)), 200); dm = ImageDraw.Draw(m)
        for k in range(1, 6): dm.line([(k * m.width / 6, 0), (k * m.width / 6, m.height)], fill=176, width=1)
        for k in range(1, 4): dm.line([(0, k * m.height / 4), (m.width, k * m.height / 4)], fill=176, width=1)
        for _ in range(2):
            pts = [(_rng.uniform(0, m.width), _rng.uniform(0, m.height))]
            for _ in range(8): pts.append((pts[-1][0] + _rng.uniform(10, 30), pts[-1][1] + _rng.normal(0, 6)))
            dm.line(pts, fill=150, width=2)
        dm.rectangle([0, 0, m.width - 1, m.height - 1], outline=150, width=2)
        mk = Image.new('L', m.size, 255)
        m = m.rotate(rot, Image.BICUBIC, expand=True); mk = mk.rotate(rot, Image.BICUBIC, expand=True)
        px_, py_ = I(mx, my); img.paste(70, (int(px_ + 10), int(py_ + 12)), mk.filter(ImageFilter.GaussianBlur(6)).point(lambda v: v * 0.35))
        img.paste(m, (int(px_), int(py_)), mk)
    # Wände mit Fenstern und Tür
    t_ = int(0.15 * IPX)
    al = Image.new('L', (w, h), 255)
    d.rectangle([0, 0, w, t_], fill=150); d.rectangle([0, h - t_, w, h], fill=150); d.rectangle([0, 0, t_, h], fill=150); d.rectangle([w - t_, 0, w, h], fill=150)
    for wx in (1.5, 3.5, 5.5, 7.5, 9.5, 11.5):
        d.rectangle([I(wx - 0.55, -0.12), I(wx + 0.55, 0.0)], fill=205); d.line([I(wx, -0.12), I(wx, 0.0)], fill=120, width=3)
    d.rectangle([I(-0.15, DOOR[1] - 0.45), I(0.0, DOOR[1] + 0.45)], fill=88)
    d.line([I(0.0, DOOR[1] - 0.45), I(0.85, DOOR[1] - 0.15)], fill=60, width=6)
    a = np.asarray(img).astype(np.float32)
    # Innenschatten an den Wänden
    yy = np.arange(h)[:, None]; xx = np.arange(w)[None, :]
    dist = np.minimum(np.minimum(yy - t_, h - t_ - yy), np.minimum(xx - t_, w - t_ - xx)).astype(np.float32)
    a *= np.where(dist > 0, 1 - 0.35 * np.exp(-dist / 25), 1)
    return Image.merge('LA', (Image.fromarray(a.clip(0, 255).astype(np.uint8), 'L'), al))
INT = _int()

# --- Figuren von oben (Blick nach oben = Norden), 160 px/m ---
def _man(kind):
    S2 = 2; n = int(0.95 * IPX) * S2; c = n / 2; k = IPX * S2
    im = Image.new('LA', (n, n), (0, 0)); d = ImageDraw.Draw(im)
    def e(cx, cy, rx, ry, f): d.ellipse([c + cx * k - rx * k, c + cy * k - ry * k, c + cx * k + rx * k, c + cy * k + ry * k], fill=f)
    e(0.06, 0.08, 0.27, 0.15, (0, 70))                           # Schatten (weich)
    e(-0.21, -0.05, 0.065, 0.13, (78, 255)); e(0.21, -0.05, 0.065, 0.13, (78, 255))   # Arme nach vorn
    d.rounded_rectangle([c - 0.25 * k, c - 0.1 * k, c + 0.25 * k, c + 0.1 * k], radius=0.1 * k, fill=(98, 255))   # Schultern
    d.rounded_rectangle([c - 0.21 * k, c - 0.09 * k, c + 0.12 * k, c - 0.01 * k], radius=0.04 * k, fill=(116, 255))
    if kind == 'hitler':
        e(0, -0.02, 0.095, 0.105, (40, 255)); e(-0.025, -0.05, 0.045, 0.04, (62, 255))
    else:
        e(0, -0.115, 0.075, 0.035, (30, 255))                      # Mützenschirm
        e(0, -0.02, 0.115, 0.115, (150, 255)); e(0, -0.02, 0.085, 0.085, (132, 255)); e(-0.025, -0.045, 0.04, 0.035, (165, 255))
    im = im.resize((n // S2, n // S2), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32); a[..., 1] = np.asarray(im.split()[1].filter(ImageFilter.GaussianBlur(0.6)))
    return Image.fromarray(a.astype(np.uint8), 'LA')
SPR = {k: _man(k) for k in ('man', 'hitler')}
def _face(mx, my):
    tx = min(max(mx, TABLE[0] + 0.3), TABLE[2] - 0.3); ty = 2.5
    return np.degrees(np.arctan2(ty - my, tx - mx))
MSPR = []
for i, (mx, my) in enumerate(MEN):
    ang = _face(mx, my)       # Sprite schaut nach -y (Norden = -90°); Drehung gegen den Uhrzeigersinn in PIL
    MSPR.append(SPR['hitler' if i == 0 else 'man'].rotate(-(ang + 90), Image.BICUBIC))
STSPR = SPR['man']

i_er = widx('Er'); T_ER = V(WS[i_er]['start'])
T_DOOR = T_ER + 3.0; T_200 = V(WT('200'))
def stauf_pos(t):
    """Weg: vom Platz zur Tür, dann hinaus; nach 200 m (bei '200') steht er etwa dort."""
    if t < T_ER: return STAUF0
    if t < T_DOOR:
        u = ease((t - T_ER) / (T_DOOR - T_ER)); return (STAUF0[0] + (DOOR[0] + 0.4 - STAUF0[0]) * u, STAUF0[1] + (DOOR[1] - STAUF0[1]) * u)
    u = min(1.0, (t - T_DOOR) / (T_200 - T_DOOR)); u = 1 - (1 - u) ** 1.3
    d = 200 * u
    return (DOOR[0] + d * RDIR[0], DOOR[1] + d * RDIR[1])
i_noch = [i for i, w in enumerate(WS) if w['text'] == 'Noch'][1]
T_NZ = V(WS[i_noch]['start'])
T_HB = V(WT('Holzbaracke'))
CAM = [(T_HB - 0.8, 6.25, 2.5, 7.0), (T_HB + 0.9, 6.25, 2.5, 70), (V(WT('24')) + 0.4, 6.25, 2.5, 82),
       (V(WT('Unter')) - 0.2, 6.25, 2.5, 82), (V(WT('Unter')) + 0.9, 7.9, 2.8, 165), (V(WT('Oberst')) - 0.4, 7.9, 2.8, 175),
       (V(WT('Oberst')) + 0.5, 5.6, 2.7, 80), (V(WT('Doch')), 6.25, 2.7, 86),
       (V(WT('Stauffenberg', 0)) - 0.1, 6.6, 2.7, 96), (V(WT('Zwischen')) - 0.3, 6.9, 2.8, 104), (V(WT('Zwischen')) + 0.8, 7.2, 3.0, 150),
       (T_NZ - 0.2, 7.2, 3.0, 158), (T_NZ + 1.7, -68, 70, 3.6), (T0 + 1, -70, 66, 3.75)]
def cam(t):
    if t <= CAM[0][0]: return CAM[0][1:]
    for (t0, x0, y0, s0), (t1, x1, y1, s1) in zip(CAM, CAM[1:]):
        if t <= t1:
            u = ease((t - t0) / (t1 - t0)) if t1 - t0 < 4 else (t - t0) / (t1 - t0)
            ls = np.log(s0) + (np.log(s1) - np.log(s0)) * u
            w = (1 / np.exp(ls) - 1 / s0) / (1 / s1 - 1 / s0) if abs(s1 - s0) > 1e-6 else u
            return x0 + (x1 - x0) * w, y0 + (y1 - y0) * w, float(np.exp(ls))
    return CAM[-1][1:]

# --- Perspektive: Ausgabe -> Leinwand ---
def _coeffs(src, dst):
    A = []; B = []
    for (x, y), (u, v) in zip(src, dst):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; B += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(B, float))
_OUT = [(0, 0), (PW, 0), (0, PH), (PW, PH)]
_IN = [(0, 0), (IW, 0), ((IW - PW) / 2, IH), ((IW + PW) / 2, IH)]
CO = _coeffs(_OUT, _IN)              # out -> in (für PIL)
CI = _coeffs(_IN, _OUT)              # in -> out
def _ap(c, x, y):
    w = c[6] * x + c[7] * y + 1; return ((c[0] * x + c[1] * y + c[2]) / w, (c[3] * x + c[4] * y + c[5]) / w)
ICY = _ap(CO, PW / 2, 540)[1]        # Leinwandzeile, die im Bild bei y=470 landet
DOFM = (np.clip((420 - np.arange(PH)) / 420, 0, 1) ** 1.6)[:, None, None].astype(np.float32)

def _sample(tex, X0, Y0, px, cx, cy, s, can, alpha=1.0, amask=None):
    wx0, wy0 = cx - IW / 2 / s, cy - ICY / s; wx1, wy1 = cx + IW / 2 / s, cy + (IH - ICY) / s
    tw, th = tex.size; tx0, ty0, tx1, ty1 = X0, Y0, X0 + tw / px, Y0 + th / px
    ax0, ay0, ax1, ay1 = max(wx0, tx0), max(wy0, ty0), min(wx1, tx1), min(wy1, ty1)
    if ax1 <= ax0 or ay1 <= ay0 or alpha <= 0: return
    cx0, cy0 = int(np.floor((ax0 - wx0) * s)), int(np.floor((ay0 - wy0) * s)); cx1, cy1 = int(np.ceil((ax1 - wx0) * s)), int(np.ceil((ay1 - wy0) * s))
    cx1, cy1 = min(cx1, IW), min(cy1, IH)
    if cx1 - cx0 < 1 or cy1 - cy0 < 1: return
    box = ((cx0 / s + wx0 - X0) * px, (cy0 / s + wy0 - Y0) * px, (cx1 / s + wx0 - X0) * px, (cy1 / s + wy0 - Y0) * px)
    box = (max(0, box[0]), max(0, box[1]), min(tw, box[2]), min(th, box[3]))
    part = tex.resize((cx1 - cx0, cy1 - cy0), Image.BILINEAR, box=box)
    if part.mode == 'LA': m = part.split()[1]; part = part.split()[0]
    elif amask is not None: m = amask.resize((cx1 - cx0, cy1 - cy0), Image.BILINEAR, box=box)
    else: m = Image.new('L', part.size, 255)
    if alpha < 1: m = m.point(lambda v: int(v * alpha))
    can.paste(part, (cx0, cy0), m)

_pf = {}
def PF(s):
    if s not in _pf: _pf[s] = ImageFont.truetype(QB, s)
    return _pf[s]
def _tag(d, x, y, txt, sz, a, col=WH, bar=None):
    f = PF(sz); L = d.textlength(txt, font=f); pad = sz * 0.45
    x = min(max(x, L / 2 + pad + 20), PW - 170 - L / 2 - pad)
    d.rounded_rectangle([x - L / 2 - pad, y - sz * 0.62, x + L / 2 + pad, y + sz * 0.62], radius=sz * 0.3, fill=(10, 10, 10, int(190 * a)))
    if bar: d.rectangle([x - L / 2 - pad, y + sz * 0.62 - 5, x + L / 2 + pad, y + sz * 0.62], fill=bar + (int(255 * a),))
    d.text((x, y), txt, font=f, fill=col + (int(255 * a),), anchor='mm')

def plan_rgb(t):
    cx, cy, s = cam(t)
    def P(x, y): return ((x - cx) * s + IW / 2, (y - cy) * s + ICY)
    def O(x, y): return _ap(CI, *P(x, y))
    can = Image.new('L', (IW, IH), 40)
    _sample(EXT, EX0, EY0, EPX, cx, cy, s, can)
    if s > 9: _sample(MID, MX0, MY0, MPX, cx, cy, s, can, alpha=min(1, (s - 9) / 6), amask=MIDA)
    ra = float(np.clip((np.log(34) - np.log(s)) / (np.log(34) - np.log(14)), 0, 1))
    ia = 1 - ra
    if ia > 0:
        _sample(INT, IX0, IY0, IPX, cx, cy, s, can, alpha=ia)
        # Figuren
        t24 = V(WT('24')) - 0.4
        for i, (mx, my) in enumerate(MEN):
            ta_ = t24 + i * 0.05
            if t < ta_: continue
            al = min(1, (t - ta_) / 0.25) * ia
            sp_ = MSPR[i]; n = max(4, int(sp_.width * s / IPX))
            sp2 = sp_.resize((n, n), Image.BILINEAR); a_ = sp2.split()[1]
            if al < 1: a_ = a_.point(lambda v: int(v * al))
            x, y = P(mx, my); can.paste(sp2.split()[0], (int(x - n / 2), int(y - n / 2)), a_)
        if t < T_DOOR + 0.6:
            sp = stauf_pos(t); mv = t >= T_ER
            ang = np.degrees(np.arctan2(DOOR[1] - STAUF0[1], DOOR[0] + 0.4 - STAUF0[0])) if mv else _face(*STAUF0)
            sp_ = STSPR.rotate(-(ang + 90), Image.BICUBIC); n = max(4, int(sp_.width * s / IPX))
            sp2 = sp_.resize((n, n), Image.BILINEAR); x, y = P(*sp)
            fa = ia * (1 - np.clip((t - T_DOOR) / 0.5, 0, 1))
            can.paste(sp2.split()[0], (int(x - n / 2), int(y - n / 2)), sp2.split()[1].point(lambda v: int(v * fa)))
    out = can.convert('RGB').transform((PW, PH), Image.PERSPECTIVE, tuple(CO), Image.BICUBIC)
    a = np.asarray(out).astype(np.float32)
    bl = np.asarray(out.resize((PW // 6, PH // 6), Image.BILINEAR).resize((PW, PH), Image.BILINEAR)).astype(np.float32)
    a = a * (1 - DOFM) + bl * DOFM
    a = a * np.array([1.0, 0.99, 0.965], np.float32)
    out = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA')
    L = Image.new('RGBA', (PW, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    def rad(x, y, r): p = O(x, y); q = O(x + r, y); return p, abs(q[0] - p[0])
    if ia > 0.05:
        # Sockel (Röntgenblick) ab "Zwischen"
        tz = V(WT('Zwischen')) - 0.3
        if t >= tz:
            q = min(1, (t - tz) / 0.4); pul = 0.75 + 0.25 * np.sin((t - tz) * 6)
            for k, (a_, b_, c_, e_) in enumerate(PLINTHS):
                if k == 0: continue
                poly = [O(a_, b_), O(c_, b_), O(c_, e_), O(a_, e_)]
                d.polygon(poly, fill=WH + (int(70 * q * pul * ia),), outline=WH + (int(255 * q * ia),))
            p = O(8.2, 3.05); _tag(d, p[0], p[1] + 46, 'SOCKEL', 30, q * ia)
        # Tasche
        tc = V(WT('Aktentasche.')) - 0.1
        if t >= tc:
            q = min(1, (t - tc) / 0.3) * ia; pul = 0.6 + 0.4 * np.sin(t * 8)
            poly = [O(CASE[0] - 0.24, CASE[1] - 0.11), O(CASE[0] + 0.24, CASE[1] - 0.11), O(CASE[0] + 0.24, CASE[1] + 0.11), O(CASE[0] - 0.24, CASE[1] + 0.11)]
            d.polygon(poly, fill=(38, 30, 26, int(255 * q)), outline=RD + (int(255 * q),))
            d.line([O(CASE[0] - 0.08, CASE[1] - 0.11), O(CASE[0] - 0.08, CASE[1] - 0.18), O(CASE[0] + 0.08, CASE[1] - 0.18), O(CASE[0] + 0.08, CASE[1] - 0.11)], fill=(38, 30, 26, int(255 * q)), width=4)
            p, r = rad(CASE[0], CASE[1], 0.42); r = r * (1 + 0.15 * pul)
            d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], outline=RD + (int(200 * q),), width=4)
            if t < V(WT('Zwischen')) - 0.3: _tag(d, p[0], p[1] - r - 34, 'AKTENTASCHE', 30, q, bar=RD)
        # General
        tg0, tg1 = V(WT('General')) - 0.1, V(WT('Unter')) - 0.1
        if tg0 <= t < tg1 + 0.3:
            q = min(1, (t - tg0) / 0.3) * (1 - np.clip((t - tg1) / 0.3, 0, 1)) * ia
            p, r = rad(*GENERAL, 0.36)
            d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], outline=WH + (int(220 * q),), width=4)
            _tag(d, p[0] - 30, p[1] - r - 30, 'GENERAL', 30, q)
        # Hitler: weißer Ring und gut lesbarer Name
        th_ = V(WT('Adolf')) - 0.1
        if t >= th_:
            q = min(1, (t - th_) / 0.3) * ia
            p, r = rad(*HITLER, 0.38)
            d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], outline=WH + (int(255 * q),), width=5)
            _tag(d, p[0] + 30, p[1] + r + 40, 'HITLER', 40, q)
        # Stauffenberg drinnen
        if V(WT('Oberst')) - 0.1 <= t < T_DOOR + 0.6:
            q = min(1, (t - V(WT('Oberst')) + 0.1) / 0.3) * ia * (1 - np.clip((t - T_DOOR) / 0.5, 0, 1))
            p, r = rad(*stauf_pos(t), 0.38)
            d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], outline=RD + (int(255 * q),), width=5)
            _tag(d, p[0], p[1] - r - 36, 'STAUFFENBERG', 34, q, bar=RD)
    # Weg draußen, Marker, Maßlinie
    if t > T_DOOR:
        n = 80; pts = [O(*stauf_pos(T_DOOR + (t - T_DOOR) * i / n)) for i in range(n + 1)]
        for i in range(0, n, 2): d.line([pts[i], pts[i + 1]], fill=RD + (230,), width=5)
        if t >= T_DOOR + 0.3 and t < T0:
            p = pts[-1]; q = min(1, (t - T_DOOR - 0.3) / 0.4)
            d.ellipse([p[0] - 15, p[1] - 15, p[0] + 15, p[1] + 15], outline=RD + (int(255 * q),), width=5)
            d.ellipse([p[0] - 6, p[1] - 6, p[0] + 6, p[1] + 6], fill=WH + (int(255 * q),))
            if t >= T_NZ: _tag(d, p[0], p[1] + 52, 'STAUFFENBERG', 34, q, bar=RD)
    if T_200 - 0.1 <= t < T0:
        q = min(1, (t - T_200 + 0.1) / 0.6); a_ = O(*DOOR); b_ = O(*stauf_pos(t))
        d.line([a_, (a_[0] + (b_[0] - a_[0]) * q, a_[1] + (b_[1] - a_[1]) * q)], fill=WH + (235,), width=4)
    if ra > 0.3 and t >= T_NZ - 0.2 and t < T0:
        p = O(6.25, 2.5); q = min(1, (t - T_NZ) / 0.5)
        _tag(d, p[0], p[1] - 44, 'LAGEBARACKE', 30, q)
    # Ladungen (Bildschirm): 2 geplant, 1 scharf
    tg = V(WT('Geplant')); tn = V(WT('nur'))
    show = (tg - 0.1 <= t < V(WT('Doch')) - 0.1) or (V(WT('Stauffenberg', 0)) - 0.1 <= t < V(WT('Zwischen')) - 0.2)
    if show:
        q = min(1, (t - tg + 0.1) / 0.3) if t < V(WT('Doch')) else 1.0
        d.rectangle([0, 0, PW, PH], fill=(0, 0, 0, int(110 * q)))
        for k, x in enumerate((420, 660)):
            y = 700; dead = k == 1 and t >= tn
            col = (110, 106, 100) if dead else WH
            d.rounded_rectangle([x - 90, y - 52, x + 90, y + 52], radius=10, fill=(26, 25, 23, int(255 * q)), outline=col + (int(255 * q),), width=5)
            for j in range(3): d.rounded_rectangle([x - 70 + j * 48, y - 34, x - 34 + j * 48, y + 34], radius=6, fill=col + (int(140 * q),))
            d.line([x + 60, y - 52, x + 76, y - 78], fill=col + (int(255 * q),), width=4)
            if dead:
                u = min(1, (t - tn) / 0.3)
                d.line([x - 100, y - 62, x - 100 + 200 * u, y - 62 + 124 * u], fill=RD + (255,), width=10)
                if u >= 1: d.line([x + 100, y - 62, x - 100, y + 62], fill=RD + (255,), width=10)
    out.alpha_composite(L)
    return np.asarray(out.convert('RGB')).astype(np.float32)

# --- Hitler-Bild (freigestellt, schwarzweiß) über abgedunkeltem Lageplan ---
_HC = Image.open(HCUT).convert('RGBA')
_hl = Image.merge('RGBA', (*[_HC.convert('L').point(lambda v: int(min(255, max(0, (v - 128) * 1.15 + 124))))] * 3, _HC.split()[3]))
HC_H = 1240; HCI = _hl.resize((int(_hl.width * HC_H / _hl.height), HC_H), Image.LANCZOS)
_HB = {}
def hitler_rgb(t, t0, t1):
    u = (t - t0) / (t1 - t0)
    if t0 not in _HB:
        base = Image.fromarray(plan_rgb(t0).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))
        _HB[t0] = np.asarray(base).astype(np.float32) * 0.32
    b = _HB[t0]
    sc = 1.0 + 0.06 * u; im = HCI.resize((int(HCI.width * sc), int(HCI.height * sc)), Image.BILINEAR)
    x = int(PW + 60 - im.width + 40 * (1 - u)); y = PH - im.height + 40
    can = Image.fromarray(b.clip(0, 255).astype(np.uint8)).convert('RGBA')
    sh = Image.new('RGBA', can.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 160), (x - 18, y + 10), im.split()[3])
    can.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18))); can.alpha_composite(im, (x, y))
    a = np.asarray(can.convert('RGB')).astype(np.float32) * np.array([1.0, 0.99, 0.965], np.float32)
    return a

XF = 0.45                        # Überblendung zwischen Einstellungen (nicht bei 0)
def shot_a(k, t, fi, sx, sy, rng, fl):
    v0, v1, s0, z0, z1, cx, cy = SH[k]
    u = (t - v0) / (v1 - v0)
    if s0 == PLAN: return plan_rgb(t) * (1 + rng.normal(0, 0.008)) + rng.normal(0, 4, (1380, W))[..., None]
    if s0 == HIT: return hitler_rgb(t, v0, v1) + rng.normal(0, 5, (1380, W))[..., None]
    g = src_frame(k, int((t - v0) * FPS)).astype(np.float32)
    z = z0 + (z1 - z0) * ease(u * 0.9 + 0.05)
    hh = int(1380 * z); ww = int(640 * hh / 480)
    im = Image.fromarray(g.astype(np.uint8)).resize((ww, hh), Image.BICUBIC)
    x = int((ww - W) * cx) + sx; y = int((hh - 1380) * cy) + sy
    x = min(max(x, 0), ww - W); y = min(max(y, 0), hh - 1380)
    a = np.asarray(im.crop((x, y, x + W, y + 1380))).astype(np.float32)
    a = ((a - 118) * 1.12 + 112) * fl + rng.normal(0, 7, a.shape)
    return np.stack([a, a * 0.985, a * 0.95], -1)

def frame(fi):
    t = fi / FPS
    k = max(j for j, s in enumerate(SH) if s[0] <= t)
    v0, v1, s0, z0, z1, cx, cy = SH[k]
    u = (t - v0) / (v1 - v0)
    plan = s0 < 0
    z = z0 + (z1 - z0) * ease(u * 0.9 + 0.05)
    # Erschütterung beim Feuer
    sx = sy = 0
    if T0 <= t < T0 + 0.7:
        amp = 18 * (1 - (t - T0) / 0.7); rng = np.random.default_rng(fi); sx, sy = rng.integers(-amp, amp + 1, 2)
    rng = np.random.default_rng(fi + 7)
    fl = 1 + rng.normal(0, 0.018)
    a = shot_a(k, t, fi, sx, sy, rng, fl)
    if k > 0 and t - v0 < XF and abs(v0 - T0) > 0.01:
        w_ = ease((t - v0) / XF); a = a * w_ + shot_a(k - 1, t, fi, sx, sy, rng, fl) * (1 - w_)
    can = np.zeros((H, W, 3), np.float32); can[540:] = a
    can *= (FADE * VIG)[..., None]
    # Abdunkelung hinter Text
    act = [l for l in LAB if l[0] - 0.05 <= t <= l[1]]
    if (t < CARD_END) or act:
        yc = 1390 if t < CARD_END else act[0][3] + 40
        m = np.clip(1 - np.abs(YY - yc) / 330, 0, 1) ** 1.5 * (0.45 if plan else 0.65)
        can *= (1 - m)[..., None]
    # Weißblitz bei 0
    if T0 <= t < T0 + 0.12: can = can * 0.3 + 255 * 0.7
    img = Image.fromarray(np.clip(can, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    # Zähler
    s = 60 if t < TS else max(0, 60 - int(np.floor(t - TS)))
    red = s <= 10 and t >= TS
    col = RED if red else IV
    ph = (t - TS) % 1 if TS <= t < T0 else 1
    sc = 1 + 0.05 * (1 - ease(ph / 0.25)) if TS + 1 <= t < T0 + 0.25 else 1
    d.text((W / 2, 150), 'EINE MINUTE VOR', font=F(38), fill=GR, anchor='mm')
    txt = '01:00' if s == 60 else f'00:{s:02d}'
    d.text((W / 2, 300), txt, font=F(int(210 * sc)), fill=col, anchor='mm')
    x0, x1, yb = 150, 930, 440
    for i in range(60):
        xx = x0 + (x1 - x0) * i / 59; big = i % 10 == 0
        if i < s - 1 or (i == s - 1 and t < TS): c = col
        elif i == s - 1:
            q = 1 - ease((ph - 0.6) / 0.4); c = tuple(int(60 + (cc - 60) * q) for cc in col)
        else: c = (60, 60, 60)
        hgt = 14 if big else 8
        d.line([(xx, yb - hgt), (xx, yb + hgt)], fill=c, width=4 if big else 3)
    # Schreibmaschinen-Tafel
    if t < CARD_END:
        a_ = 1 - ease((t - (CARD_END - 0.5)) / 0.5)
        y = 1290; prev = None; cur = None
        for txt, sz, c, ta, tb in CARD:
            if prev: y += prev * 0.62 + sz * 0.62
            n = int(len(txt) * min(max((t - ta) / (tb - ta), 0), 1))
            if n > 0:
                part = txt[:n]
                L = d.textlength(txt, font=F(sz)); x0_ = W / 2 - L / 2
                d.text((x0_ + 3, y + 4), part, font=F(sz), fill=(0, 0, 0), anchor='lm')
                d.text((x0_, y), part, font=F(sz), fill=tuple(int(v * a_) for v in c), anchor='lm')
                if n < len(txt) or (ta <= t): cur = (x0_ + d.textlength(part, font=F(sz)) + 10, y, sz)
            prev = sz
        if cur and int(t * 2.2) % 2 == 0 and a_ > 0.5:
            d.rectangle([cur[0], cur[1] - cur[2] * 0.35, cur[0] + 10, cur[1] + cur[2] * 0.35], fill=IV)
    # Faktentexte
    if act:
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        for t1, t2, items, y in act:
            a_ = ease((t - t1) / 0.22) * (1 - ease((t - (t2 - 0.3)) / 0.3))
            lines(dl, items, y, a_, rise=int(14 * (1 - ease((t - t1) / 0.3))))
        img = Image.alpha_composite(img.convert('RGBA'), lay).convert('RGB')
    return np.asarray(img)

def render_chunk(args):
    c, f0, f1 = args
    p = f'{WORK}/part{c:02d}.mp4'
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                           '-pix_fmt', 'yuv420p', p], stdin=subprocess.PIPE)
    for fi in range(f0, f1):
        pr.stdin.write(frame(fi).tobytes())
    pr.stdin.close(); pr.wait()
    return p

# ---------- Ton ----------
def breath_gate(v, below=24.0, hold=0.08, pre=0.03, minlen=0.06, ramp=0.025):
    """Atemgeräusche entfernen: 10-ms-Pegel; alles, was mehr als `below` dB unter dem typischen
    Wortpegel liegt und länger als `minlen` dauert, wird stumm, mit weichen Cosinus-Rampen."""
    hop = int(0.01 * SR); n = len(v) // hop
    db = 20 * np.log10(np.sqrt((v[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
    med = np.median([db[int(w['start'] * 100):max(int(w['start'] * 100) + 1, int(w['end'] * 100))].max() for w in WS])
    sp = db > med - below
    m = sp.copy(); H, P = int(hold * 100), int(pre * 100)
    for i in np.flatnonzero(sp):
        m[max(0, i - P):i + H + 1] = True
    # kurze Lücken nicht schließen (keine Löcher in Wörtern)
    i = 0
    while i < n:
        if not m[i]:
            j = i
            while j < n and not m[j]: j += 1
            if (j - i) < minlen * 100: m[i:j] = True
            i = j
        else: i += 1
    g = np.repeat(m.astype(np.float32), hop)
    g = np.concatenate([g, np.full(len(v) - len(g), g[-1] if len(g) else 1, np.float32)])
    r = int(ramp * SR) // 2   # zweimal gleitender Mittelwert = weiche Dreiecksrampe
    for _ in range(2):
        c = np.cumsum(np.concatenate([np.zeros(r // 2 + 1), g, np.full(r, g[-1])]).astype(np.float64))
        g = ((c[r:r + len(g)] - c[:len(g)]) / r).astype(np.float32)
    return v * g

def audio():
    N = int(DUR * SR)
    def put(dst, src, t, g=1.0):
        i = int(round(t * SR)); j = min(len(dst), i + len(src))
        if j > i: dst[i:j] += src[:j - i] * g
    v = _vo / np.abs(_vo).max() * 0.89; f = int(0.012 * SR)
    v = breath_gate(v)
    # Abschnitte zwischen den Schnitten; vor dem ersten und nach dem letzten Wort still (keine Atemreste)
    WD = [(w['start'], w['end']) for w in WS]
    voice = np.zeros(N, np.float32); prev = 0.0
    for c, gap in CUTS + [(len(v) / SR, 0)]:
        seg = v[int(prev * SR):int(c * SR)].copy()
        e = int(0.005 * SR)   # Schnitte liegen in Stille; nur kurze Sicherheitsrampen
        seg[:e] *= np.linspace(0, 1, e); seg[-e:] *= np.linspace(1, 0, e)
        put(voice, seg, V(prev) if prev > 0 else 0.0); prev = c
    # Musik: Intro-Steigerung, endet genau bei 0 (Steigerungsende im Langvideo: 114.2)
    ma = np.fromfile(MUSA, np.float32).reshape(-1, 2); mb = np.fromfile(MUSB, np.float32).reshape(-1, 2)
    off = 114.2 - T0
    mus = np.zeros((N, 2), np.float32)
    i0 = int(off * SR); n0 = int(T0 * SR); mus[:n0] = ma[i0:i0 + n0] + mb[i0:i0 + n0]
    fc = int(0.02 * SR); mus[n0 - fc:n0] *= np.linspace(1, 0, fc)[:, None]
    # nach dem Feuer: ruhige Fortsetzung leise, später
    p0 = T0 + 5.0; j0 = int(p0 * SR); src0 = int(120.0 * SR); n1 = N - j0
    tail = mb[src0:src0 + n1].copy(); fi_ = int(3.0 * SR); tail[:fi_] *= np.linspace(0, 1, fi_)[:, None]
    fo = int(2.5 * SR); tail[-fo:] *= np.linspace(1, 0, fo)[:, None]
    mus[j0:j0 + len(tail)] += tail * 0.55
    # Ducking unter der Stimme
    def mavg(x, n):
        c = np.cumsum(np.concatenate([np.zeros(n // 2 + 1), x, np.zeros(n)]).astype(np.float64))
        return ((c[n:n + len(x)] - c[:len(x)]) / n).astype(np.float32)
    env = np.sqrt(mavg(voice ** 2, int(0.05 * SR)))
    env = mavg(env, int(0.25 * SR))
    duck = 1 - 0.55 * np.clip(env / 0.08, 0, 1)
    vr = np.sqrt((voice[voice != 0] ** 2).mean()); mr = np.sqrt((mus[:n0] ** 2).mean())
    mus *= (vr / mr) * 10 ** (-9 / 20); mus *= duck[:, None]
    # Geräusche
    fx = np.zeros(N, np.float32)
    amb = np.fromfile(f'{AUD}/amb.raw', np.float32); amb /= np.abs(amb).max()
    A = np.zeros(N, np.float32); pos = 0; xf = int(1.0 * SR)
    while pos < N:
        seg = amb.copy(); seg[:xf] *= np.linspace(0, 1, xf); seg[-xf:] *= np.linspace(1, 0, xf)
        put(A, seg, pos / SR); pos += len(amb) - xf
    A[int(T0 * SR):] *= 0.5
    fx += A * 0.10
    tk = np.fromfile(f'{AUD}/tick.raw', np.float32); st = int(np.argmax(np.abs(tk) > 0.02 * np.abs(tk).max()))
    tk = tk[max(0, st - 48):]; tk /= np.abs(tk).max()
    for k_ in range(1, 60):
        tt = TS + k_; put(fx, tk, tt - 0.002, 0.12 if 60 - k_ > 10 else 0.21)
    fire = np.fromfile(f'{AUD}/fire.raw', np.float32); st = int(np.argmax(np.abs(fire) > 0.05 * np.abs(fire).max()))
    fire = fire[max(0, st - 240):]; fire /= np.abs(fire).max()
    put(fx, fire, T0 - 0.005, 0.95)
    # Schreibmaschine für die Tafel
    tw = np.fromfile(TW1, np.float32); hits = []
    for o in [0.03, 0.155, 0.29, 0.415, 0.58, 0.71, 0.845, 0.97, 1.07, 1.185]:
        h = tw[int((o - .006) * SR):int((o + .085) * SR)].copy(); h[-1200:] *= np.linspace(1, 0, 1200); hits.append(h / np.abs(h).max())
    rng = np.random.default_rng(3)
    for txt, sz, c, ta, tb in CARD:
        for ci, ch in enumerate(txt):
            if ch == ' ': continue
            put(fx, hits[rng.integers(len(hits))], ta + (tb - ta) * (ci + 1) / len(txt) - 0.01, 0.07 * rng.uniform(.75, 1))
    mix = voice[:, None] + mus + fx[:, None]
    mix.astype(np.float32).tofile(f'{WORK}/mix.raw')

if __name__ == '__main__':
    audio()
    for k in range(len(SH)): extract(k)
    nc = os.cpu_count(); per = int(np.ceil(NF / nc))
    with Pool(nc) as p:
        parts = p.map(render_chunk, [(c, c * per, min(NF, (c + 1) * per)) for c in range(nc)])
    with open(f'{WORK}/list.txt', 'w') as fl:
        for q in parts: fl.write(f"file '{os.path.abspath(q)}'\n")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{WORK}/list.txt',
                    '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', f'{WORK}/mix.raw',
                    '-c:v', 'libx264', '-preset', 'medium', '-b:v', '9M', '-maxrate', '12M', '-bufsize', '18M',
                    '-pix_fmt', 'yuv420p', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '256k',
                    '-ar', '48000', '-movflags', '+faststart', '-shortest', OUT], check=True)
    print('fertig', OUT)
