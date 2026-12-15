# Eine Minute vor ... | Folge 2: 20. Juli 1944, Wolfsschanze. Bild + Ton, 1080x1920, 30 fps.
# Vor der Explosion: gezeichneter Lageplan der Baracke (kein Filmmaterial vorhanden); danach Wochenschau Nr. 725 (27.7.1944).
# python3 juli20.py ARCH(Wochenschau 725) AUDDIR(voice/amb/fire(=Explosion)/tick .raw f32 48k mono) MUSIC_A MUSIC_B TW1 QB WORK OUT_MP4
import sys, os, json, subprocess, numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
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
SH = [(0.0, V(WT('Doch')) - 0.1, PLAN, 1, 1, .5, .5),
      (V(WT('Doch')) - 0.1, V(WT('Mussolini')) - 0.15, 56.5, 1.00, 1.06, .55, .5),
      (V(WT('Mussolini')) - 0.15, V(WT('Stauffenberg', 0)) - 0.1, 66.0, 1.04, 1.10, .5, .45),
      (V(WT('Stauffenberg', 0)) - 0.1, T0, PLAN, 1, 1, .5, .5),
      (T0, T0 + 4.4, 28.2, 1.00, 1.08, .5, .5),
      (T0 + 4.4, V(WT('überlebt')) - 0.1, 34.5, 1.04, 1.10, .5, .5),
      (V(WT('überlebt')) - 0.1, V(WT('Vier')) - 0.1, 77.0, 1.00, 1.05, .92, .4),
      (V(WT('Vier')) - 0.1, V(WT('derselben')) - 0.4, 40.5, 1.02, 1.08, .5, .5),
      (V(WT('derselben')) - 0.4, DUR + 0.1, 48.5, 1.00, 1.06, .5, .5)]
SRC_END = {56.5: 65.5, 66.0: 69.6, 28.2: 33.6, 34.5: 37.8, 77.0: 79.8, 40.5: 44.8, 48.5: 55.0}
def extract(k):
    v0, v1, s0 = SH[k][:3]
    if s0 < 0: return None
    s1 = SRC_END[s0]
    n = int(np.ceil((v1 - v0) * FPS)) + 2
    sp = min(1.0, (s1 - s0) / (v1 - v0))
    p = f'{WORK}/sh{k:02d}.raw'
    if not os.path.exists(p):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(s0), '-t', str(s1 - s0), '-i', ARCH,
                        '-vf', f'scale=640:480,setpts=PTS/{sp:.4f},fps={FPS},format=gray', '-frames:v', str(n),
                        '-f', 'rawvideo', p], check=True)
    return p

# ---------- Texte ----------
def at(t): return V(t)
LY = 1150                        # Textmitte über Filmbildern
LP = 1430                        # Textmitte unter dem Lageplan
LAB = [  # (start, ende, [(text, größe, farbe)], y)
    (at(WT('24')), at(WTE('Hitler.')) + 0.3, [('24 MÄNNER', 150, IV)], LP),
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
        _cache.clear(); _cache[k] = np.fromfile(p, np.uint8).reshape(-1, 480, 640)
    a = _cache[k]; return a[min(i, len(a) - 1)]

YY = np.arange(H)[:, None].astype(np.float32); XX = np.arange(W)[None, :].astype(np.float32)
FADE = np.clip((YY - 540) / 300, 0, 1) ** 1.4
VIG = np.clip(1 - 0.45 * (((XX - W / 2) / (W * .75)) ** 2 + ((YY - 1150) / (H * .6)) ** 2), 0, 1)
TEXTSHADE = None

# ---------- Lageplan (gezeichnet; Weltkoordinaten in Metern) ----------
# Lagebaracke schematisch: Raum 12,5 x 5 m, schwerer Eichentisch mit zwei Sockeln, Tür links. Hitler Mitte Längsseite,
# rechts von ihm der Sockel, dahinter die Tasche. Keine exakte Rekonstruktion, nur Anordnung (so im Text: "Zwischen der Tasche und Hitler steht ein massiver Tischsockel").
PW, PH, SS = 1080, 1380, 2          # Bildbereich, Supersampling
PCY = 440                           # Bildmitte (lokal) für die Kamera
PAPER, GRID, WALL, TAB, TABL, MAN = (22, 21, 19), (33, 32, 29), (206, 201, 190), (58, 54, 48), (150, 146, 138), (150, 148, 142)
AMB = (226, 168, 58)
ROOM = (0.0, 0.0, 12.5, 5.0); TABLE = (3.4, 1.85, 9.1, 3.15); PLINTHS = [(4.2, 1.95, 4.6, 3.05), (8.0, 1.95, 8.4, 3.05)]
HITLER, GENERAL, CASE = (5.9, 3.6), (5.15, 3.6), (8.75, 2.85)
DOOR, STAUF0 = (0.0, 4.2), (8.9, 3.65)
_men = [HITLER, GENERAL] + [(x, 3.6) for x in (4.4, 6.65, 7.4, 8.15)] + [(x, 1.4) for x in (3.8, 4.55, 5.3, 6.05, 6.8, 7.55, 8.3, 9.05)] \
       + [(2.85, 2.2), (2.85, 2.9), (9.65, 2.15), (9.65, 2.85)] + [(x, 4.35) for x in (4.9, 5.75, 6.95, 7.8, 9.4, 10.6)]
MEN = _men[:24]
_rng = np.random.default_rng(20)
TREES = []
while len(TREES) < 420:
    x, y = _rng.uniform(-260, 220), _rng.uniform(-200, 240)
    if -14 < x < 27 and -10 < y < 15: continue
    TREES.append((x, y, _rng.uniform(3.5, 7.5)))
i_er = widx('Er'); T_ER = V(WS[i_er]['start'])
T_DOOR = T_ER + 3.0; T_200 = V(WT('200'))
def stauf_pos(t):
    """Weg: vom Platz zur Tür, dann hinaus; nach 200 m (bei '200') steht er etwa dort."""
    if t < T_ER: return STAUF0
    if t < T_DOOR:
        u = ease((t - T_ER) / (T_DOOR - T_ER)); return (STAUF0[0] + (DOOR[0] + 0.4 - STAUF0[0]) * u, STAUF0[1] + (DOOR[1] - STAUF0[1]) * u)
    u = min(1.0, (t - T_DOOR) / (T_200 - T_DOOR)); u = 1 - (1 - u) ** 1.3
    d = 200 * u; ang = np.radians(134)   # nach links unten
    return (DOOR[0] + d * np.cos(ang), DOOR[1] + d * np.sin(ang))
i_noch = [i for i, w in enumerate(WS) if w['text'] == 'Noch'][1]
T_NZ = V(WS[i_noch]['start'])
CAM = [(0.0, 6.25, 2.5, 3.0), (V(WT('Holzbaracke')) - 0.9, 6.25, 2.5, 8.0), (V(WT('Holzbaracke')) + 0.5, 6.25, 2.5, 72),
       (V(WT('Unter')) - 0.2, 6.25, 2.5, 72), (V(WT('Unter')) + 0.9, 7.8, 3.0, 150), (V(WT('Oberst')) - 0.4, 7.8, 3.0, 150),
       (V(WT('Oberst')) + 0.5, 6.25, 2.5, 72), (V(WT('Zwischen')) - 0.3, 6.25, 2.5, 72), (V(WT('Zwischen')) + 0.8, 7.3, 3.0, 140),
       (T_NZ - 0.2, 7.3, 3.0, 140), (T_NZ + 2.4, -68, 64, 3.6), (T0 + 1, -70, 66, 3.75)]
def cam(t):
    for (t0, x0, y0, s0), (t1, x1, y1, s1) in zip(CAM, CAM[1:]):
        if t <= t1:
            u = ease((t - t0) / (t1 - t0)) if t1 - t0 < 4 else (t - t0) / (t1 - t0)
            ls = np.log(s0) + (np.log(s1) - np.log(s0)) * u
            # Position so, dass der Zoom ruhig wirkt: in Bildschirmeinheiten interpolieren
            w = (1 / np.exp(ls) - 1 / s0) / (1 / s1 - 1 / s0) if abs(s1 - s0) > 1e-6 else u
            return x0 + (x1 - x0) * w, y0 + (y1 - y0) * w, float(np.exp(ls))
    return CAM[-1][1:]
_pf = {}
def PF(s):
    if s not in _pf: _pf[s] = ImageFont.truetype(QB, s)
    return _pf[s]
def plan_rgb(t):
    cx, cy, s = cam(t); S2 = SS
    im = Image.new('RGB', (PW * S2, PH * S2), PAPER); d = ImageDraw.Draw(im)
    def P(x, y): return ((x - cx) * s + PW / 2) * S2, ((y - cy) * s + PCY) * S2
    # Raster: 1 m innen, 10 m außen
    step = 1.0 if s > 30 else 10.0
    if s * step > 18:
        x0w = cx - PW / 2 / s; x1w = cx + PW / 2 / s; y0w = cy - PCY / s; y1w = cy + (PH - PCY) / s
        for gx in np.arange(np.floor(x0w / step) * step, x1w + step, step): d.line([P(gx, y0w), P(gx, y1w)], fill=GRID, width=S2)
        for gy in np.arange(np.floor(y0w / step) * step, y1w + step, step): d.line([P(x0w, gy), P(x1w, gy)], fill=GRID, width=S2)
    # Bäume (außen)
    ta = np.clip((np.log(40) - np.log(s)) / (np.log(40) - np.log(14)), 0, 1)
    if ta > 0:
        for x, y, r in TREES:
            a_, b_ = P(x - r, y - r); c_, e_ = P(x + r, y + r)
            if c_ < 0 or a_ > PW * S2 or e_ < 0 or b_ > PH * S2: continue
            col = tuple(int(PAPER[k] + (c - PAPER[k]) * ta) for k, c in enumerate((44, 49, 40)))
            d.ellipse([a_, b_, c_, e_], fill=col)
    # Weg Stauffenbergs (gestrichelt)
    sp = stauf_pos(t)
    if t > T_DOOR:
        n = 60; pts = [stauf_pos(T_DOOR + (t - T_DOOR) * i / n) for i in range(n + 1)]
        for i in range(0, n, 2): d.line([P(*pts[i]), P(*pts[i + 1])], fill=AMB, width=int(3 * S2))
    # Raum
    x0, y0, x1, y1 = ROOM
    d.rectangle([P(x0, y0), P(x1, y1)], fill=(30, 29, 26), outline=WALL, width=max(2, int(0.14 * s * S2)))
    if s > 20:
        for wx in (1.5, 3.5, 5.5, 7.5, 9.5, 11.5):   # Fenster an der Nordwand
            d.line([P(wx - 0.55, 0), P(wx + 0.55, 0)], fill=(120, 140, 150), width=max(2, int(0.14 * s * S2)))
        d.line([P(0, DOOR[1] - 0.45), P(0, DOOR[1] + 0.45)], fill=(30, 29, 26), width=max(3, int(0.2 * s * S2)))
        d.rectangle([P(*TABLE[:2]), P(*TABLE[2:])], fill=TAB, outline=TABL, width=int(2 * S2))
        hl = 0.0
        tz = V(WT('massiver')) - 0.2
        if t >= tz: hl = min(1, (t - tz) / 0.4) * (0.75 + 0.25 * np.sin((t - tz) * 6))
        for k, (a, b, c, e) in enumerate(PLINTHS):
            col = TABL if k == 0 else tuple(int(TABL[j] + (AMB[j] - TABL[j]) * hl) for j in range(3))
            if k == 1 and hl > 0: d.rectangle([P(a, b), P(c, e)], fill=tuple(int(TAB[j] + (AMB[j] - TAB[j]) * hl * 0.45) for j in range(3)))
            for yy in np.arange(b, e, 0.16): d.line([P(a, yy), P(a, min(e, yy + 0.08))], fill=col, width=int(2 * S2)); d.line([P(c, yy), P(c, min(e, yy + 0.08))], fill=col, width=int(2 * S2))
            d.line([P(a, b), P(c, b)], fill=col, width=int(2 * S2)); d.line([P(a, e), P(c, e)], fill=col, width=int(2 * S2))
        # Männer
        t24 = V(WT('24')) - 0.4
        r = 0.27
        for i, (mx, my) in enumerate(MEN):
            ta_ = t24 + i * 0.06
            if t < ta_: continue
            al = min(1, (t - ta_) / 0.25); col = MAN
            if i == 0 and t >= V(WT('Adolf')) - 0.1: col = WALL
            if i == 1 and V(WT('General')) - 0.1 <= t < V(WT('Unter')): col = tuple(int(MAN[j] + (WALL[j] - MAN[j]) * (0.5 + 0.5 * np.sin(t * 7))) for j in range(3))
            col = tuple(int(PAPER[j] + (col[j] - PAPER[j]) * al) for j in range(3))
            d.ellipse([P(mx - r, my - r), P(mx + r, my + r)], fill=col)
            if i == 0 and t >= V(WT('Adolf')) - 0.1:
                q = min(1, (t - V(WT('Adolf')) + 0.1) / 0.3)
                d.ellipse([P(mx - r - 0.14, my - r - 0.14), P(mx + r + 0.14, my + r + 0.14)], outline=WALL, width=int(2 * S2))
                fx, fy = P(mx, my + 0.75)
                d.text((fx, fy), 'HITLER', font=PF(26 * S2), fill=tuple(int(PAPER[j] + (WALL[j] - PAPER[j]) * q) for j in range(3)), anchor='mm')
        # Tasche
        tc = V(WT('Aktentasche.')) - 0.1
        if t >= tc:
            q = min(1, (t - tc) / 0.3); pul = 0.8 + 0.2 * np.sin(t * 8)
            col = tuple(int(PAPER[j] + (AMB[j] * pul - PAPER[j]) * q) for j in range(3))
            d.rectangle([P(CASE[0] - 0.24, CASE[1] - 0.11), P(CASE[0] + 0.24, CASE[1] + 0.11)], fill=col)
            d.line([P(CASE[0] - 0.09, CASE[1] - 0.11), P(CASE[0] - 0.09, CASE[1] - 0.19), P(CASE[0] + 0.09, CASE[1] - 0.19), P(CASE[0] + 0.09, CASE[1] - 0.11)], fill=col, width=int(2 * S2))
    # Stauffenberg
    if t < T0:
        r = 0.27 if s > 20 else 2.2 / s * 3.0
        a1, b1 = P(sp[0] - r, sp[1] - r); a2, b2 = P(sp[0] + r, sp[1] + r)
        if a2 - a1 < 14 * S2:
            m_ = (a1 + a2) / 2, (b1 + b2) / 2; a1, b1, a2, b2 = m_[0] - 7 * S2, m_[1] - 7 * S2, m_[0] + 7 * S2, m_[1] + 7 * S2
        d.ellipse([a1, b1, a2, b2], fill=AMB)
        if V(WT('Oberst')) <= t < T_DOOR + 0.5 or t >= T_NZ:
            fx, fy = (a1 + a2) / 2, b2 + 26 * S2
            d.text((fx, fy), 'STAUFFENBERG', font=PF(26 * S2), fill=AMB, anchor='mm')
    # Dach (außen) über dem Raum
    ra = np.clip((np.log(30) - np.log(s)) / (np.log(30) - np.log(12)), 0, 1)
    out = im.resize((PW, PH), Image.BILINEAR)
    if ra > 0:
        L = Image.new('RGBA', (PW, PH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
        a, b = ((x0 - cx) * s + PW / 2, (y0 - cy) * s + PCY); c, e = ((x1 - cx) * s + PW / 2, (y1 - cy) * s + PCY)
        dl.rectangle([a - 2, b - 2, c + 2, e + 2], fill=(150, 144, 132, int(255 * ra)))
        out = Image.alpha_composite(out.convert('RGBA'), L).convert('RGB')
    if t >= T_200 - 0.1 and t < T0:   # Maßlinie Baracke -> Stauffenberg
        q = min(1, (t - T_200 + 0.1) / 0.6)
        L = Image.new('RGBA', (PW, PH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
        a = ((DOOR[0] - cx) * s + PW / 2, (DOOR[1] - cy) * s + PCY); b = ((sp[0] - cx) * s + PW / 2, (sp[1] - cy) * s + PCY)
        e_ = (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)
        dl.line([a, e_], fill=WALL + (230,), width=3)
        out = Image.alpha_composite(out.convert('RGBA'), L).convert('RGB')
    # Ladungen (Bildschirm): 2 geplant, 1 scharf
    tg = V(WT('Geplant')); tn = V(WT('nur'))
    show = (tg - 0.1 <= t < V(WT('Doch')) - 0.1) or (V(WT('Stauffenberg', 0)) - 0.1 <= t < V(WT('Zwischen')) - 0.2)
    if show:
        L = Image.new('RGBA', (PW, PH), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
        q = min(1, (t - tg + 0.1) / 0.3) if t < V(WT('Doch')) else 1.0
        for k, x in enumerate((440, 640)):
            y = 760; dead = k == 1 and t >= tn
            col = (110, 106, 100) if dead else AMB
            dl.rectangle([x - 70, y - 42, x + 70, y + 42], fill=(30, 29, 26, int(255 * q)), outline=col + (int(255 * q),), width=5)
            dl.line([x - 70, y, x + 70, y], fill=col + (int(200 * q),), width=3)
            if dead:
                u = min(1, (t - tn) / 0.3)
                dl.line([x - 80, y - 52, x - 80 + 160 * u, y - 52 + 104 * u], fill=(190, 40, 40, 255), width=9)
                if u >= 1: dl.line([x + 80, y - 52, x - 80, y + 52], fill=(190, 40, 40, 255), width=9)
        out = Image.alpha_composite(out.convert('RGBA'), L).convert('RGB')
    return np.asarray(out).astype(np.float32)

def frame(fi):
    t = fi / FPS
    k = max(j for j, s in enumerate(SH) if s[0] <= t)
    v0, v1, s0, z0, z1, cx, cy = SH[k]
    u = (t - v0) / (v1 - v0)
    plan = s0 < 0
    if not plan: g = src_frame(k, int((t - v0) * FPS)).astype(np.float32)
    z = z0 + (z1 - z0) * ease(u * 0.9 + 0.05)
    # Erschütterung beim Feuer
    sx = sy = 0
    if T0 <= t < T0 + 0.7:
        amp = 18 * (1 - (t - T0) / 0.7); rng = np.random.default_rng(fi); sx, sy = rng.integers(-amp, amp + 1, 2)
    rng = np.random.default_rng(fi + 7)
    fl = 1 + rng.normal(0, 0.018)
    if plan:
        a = plan_rgb(t) * (1 + rng.normal(0, 0.008)) + rng.normal(0, 4, (1380, W))[..., None]
    else:
        hh = int(1380 * z); ww = int(640 * hh / 480)
        im = Image.fromarray(g.astype(np.uint8)).resize((ww, hh), Image.BILINEAR)
        x = int((ww - W) * cx) + sx; y = int((hh - 1380) * cy) + sy
        x = min(max(x, 0), ww - W); y = min(max(y, 0), hh - 1380)
        a = np.asarray(im.crop((x, y, x + W, y + 1380))).astype(np.float32)
        a = ((a - 118) * 1.12 + 112) * fl + rng.normal(0, 7, a.shape)
        a = np.stack([a, a * 0.985, a * 0.95], -1)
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
