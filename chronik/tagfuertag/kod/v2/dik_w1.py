# Woche 1 im Hochformat (1080x1920): erzeugt aus dem 16:9-Code eine Hochformat-Fassung (Original bleibt unverändert)
#   python3 dik_w1.py ZIEL
# Prinzip: gleiche Zeitachse, gleiche Karten; Bilder/Tafeln oben, der Ort der Karte wandert per Bildmitte-Versatz (OY) darunter.
import sys, os, re, shutil
Z = sys.argv[1]; HIER = os.path.dirname(os.path.abspath(__file__)); K = os.path.dirname(HIER)
os.makedirs(f'{Z}/v2', exist_ok=True)
for f in ('globe.py', 'borders1939.py'): shutil.copy(f'{K}/{f}', Z)
for f in ['tl.py'] + [x for x in os.listdir(HIER) if x.endswith('.json')]: shutil.copy(f'{HIER}/{f}', f'{Z}/v2')
def rep(s, *paare):
    for a, b, *n in paare:
        c = s.count(a); want = n[0] if n else 1
        assert c == want, (c, want, a[:90])
        s = s.replace(a, b)
    return s
# ---------------------------------------------------------------- Leinwände: höher, gleiche Auflösung (Brennweite bleibt)
c = open(f'{K}/canvases.py').read()
import math
fov = lambda h, f: 2*math.degrees(math.atan(h/2/f))
F1, F2 = 1620/math.tan(math.radians(14)), 1080/math.tan(math.radians(14))
c = rep(c, ('D=2.25), W=5760, H=3240', f'D=2.25, fov={fov(6400, F1)!r}), W=4800, H=6400'),
        ('D=1.5), W=3840, H=2160', f'D=1.5, fov={fov(4320, F2)!r}), W=3840, H=4320'))
for d in ('1.09', '1.10', '1.03', '1.04'):
    c = re.sub(r"('C[3-6]'.*D=%s)\), W=3840, H=2160" % re.escape(d), r"\1, fov=%r), W=2880, H=4320" % fov(4320, F2), c)
c = rep(c, ('    base = g.render(**cam, flat=0.88, flags=0)\n', '''    U0, V0, S0 = g.u, g.v, g.stars; teile = []          # in Streifen: weniger Speicher
    for y0 in range(0, H, 480):
        g.u, g.v, g.stars = U0[y0:y0+480], V0[y0:y0+480], S0[y0:y0+480]; g.H = g.u.shape[0]
        teile.append(g.render(**cam, flat=0.88, flags=0).astype(np.float32))
    base = np.concatenate(teile); g.H = H; del teile
'''),
        ('S = 2 if W <= 3840 else 1', "S = 2 if name != 'C1' else 1"), ('CLIP1 if name', 'CLIP1 if name'))
open(f'{Z}/canvases.py', 'w').write(c)
# ---------------------------------------------------------------- Globusbilder
g = open(f'{HIER}/globe_v2.py').read()
SC = 1.25                                    # Globus im Hochformat: 1.25x (passt gerade in die Breite)
FP = 540/math.tan(math.radians(14))*SC
g = rep(g, ('W, H = 1920, 1080', 'W, H = 1080, 1920'), ('g = Globe(WK, ss=1.0)', 'g = Globe(WK, W=W, H=H, ss=1.0); V0 = g.v.copy()\nOYL = json.load(open(os.environ["OYF"]))'),
        ('    img = g.render(**cam,', '    g.v = V0 - np.float32(OYL[min(fi, len(OYL)-1)])\n    img = g.render(**cam, fov=%r,' % fov(1920, FP)),
        ('    t = fi/FPS\n', "    t = fi/FPS\n    if os.path.exists(f'{OUT}/{sub}/{fi:05d}.jpg'): continue\n"))
open(f'{Z}/v2/globe_v2.py', 'w').write(g)
# ---------------------------------------------------------------- Renderer
s = open(f'{HIER}/intro_v2.py').read()
s = rep(s,
 ('W, H, FPS = 1920, 1080, 25', f'W, H, FPS = 1080, 1920, 25\nFOVP = {fov(1920, FP)!r}; OY = 0.0        # Hochformat: Bildmitte + OY'),
 ("s.pr = make_proj(s.cam, s.W, s.H)", "s.pr = make_proj(s.cam, s.W, s.H, s.cam.get('fov', 28))"),
 ('m = min(p0[0]-hw, s.W-(p0[0]+hw), p0[1]-hh, s.H-(p0[1]+hh))', 'ho, hu = (H/2+OY)/A, (H/2-OY)/A\n        m = min(p0[0]-hw, s.W-(p0[0]+hw), p0[1]-ho, s.H-(p0[1]+hu))'),
 ('y += (H/2 + (q[1]-p0[1])*A)*w', 'y += (H/2 + OY + (q[1]-p0[1])*A)*w'),
 ('[0, A, H/2-A*p0[1]], [0, 0, 1]]', '[0, A, H/2+OY-A*p0[1]], [0, 0, 1]]'),
 ('km = W/2*skm*1.35', 'km = 1400*skm'),
 ('FOVF = (1080/2)/math.tan(math.radians(14))', f'FOVF = {FP!r}'),
 ("S1 = S_of('C1'); S2 = S_of('C2')", "S1 = 3/C1.ppk(C1.cam['lon0'], C1.cam['lat0']); S2 = 2/CANV[1].ppk(CANV[1].cam['lon0'], CANV[1].cam['lat0'])\nS1p = S1/%r; ZF = 1.2\nWEIT = {(10.0, 51.0): 1.36, (10.5, 50.5): 1.36, (12.0, 48.3): 1.3, (12.3, 48.3): 1.3, (11.0, 51.0): 1.36, (11.5, 50.8): 1.36}   # weiter: London und Warschau zugleich" % SC),
 ('for a_, b_ in zip(KEYS, KEYS[1:]): assert', '''KEYS = [(k[0], k[1], k[2], S1p if k[3] == S1 else min(S1p, k[3]/ZF*WEIT.get((k[1], k[2]), 1))) for k in KEYS]
_oy = None
def oy_build():
    """Versatz der Bildmitte nach unten, solange oben ein Bild oder eine Tafel steht (weich)"""
    n = int(DUR*FPS) + 50; z = np.zeros(n)
    iv = [(m[0], m[1], 420 if m[0] > 26 else 300) for m in MEDIA] + [(c[0], c[1], 190) for c in CARDS[1:]]
    for a, b, h in iv: z[max(0, int((a-0.35)*FPS)):int((b+0.05)*FPS)] = np.maximum(z[max(0, int((a-0.35)*FPS)):int((b+0.05)*FPS)], h)
    i = 0                                        # kurze Lücken schließen: kein Pendeln
    while i < n:
        if z[i] == 0:
            j = i
            while j < n and z[j] == 0: j += 1
            if i > 0 and j < n and j-i < 2.4*FPS: z[i:j] = min(z[i-1], z[j])
            i = j
        else: i += 1
    i = 1                                        # kurze Senken (Tafel zwischen zwei Bildern): oben bleiben
    while i < n:
        if 0 < z[i] < z[i-1]:
            j = i
            while j < n and z[j] == z[i]: j += 1
            if j < n and z[j] > z[i] and j-i < 5*FPS: z[i:j] = min(z[i-1], z[j])
            i = j
        else: i += 1
    for t0, t1 in ((0, 9.5), (TITLE0-0.8, TAG1_0+0.3), (END0-0.2, DUR+3)): z[int(t0*FPS):int(t1*FPS)] = 0
    for g0, d0, w0 in DAYCARDS: z[int((g0-0.1)*FPS):int((g0+DG+0.1)*FPS)] = 0
    q = np.arange(-60, 61); w = np.exp(-(q/13.0)**2/2); w /= w.sum()
    return np.convolve(np.pad(z, 60, mode='edge'), w, 'valid')
def oy_at(t):
    global _oy
    if _oy is None: _oy = oy_build()
    return float(np.interp(t*FPS, np.arange(len(_oy)), _oy))
for a_, b_ in zip(KEYS, KEYS[1:]): assert'''),
 ('def D_of(skm): return 1 + 1.25*skm/S1', 'def D_of(skm): return 1 + 1.25*skm/S1p'),
 ('def skm_of(D): return S1*(D-1)/1.25', 'def skm_of(D): return S1p*(D-1)/1.25'),
 ("skm = S1*kmpx_of_D(gcam['D'])/kmpx_of_D(2.25)", "skm = S1p*kmpx_of_D(gcam['D'])/kmpx_of_D(2.25)"),
 ('pr = make_proj(cam, W, H)', 'pr = sproj(cam)', 2),
 ('def _proj_np(cam, lon, lat, fov=28):', 'def sproj(cam):\n    p = make_proj(cam, W, H, FOVP)\n    def pr(lo, la):\n        x, y = p(lo, la); return x, y + OY\n    return pr\ndef _proj_np(cam, lon, lat, fov=FOVP):'),
 ('return W/2 + x/dz*f, H/2 - y/dz*f, z >', 'return W/2 + x/dz*f, H/2 + OY - y/dz*f, z >'),
 ('def render(fi):\n    t = fi/FPS\n', 'def render(fi):\n    global OY\n    t = fi/FPS; OY = oy_at(t)\n'),
 ('zk = ref_scale(skm); zl = (S2/skm)**0.75', 'zk = ref_scale(skm); zl = 1.12*(S2/skm)**0.75'),
 ('sc = (1/k)*min(1.25, max(0.85, zk**0.4))', 'sc = (1.3/k)*min(1.25, max(0.85, zk**0.4))'),
 ("blit(img, PINS_BIG[k_], x, y-30, 0.5*pop, 0, v)", "blit(img, PINS_BIG[k_], x, y-38, 0.65*pop, 0, v)"),
 ('0.5*min(1.3, max(0.8, zk**0.4))', '0.62*min(1.3, max(0.8, zk**0.4))', 2),
 # Tafeln 1.5x, oben mittig
 ('    k = 2\n    hs = [int(sz*1.32) for _, sz, _ in lines]', '    k = 2; lines = [(a, sz*1.7, c) for a, sz, c in lines]; width *= 1.6; pad *= 1.4\n    hs = [int(sz*1.32) for _, sz, _ in lines]'),
 ('Hc = int((sum(hs) + 2*pad + 6)*k); Wc = int(width*k)', 'Hc = int((sum(hs) + 2*pad + 6)*k); Wc = int(max(width, max(font(int(sz)).getlength(a) for a, sz, _ in lines) + 2*pad + 24)*k)'),
 ('k = 2; Wc, Hc = 470*k, 96*k', 'k = 3; Wc, Hc = 470*k, 96*k'),
 ('MH = 470\n', 'MH = 705\n'), ('640, (0, 0, 1, 0.92))', '640, None)'),   # Fotos kommen schon beschnitten aus dem Film

 ('p = 14; capH = 66', 'p = 14; capH = 88'), ('cap, font(29*k)', 'cap, font(40*k)'),
 ('        if isinstance(fx, tuple): fx, fy = media_x(mi, a0, a1, fx)\n', ''),
 ('ph = PHOTOS[src]; ch = hh;', 'ph = PHOTOS[src]; ch = 770;'),
 ('if cw > 1000: cw = 1000;', 'if cw > 940: cw = 940;'),
 ('blit(img, a, W*fx, H*fy, 0.95 + 0.05*e', 'blit(img, a, W/2, 150 + a.shape[0]/2, 0.95 + 0.05*e'),
 # Zitat
 ('W/wq*1.35', '1920/wq*1.35', 3), ('wq*0.53 + 18*t, hq*0.40', 'wq*0.53 + 18*t, hq*0.50'),
 ('(1500//sc*4+8, 2600//sc*4+8)', '(2300//sc*4+8, 2600//sc*4+8)'), ('cv2.resize(n, (2600, 1500)', 'cv2.resize(n, (2600, 2300)'),
 ("    shown = sum(1 for _, _, tc in QTIMES if tc <= t)", "    shown = sum(1 for li_, ci_, tc in QTIMES if tc <= t and QUOTE[li_][ci_] != ' ')"),
 ('f = font(46*k); y = 300*k; cnt = 0\n    for l in QUOTE:\n        n = max(0, min(len(l), shown-cnt)); cnt += len(l)',
  '''f = font(56*k); y = 660*k; cnt = 0
    for l in QDIK:
        ns = len(l.replace(' ', '')); m_ = max(0, min(ns, shown-cnt)); cnt += ns
        n = 0
        while m_ > 0: m_ -= l[n] != ' '; n += 1'''),
 ('        y += 74*k\n', '        y += 90*k\n'), ('f2 = font(24*k); y += 40*k', 'f2 = font(31*k); y += 44*k'), ('y += 38*k', 'y += 48*k'),
 ("_qbg = None\n_fog = None\n", "QDIK = ['„ICH WERDE PROPAGANDISTISCHEN', 'ANLASS ZUR AUSLÖSUNG DES', 'KRIEGES GEBEN, GLEICHGÜLTIG,', 'OB GLAUBHAFT. DER SIEGER WIRD',\n        'SPÄTER NICHT DANACH GEFRAGT,', 'OB ER DIE WAHRHEIT GESAGT', 'HAT ODER NICHT.“']\nassert ''.join(QDIK).replace(' ', '') == ''.join(QUOTE).replace(' ', '')\n_qbg = None\n_fog = None\n"),
 ('WHITE, -10), (\'TAG FÜR TAG\', 44', 'WHITE, -10), (\'TAG FÜR TAG\', 52'), ('WELTKRIEG\', 92', 'WELTKRIEG\', 94'),
 ("SEPTEMBER 1939', 34,", "SEPTEMBER 1939', 42,", 2), (", 96, WHITE, 0)", ", 124, WHITE, 172)", 2), ('(196, 204, 214), 64)', '(196, 204, 214), 252)', 2), ('(_by-(H/2+14))/170.0', '(_by-(H/2+194))/170.0'),
 ('min(max((150 - y)/50, 0), 1)', 'min(max((230 - y)/50, 0), 1)'), ('USAC = (-70.0, 38.0, 3.4)', 'USAC = (-85.0, 38.0, 3.4)'), ('(H/2-10)*e_', '(H/2-190)*e_'), ('small = 58\n', 'small = 64\n'), ('112-h2/2+14', '134-h2/2+14'), ('f2 = font(26*2)', 'f2 = font(30*2)'),
)
# Tafeln: Lage nach der Liste berechnen
i = s.index('# ---------------------------------------------------------------- Archivbilder und -filme')
j = s.index('CLIPS = {m[3]: load_clip')
s = s[:j] + '''def _tafeln():
    out = [CARDS[0][:2] + (W/2, 1600, CARDS[0][4])]
    for i, (a0, a1, _, _, c) in enumerate(CARDS[1:], 1):
        y = 160
        for m in MEDIA:                                # Bild gleichzeitig (> 0.7 s): Tafel darunter
            if min(a1, m[1]) - max(a0, m[0]) > 0.7: y = 1000
        for o in out[1:]:                              # zwei Tafeln gleichzeitig: untereinander
            if min(a1, o[1]) - max(a0, o[0]) > 0.7: y = o[3] + o[4].shape[0]/2 - 10
        out.append((a0, a1, W/2, y + c.shape[0]/2, c))
    return out
CARDS = _tafeln()
''' + s[j:]
s = rep(s, ("json.dump(out, open(os.environ['CAMS'], 'w'))", "json.dump(out, open(os.environ['CAMS'], 'w')); json.dump([oy_at(q/FPS) for q in range(int(DUR*FPS)+3)], open(os.environ['OYF'], 'w'))"))
open(f'{Z}/v2/intro_v2.py', 'w').write(s)
print('ok', Z)
