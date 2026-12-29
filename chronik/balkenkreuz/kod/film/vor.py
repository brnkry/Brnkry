"""Archivmaterial fuer den Film aufbereiten.

  python vor.py ID ID ...        (Tabelle in plan.py: MAT)

Schritte je Einstellung: Halbbilder/Doppelbilder entfernen, Flackern und Staub
mindern, hochrechnen (x4 -> 1080p), beruhigen, einfaerben (Farbraum begrenzt),
Tiefe bestimmen.  Ergebnis: V/<id>.mp4 (1080p), V/<id>_d.mp4 (Tiefe), V/<id>.json
"""
import os, sys, json, time, subprocess, numpy as np, cv2
import openvino as ov
from concurrent.futures import ThreadPoolExecutor
from plan import MAT, QUELLEN, BK, V
FAD = int(os.environ.get('FAD', '4')); cv2.setNumThreads(FAD)
os.makedirs(V, exist_ok=True)
CORE = ov.Core(); NETZ = {}


def netz(name, form, genau):
    k = (name, form)
    if k not in NETZ:
        m = CORE.read_model(name); m.reshape(list(form))
        NETZ[k] = ov.AsyncInferQueue(CORE.compile_model(m, 'CPU', {'INFERENCE_PRECISION_HINT': genau, 'NUM_STREAMS': FAD, 'INFERENCE_NUM_THREADS': FAD}), FAD)
    return NETZ[k]


def durch(q, eing, nach):
    """Alle Eingaben (Erzeuger) durch das Netz schicken; nach(Ausgabe) laeuft gleich im Rueckruf. Ergebnis in Reihenfolge."""
    erg = {}
    def fertig(r, i): erg[i] = nach(r.get_output_tensor(0).data[0])
    q.set_callback(fertig); n = 0
    for i, x in enumerate(eing): q.start_async([x], i); n += 1
    q.wait_all(); return [erg[i] for i in range(n)]


def lies(q, t0, dauer, filt):
    """Bilder ueber ffmpeg als BGR lesen; Bildgroesse nach dem Filter wird abgefragt."""
    datei = QUELLEN[q]['f']; vf = ','.join(x for x in (QUELLEN[q].get('vf', ''), filt) if x)
    pr = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                         '-of', 'csv=p=0', datei], capture_output=True, text=True).stdout.split('\n')[0].split(',')
    w, h = QUELLEN[q].get('wh') or (int(pr[0]), int(pr[1]))
    vor = min(t0, 1.0)      # etwas Vorlauf fuer die Halbbildfilter
    sprung = ['-ss', f'{t0 - vor:.3f}']; anf = QUELLEN[q].get('anfang')      # manche MPEG-Dateien lassen sich nicht anspringen
    cmd = ['ffmpeg', '-v', 'quiet'] + ([] if anf else sprung) + ['-i', datei] + (sprung if anf else []) + ['-t', f'{dauer + vor:.3f}', '-an'] + (['-vf', vf] if vf else [])
    cmd += ['-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
    roh = subprocess.run(cmd, capture_output=True).stdout
    n = len(roh) // (w * h * 3); a = np.frombuffer(roh[:n * w * h * 3], 'u1').reshape(n, h, w, 3)
    return a[int(round(n * vor / (dauer + vor))):], w, h


def wahl(kost, schritte, gleich=0., n=None):
    """Kuerzester Weg: Stellen mit erlaubten Abstaenden, kleinste Kostensumme; 'gleich' bestraft zwei gleiche Schritte."""
    n = len(kost); S = list(schritte); B = np.full((n, len(S)), 1e18); V_ = {}
    for i in range(n):
        for k, (s, p) in enumerate(S):
            if i < max(x for x, _ in S): B[i, k] = kost[i]; continue
            j = i - s; best = [(B[j, m] + p + (gleich if m == k else 0), m) for m in range(len(S))]; w, m = min(best); B[i, k] = w + kost[i]; V_[i, k] = (j, m)
    e = [(B[i, k], i, k) for i in range(n - max(x for x, _ in S), n) for k in range(len(S))]; _, i, k = min(e); weg = [i]
    while (i, k) in V_: i, k = V_[i, k]; weg.append(i)
    return weg[::-1]


def einzig(kl, art=None):
    """Doppelbilder entfernen. art 'd5': eins von fuenf doppelt (24 auf 30), 'p23': 2:3-Muster auf 60, sonst Schwelle."""
    d = np.array([0.] + [float(np.abs(kl[i].astype('f4') - kl[i - 1]).mean()) for i in range(1, len(kl))]); med = float(np.median(d[1:])) + 1e-3
    if art == 'd5':
        weg = set(wahl(np.minimum(d, 3 * med), [(4, .5 * med), (5, 0.), (6, .5 * med)])); return np.array([i for i in range(len(kl)) if i not in weg]), d
    if art == 'p23': return np.array(wahl(-np.minimum(d, np.percentile(d, 90)), [(2, 0.), (3, 0.)], .3 * med)), d
    r = d[1:]; hoch = np.percentile(r, 85); d[0] = 1e3
    lok = np.array([max(d[max(1, i - 4):i + 5].max() if i else hoch, .02) for i in range(len(d))]); lok[lok > 900] = hoch
    neu = d > np.maximum(.33 * lok, .02); neu[0] = True
    return np.flatnonzero(neu), d


def filmbilder(q, t0, dauer):
    """Halbbildfilm (24 Filmbilder auf 60 Halbbilder, dazwischen Mischbilder): je Filmbild das ruhigste Halbbildpaar mitteln."""
    v = min(.5, t0); r = subprocess.run(['ffmpeg', '-v', 'quiet', '-ss', f'{t0 - v:.3f}', '-i', QUELLEN[q]['f'], '-t', f'{dauer + v:.3f}', '-an', '-vf', 'bwdif=mode=send_field:parity=tff,scale=640:480',
                        '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    a = np.frombuffer(r, 'u1').reshape(-1, 480, 640); a = a[int(round(v * 59.94)):]
    kl = [cv2.GaussianBlur(cv2.resize(f[24:456, 20:620], (300, 216), interpolation=cv2.INTER_AREA), (0, 0), 1.) for f in a]; D_ = cv2.DISOpticalFlow_create(1)
    k = np.array([9.] + [float(np.minimum(np.hypot(*cv2.split(D_.calc(kl[i - 1], kl[i], None))), 8).mean()) for i in range(1, len(kl))]); weg = wahl(k, [(2, 0.), (3, 0.)], .1 * float(np.median(k)))
    out = []
    for i in weg:
        x = a[i].astype('f4')
        if i: y = a[i - 1].astype('f4'); x = (x + (y - y.mean()) * (x.std() / max(y.std(), 1)) + x.mean()) / 2
        out.append(cv2.cvtColor(x.clip(0, 255).astype('u1'), cv2.COLOR_GRAY2BGR))
    return out


def glatt(x, s):
    k = int(3 * s) * 2 + 1; w = np.exp(-.5 * ((np.arange(k) - k // 2) / s) ** 2); w /= w.sum()
    p = np.pad(x, [(k // 2, k // 2)] + [(0, 0)] * (x.ndim - 1), mode='edge')
    return np.stack([np.convolve(p[:, i], w, 'valid') for i in range(x.shape[1])], 1) if x.ndim > 1 else np.convolve(p, w, 'valid')


GX, GY = np.meshgrid(np.arange(640, dtype='f4'), np.arange(360, dtype='f4'))
DIS = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)


def fluss(a, b): return DIS.calc(a, b, None)            # a -> b


def hole(b, f, g=None):                                  # b an die Lage von a ziehen
    return cv2.remap(b, GX + f[..., 0], GY + f[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def fuehre(L, ab, r, eps):
    """Kantentreuer Weichzeichner (Guided Filter): Farbe folgt der Helligkeit, keine Flecken."""
    k = (2 * r + 1,) * 2; bx = lambda x: cv2.boxFilter(x, -1, k, borderType=cv2.BORDER_REFLECT)
    mL = bx(L); vL = bx(L * L) - mL * mL; out = []
    for i in range(2):
        p = ab[..., i]; mp = bx(p); a = (bx(L * p) - mL * mp) / (vL + eps); b = mp - a * mL; out.append(bx(a) * L + bx(b))
    return np.dstack(out)


def farbraum(ab, L, sat=1.):
    """Gedaempfte Farbwelt wie in den eingefaerbten Klips: neutraler Stahl, fahles Gras, kuehler Himmel."""
    a, b = ab[..., 0], ab[..., 1]; c = np.hypot(a, b) + 1e-4; h = np.degrees(np.arctan2(b, a)) % 360
    w = np.interp(h, [0, 30, 48, 62, 100, 128, 150, 190, 215, 250, 272, 290, 330, 360], [.10, .20, .62, .95, 1.0, .95, .62, .50, .80, .90, .55, .16, .10, .10])
    m = np.interp(h, [0, 30, 48, 62, 100, 128, 150, 190, 215, 250, 272, 290, 330, 360], [5, 9, 13, 17, 18, 16, 12, 10, 12, 13, 9, 5, 4, 4])
    h2 = np.radians(np.interp(h, [0, 30, 50, 70, 95, 130, 360], [30, 62, 74, 84, 97, 126, 360])); c2 = (m * np.tanh(c * w / m)).astype('f4')
    q = np.dstack([c2 * np.cos(h2), c2 * np.sin(h2)]).astype('f4')
    q = .72 * fuehre(L.astype('f4'), q, 20, 60.) + .28 * fuehre(L.astype('f4'), q, 6, 30.)
    # weisse Zeichen (hell gegen dunkle Umgebung) bleiben weiss, nicht gelblich
    um = cv2.blur(L.astype('f4'), (61, 61)); st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); weiss = 1 - .88 * st(L, 60., 78.) * st(L - um, 9., 24.)
    return (q * (np.interp(L, [0, 12, 40, 92, 100], [.10, .25, 1, 1, .4]) * sat * weiss)[..., None]).astype('f4')


def mach(sid):
    t_0 = time.perf_counter(); M = MAT[sid]; q = M['q']; t0, nz = M['t'], M['n']; Q = QUELLEN[q]; dauer = nz / 13. + .8 if q == 'alb' else nz / 23. + .5
    if Q.get('halb'): a = filmbilder(q, t0, dauer)
    else: a, w, h = lies(q, t0, dauer, '')
    x0, y0, x1, y1 = M.get('c') or Q.get('c') or (0, 0, a[0].shape[1], a[0].shape[0])
    hh = (x1 - x0) * 9 / 16
    if hh < (y1 - y0): my = y0 + (y1 - y0 - hh) * M.get('hoch', .45); y0, y1 = my, my + hh
    else: ww = (y1 - y0) * 16 / 9; mx = x0 + (x1 - x0 - ww) / 2; x0, x1 = mx, mx + ww
    x0, y0, x1, y1 = [int(round(z)) for z in (x0, y0, x1, y1)]
    kl = [cv2.GaussianBlur(cv2.resize(f[y0:y1, x0:x1], (160, 90), interpolation=cv2.INTER_AREA)[..., 1], (0, 0), 1) for f in a]
    ix = np.arange(len(a)) if Q.get('halb') else einzig(kl, M.get('takt', Q.get('takt')))[0]; rate = len(ix) / dauer
    k2 = [(kl[i].astype('f4') - kl[i].mean()) / max(float(kl[i].std()), 2.) for i in ix]; gl_ = np.array([1.] + [float((k2[i] * k2[i - 1]).mean()) for i in range(1, len(ix))])
    sch = [i for i in range(1, len(ix)) if gl_[i] < .45 and gl_[i] < np.median(gl_[max(1, i - 6):i + 7]) - .35]
    v0 = max([i for i in sch if i <= 14] + [0]); e0 = min([i for i in sch if i > 14] + [len(ix)]); ix = ix[v0:e0][:nz]
    if len(ix) < nz: print(f'  {sid}: nur {len(ix)} von {nz} Bildern (Schnitte {sch})', flush=True)
    farbig = Q.get('farbig') or M.get('farbig'); n = len(ix); eigen = Q.get('eigen')
    gr = (1920, 1080) if Q.get('eigen') else (640, 360)
    F = [cv2.resize(a[i][y0:y1, x0:x1], gr, interpolation=cv2.INTER_AREA) if a[i].shape[:2] != gr[::-1] else a[i].copy() for i in ix]; del a
    G = [cv2.cvtColor(cv2.resize(f, (640, 360), interpolation=cv2.INTER_AREA) if eigen else f, cv2.COLOR_BGR2GRAY) for f in F]
    # Flackern
    st = np.array([[g.mean(), g.std()] for g in G]); sg = glatt(st, M.get('flacker', 5.)) if n > 12 and not eigen else st
    def gl(i, x): return ((x.astype('f4') - st[i, 0]) * (sg[i, 1] / max(st[i, 1], 1)) + sg[i, 0]).clip(0, 255).astype('u1')
    if not eigen: F = [gl(i, f) for i, f in enumerate(F)]; G = [gl(i, g) for i, g in enumerate(G)]
    # Bewegung, Staub, Rauschen
    vor = nach = None
    if not eigen: vor = [None] + [fluss(G[i], G[i - 1]) for i in range(1, n)]; nach = [fluss(G[i], G[i + 1]) for i in range(n - 1)] + [None]
    R = []
    for i in range(n):
        if eigen: R.append(F[i]); continue
        f = F[i].astype('f4')
        if 0 < i < n - 1 and not eigen:
            p, s = hole(F[i - 1], vor[i]).astype('f4'), hole(F[i + 1], nach[i]).astype('f4')
            dp, ds, ps = [np.abs(u - v).max(2) for u, v in ((f, p), (f, s), (p, s))]
            m = (p + s) / 2; staub = ((np.minimum(dp, ds) > 26) & (ps < 14)).astype('u1')
            staub = cv2.GaussianBlur(cv2.dilate(staub, np.ones((3, 3), 'u1')).astype('f4'), (0, 0), 1)[..., None].clip(0, 1)
            ruh = (.5 * np.exp(-(np.maximum(dp, ds) / 9) ** 2))[..., None]
            f = f * (1 - ruh) + m * ruh; f = f * (1 - staub) + m * staub
        R.append(f.clip(0, 255).astype('u1'))
    # Beruhigen: nur das Zittern, nicht den Schwenk
    pf = np.zeros((n, 4)); acc = np.zeros(4)
    for i in range(1, n):
        p0 = cv2.goodFeaturesToTrack(G[i - 1], 400, .01, 8)
        if p0 is not None and len(p0) > 20:
            p1, ok, _ = cv2.calcOpticalFlowPyrLK(G[i - 1], G[i], p0, None, winSize=(21, 21)); k = ok[:, 0] == 1
            A, inl = cv2.estimateAffinePartial2D(p0[k], p1[k], ransacReprojThreshold=2.) if k.sum() > 15 else (None, None)
            if A is not None and inl.mean() > .3:
                acc = acc + [A[0, 2] + (A[0, 0] - 1) * 320 - A[1, 0] * 180, A[1, 2] + A[1, 0] * 320 + (A[0, 0] - 1) * 180, np.arctan2(A[1, 0], A[0, 0]), np.log(np.hypot(A[0, 0], A[1, 0]))]
        pf[i] = acc
    ruhe = M.get('ruhe', 0. if Q.get('eigen') else 9.); kor = (glatt(pf, ruhe) - pf) if ruhe and n > 12 else pf * 0
    kor[:, 0] = np.tanh(kor[:, 0] / 22) * 22; kor[:, 1] = np.tanh(kor[:, 1] / 13) * 13; kor[:, 2] = np.tanh(kor[:, 2] / .03) * .03; kor[:, 3] = np.tanh(kor[:, 3] / .03) * .03
    rand = 1.012 + max(np.abs(kor[:, 0]).max() / 320, np.abs(kor[:, 1]).max() / 180, 0) * .9 + np.abs(kor[:, 2]).max() * .9 + np.abs(kor[:, 3]).max()
    rand = min(rand, 1.10) if ruhe else 1.
    # Tonwerte fuer die Einfaerbung
    alle = np.concatenate([g[::6, ::6].ravel() for g in G[::max(1, n // 12)]]); lo, hi = np.percentile(alle, (.4, 99.6))
    kA = np.interp(M.get('ton', 1.), [0, 1], [0, 1]); lo, hi = float(lo * kA), float(255 + (hi - 255) * kA)
    # Farbe: Stuetzbilder, dazwischen mit der Bewegung mitgefuehrt
    AB = None
    if not farbig and M.get('farbe', 1) and Q.get('farbe', 1):
        dd = netz(BK + '../ana/ddc/ddcolor.onnx', (1, 3, 512, 512), 'f32'); st_ = M.get('stuetz', 16); K = sorted(set(list(range(0, n - 5, st_)) + [n - 1]))
        def ein(k):
            g = ((cv2.cvtColor(R[k], cv2.COLOR_BGR2GRAY).astype('f4') - lo) / (hi - lo)).clip(0, 1)
            return np.repeat(cv2.resize(g, (512, 512), interpolation=cv2.INTER_AREA)[None, None], 3, 1)
        KA = dict(zip(K, durch(dd, (ein(k) for k in K), lambda y: cv2.resize(y.transpose(1, 2, 0), (640, 360), interpolation=cv2.INTER_CUBIC))))
        weit = lambda x: cv2.GaussianBlur(cv2.resize(x, (80, 45), interpolation=cv2.INTER_AREA), (0, 0), M.get('ruhig', 14)); LP = {k: weit(v) for k, v in KA.items()}; mitte = np.mean([LP[k] for k in K], 0)
        for k in K: d_ = mitte - LP[k]; g_ = d_.mean((0, 1), keepdims=True); KA[k] = (KA[k] + g_ + .75 * cv2.resize(d_ - g_, (640, 360))).astype('f4')      # Farbe schwankt nicht von Stuetzbild zu Stuetzbild
        AB = [None] * n; lz = KA[K[0]]; vorw = {}
        for i in range(n):
            if i: lz = hole(lz, vor[i])
            if i in KA: lz = .45 * lz + .55 * KA[i] if i else KA[i]
            vorw[i] = lz
        rz = KA[K[-1]]
        for i in range(n - 1, -1, -1):
            if i < n - 1: rz = hole(rz, nach[i])
            if i in KA: rz = .45 * rz + .55 * KA[i] if i < n - 1 else KA[i]
            AB[i] = .5 * vorw[i] + .5 * rz
        del vorw
    # Hochrechnen (vier Bilder zugleich)
    if eigen: UP = [None] * n
    else:
        up = netz(BK + '../nb/up/x4.onnx', (1, 3, 360, 640), 'bf16')
        if farbig: UP = durch(up, (f[..., ::-1].astype('f4').transpose(2, 0, 1)[None] / 255 for f in R), lambda z: (cv2.resize(cv2.merge([z[2], z[1], z[0]]), (1920, 1080), interpolation=cv2.INTER_AREA).clip(0, 1) * 255).astype('u1'))
        else: UP = durch(up, (np.repeat(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)[None, None].astype('f4') / 255, 3, 1) for f in R), lambda z: (cv2.resize(z[1], (1920, 1080), interpolation=cv2.INTER_AREA).clip(0, 1) * 65535).astype('u2'))
    def schreiber(p, w, h, pix, crf): return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', pix, '-s', f'{w}x{h}', '-r', '25', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-g', '10', '-bf', '0', '-threads', str(FAD), '-pix_fmt', 'yuv420p', p], stdin=subprocess.PIPE)
    mis = M.get('misch', .78)
    def bild(i):
        f = R[i]
        if farbig: y = f if eigen else UP[i]
        else:
            g = UP[i].astype('f4') / 257 * mis + cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (1920, 1080), interpolation=cv2.INTER_CUBIC) * (1 - mis)
            g = np.clip((g - lo) / (hi - lo), 0, 1).astype('f4')
            if AB is not None:
                gk = cv2.resize(g, (640, 360), interpolation=cv2.INTER_AREA); Lk = cv2.cvtColor(np.repeat(gk[..., None], 3, 2), cv2.COLOR_BGR2LAB)[..., :1]
                kl_ = cv2.cvtColor(np.concatenate([Lk, farbraum(AB[i], Lk[..., 0], M.get('sat', 1.))], 2), cv2.COLOR_LAB2BGR).clip(0, 1) - gk[..., None]
                y = cv2.resize(kl_, (1920, 1080), interpolation=cv2.INTER_LINEAR) + g[..., None]
            else: y = np.repeat(g[..., None], 3, 2)
            y = np.clip(y * 255 + .5, 0, 255).astype('u1')
        UP[i] = None
        if ruhe:
            c, s = np.cos(kor[i, 2]), np.sin(kor[i, 2]); z = rand * np.exp(kor[i, 3])
            A = np.array([[z * c, -z * s, 0], [z * s, z * c, 0]]); A[:, 2] = np.array([960, 540]) + kor[i, :2] * 3 - A[:, :2] @ np.array([960, 540])
            y = cv2.warpAffine(y, A, (1920, 1080), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        t = (cv2.resize(y, (686, 392), interpolation=cv2.INTER_AREA)[..., ::-1].astype('f4') / 255 - [.485, .456, .406]) / [.229, .224, .225] if i % 3 == 0 or i == n - 1 else None
        return y, t
    W = schreiber(f'{V}/{sid}.neu.mp4', 1920, 1080, 'bgr24', 13); TE = []; cv2.setNumThreads(1)
    with ThreadPoolExecutor(FAD) as pool:
        for i, (y, t) in enumerate(pool.map(bild, range(n))):
            W.stdin.write(y.tobytes())
            if t is not None: TE.append((i, t.astype('f4').transpose(2, 0, 1)[None]))
    cv2.setNumThreads(FAD); W.stdin.close(); W.wait()
    da = netz(BK + '../ana/onx/da.onnx', (1, 3, 392, 686), 'bf16')
    D = list(zip([i for i, _ in TE], durch(da, (t for _, t in TE), lambda t: cv2.resize(np.array(t), (480, 270), interpolation=cv2.INTER_AREA))))
    # Tiefe: gemeinsamer Massstab, weich ueber die Zeit; 255 = nah
    pz = np.array([np.percentile(t, (1.5, 98.5)) for _, t in D]); pz = glatt(pz, 4.) if len(D) > 12 else np.repeat(pz.mean(0)[None], len(D), 0)
    N = [((t - p[0]) / max(p[1] - p[0], 1e-3)).clip(0, 1) for (_, t), p in zip(D, pz)]; pos = [i for i, _ in D]
    W = schreiber(f'{V}/{sid}_d.neu.mp4', 480, 270, 'gray', 8); j = 0
    for i in range(n):
        while j < len(pos) - 2 and pos[j + 1] <= i: j += 1
        u = 0 if len(pos) < 2 else (i - pos[j]) / max(1, pos[j + 1] - pos[j]); W.stdin.write(((N[j] * (1 - u) + N[min(j + 1, len(N) - 1)] * u) * 255).astype('u1').tobytes())
    W.stdin.close(); W.wait()
    for k in ('', '_d'): os.replace(f'{V}/{sid}{k}.neu.mp4', f'{V}/{sid}{k}.mp4')
    json.dump(dict(n=n, rate=round(rate, 2), rand=round(rand, 3), quelle=q, t=t0, d=dauer), open(f'{V}/{sid}.json', 'w'))
    print(f'{sid}: {n} Bilder, {rate:.1f}/s, Rand {rand:.3f}, {time.perf_counter() - t_0:.0f} s', flush=True)


if __name__ == '__main__':
    for s in sys.argv[1:] or [k for k in MAT if not os.path.exists(f'{V}/{k}.json')]:
        if os.path.exists(f'{V}/{s}.json') and '-' in os.environ.get('NUR', ''): continue
        try: mach(s)
        except Exception as e:
            import traceback; print('FEHLER', s, e, flush=True); traceback.print_exc()
