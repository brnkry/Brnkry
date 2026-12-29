"""Fotos: aufbereiten (python foto.py [Namen]) und als raeumliche Szene abfilmen (Klasse Foto).

Aufbereiten: Zuschnitt, Kratzer, Hochrechnen, Einfaerben, blaustichige Kreuze neutral,
Tiefe (Gesamtbild + Kacheln, an den Kanten nachgefuehrt).  Ergebnis: BK/foto/<n>.jpg + <n>_d.png
"""
import os, sys, math, cv2, numpy as np
from plan import SP, BK
FO = BK + 'foto/'; U2 = SP + 'bk_mat/up2/'; FP = BK + 'fp/g/'; OR = SP + 'balkenkreuz_fotolar/'
FOTOS = dict(
    F1=dict(f=U2 + 'F1_Flugzeug_1918_gerades_Kreuz.jpg_9b273882.jpg', c=(.004, .01, .996, .992)),
    F2=dict(f=OR + 'F2_A7V_Gretchen_gerades_Kreuz.jpg', c=(0., .185, 1., 1.), hoch=1, farbe=1),
    F3=dict(f=U2 + 'F3_Beutepanzer_Mark_IV_1918.jpg_4503dd0d.jpg', c=(.003, .01, .997, .99), neutral=(.27, .36, .37, .66)),
    F4=dict(f=U2 + 'F4_A7V_Mephisto.jpg_f86513fb.jpg', c=(.003, .01, .997, .99)),
    F5=dict(f=U2 + 'F5_A7V_Elfriede_altes_Kreuz.jpg_fc78454c.jpg', c=(.003, .01, .997, .99), strich=(1145, 478, 1143, 551, 11)),
    F6=dict(f=U2 + 'F6_Tiger_121_Tunis_1943.jpg_89e05ffe.jpg', c=(.003, .01, .997, .985)),
    F7=dict(f=__import__('glob').glob(U2 + 'F7_*')[0], c=(.003, .01, .997, .99)),
    T34=dict(f=U2 + 'T-34_german.jpg_9e862402.jpg', c=(.002, .004, .998, .996), neutral=(.22, .17, .33, .35)),
    bf110=dict(f=FP + '131217.jpg', c=(.012, .03, .988, .985), farbe=1, kratzer=1, haare=(((.5065, .897), (.511, .87), (.517, .833)), ((.597, .328), (.607, .306), (.616, .288), (.609, .252)), ((.436, .303), (.460, .292), (.486, .276), (.545, .268)), ((.302, .256), (.313, .247)), ((.032, .246), (.045, .236), (.067, .227)), ((.972, .558), (.981, .524), (.975, .497)), ((.1075, .885), (.1075, .922)), ((.972, .85), (.980, .835), (.990, .85)), ((.388, .60), (.372, .635)))),
    pz4=dict(f=FP + '140947.jpg', c=(.01, .015, .99, .985), farbe=1),
    pz4nah=dict(f=FP + '140945.jpg', c=(.01, .015, .99, .985), farbe=1),
    familie=dict(f=FP + '73000.jpg', c=(.01, .015, .99, .985), farbe=1),
    schnee=dict(f=FP + '175226.jpg', c=(.035, .06, .985, .955), farbe=1))


def ansehen():
    import openvino as ov
    from vor import netz, durch, farbraum, fuehre
    os.makedirs(FO, exist_ok=True)
    for n in sys.argv[1:] or FOTOS:
        P = FOTOS[n]; im = cv2.imread(P['f']); h, w = im.shape[:2]; a, b, c, d = P['c']; im = im[int(b * h):int(d * h), int(a * w):int(c * w)]; h, w = im.shape[:2]
        if P.get('hoch'):
            up = netz(BK + '../nb/up/x4.onnx', (1, 3, 360, 640), 'bf16'); k = 640 / w; q = cv2.resize(im, (640, int(h * k)), interpolation=cv2.INTER_AREA); hh = q.shape[0]; ys = [0] if hh <= 360 else [0, hh - 360]
            q = cv2.copyMakeBorder(q, 0, max(0, 360 - hh), 0, 0, cv2.BORDER_REFLECT_101); T = durch(up, (np.repeat(cv2.cvtColor(q[y:y + 360], 6)[None, None].astype('f4') / 255, 3, 1) for y in ys), lambda z: z[1].copy())
            g = np.zeros((max(hh, 360) * 4, 2560), 'f4'); s = g * 0
            for y, t in zip(ys, T): m = np.minimum(np.arange(1440) + 1, 1440 - np.arange(1440)).clip(1, 160)[:, None] / 160.; g[y * 4:y * 4 + 1440] += t * m; s[y * 4:y * 4 + 1440] += m
            g = (g / s)[:hh * 4]; g = g * .75 + .25 * cv2.resize(cv2.cvtColor(im, 6), g.shape[::-1], interpolation=2).astype('f4') / 255; im = cv2.cvtColor((g.clip(0, 1) * 255).astype('u1'), 8); h, w = im.shape[:2]
        if P.get('kratzer'):                                               # Haare und Kratzer nur auf glatten Flaechen
            g = cv2.cvtColor(im, 6); k = cv2.getStructuringElement(2, (23, 23)); bh = cv2.morphologyEx(g, cv2.MORPH_BLACKHAT, k); wh = cv2.morphologyEx(g, cv2.MORPH_TOPHAT, k); gl = cv2.blur(cv2.Canny(cv2.GaussianBlur(g, (0, 0), 4), 25, 60).astype('f4'), (141, 141)); hell = cv2.blur(g, (101, 101)) > 165
            m = (((bh > 20) | (wh > 24)) & (gl < 10) & hell).astype('u1') * 255; m[int(.20 * h):int(.62 * h), int(.03 * w):int(.68 * w)] = 0; 
            m = cv2.dilate(m, k[6:17, 6:17])
            for q in P.get('haare', ()): cv2.polylines(m, [np.int32([(x * w, y * h) for x, y in q])], False, 255, 13)
            print(n, 'Kratzer', round(float((m > 0).mean()), 4)); im = cv2.inpaint(im, m, 7, cv2.INPAINT_TELEA)
        if P.get('farbe'):
            g = cv2.cvtColor(im, 6).astype('f4') / 255; lo, hi = map(float, np.percentile(g, (.4, 99.6))); g = ((g - lo) / (hi - lo)).clip(0, 1); dd = netz(BK + '../ana/ddc/ddcolor.onnx', (1, 3, 512, 512), 'f32')
            ab = durch(dd, [np.repeat(cv2.resize(g, (512, 512), interpolation=3)[None, None], 3, 1)], lambda y: y.transpose(1, 2, 0).copy())[0]; kw = 1280; kh = int(h * kw / w); gk = cv2.resize(g, (kw, kh), interpolation=3); ab = cv2.resize(ab, (kw, kh), interpolation=2)
            L = cv2.cvtColor(np.repeat(gk[..., None], 3, 2), cv2.COLOR_BGR2LAB)[..., :1]; q = cv2.cvtColor(np.concatenate([L, farbraum(ab, L[..., 0], P.get('sat', 1.))], 2), cv2.COLOR_LAB2BGR).clip(0, 1) - gk[..., None]; im = ((cv2.resize(q, (w, h)) + g[..., None]).clip(0, 1) * 255 + .5).astype('u1')
        if P.get('neutral'):                                               # Blaustich im Kreuz herausnehmen
            a, b, c, d = P['neutral']; m = np.zeros((h, w), 'f4'); m[int(b * h):int(d * h), int(a * w):int(c * w)] = 1; m = cv2.GaussianBlur(m, (0, 0), w / 160); l = cv2.cvtColor(im.astype('f4') / 255, cv2.COLOR_BGR2LAB); bl = np.clip((-l[..., 2] - 0.) / 5, 0, 1) * m
            bl = cv2.GaussianBlur(cv2.dilate(bl, np.ones((9, 9))), (0, 0), 3); l[..., 1] *= 1 - bl; l[..., 2] = l[..., 2] * (1 - bl) + 1.5 * bl; im = (cv2.cvtColor(l, cv2.COLOR_LAB2BGR).clip(0, 1) * 255 + .5).astype('u1')
        if P.get('strich'):                                                # unterbrochener Buchstabe (l in Elfriede) wie im Original geschlossen
            x0, y0, x1, y1, b = P['strich']; m = np.zeros((h, w), 'f4'); cv2.line(m, (x0, y0), (x1, y1), 1., b, cv2.LINE_AA); m = cv2.GaussianBlur(m, (0, 0), 1.8)[..., None] * .82; ko = cv2.GaussianBlur(np.random.default_rng(1).normal(0, 9, (h, w, 1)).astype('f4'), (0, 0), 1.2)[..., None] * 1.6; im = np.clip(im * (1 - m) + (np.array((196, 204, 204), 'f4') + ko) * m, 0, 255).astype('u1')
        cv2.imwrite(FO + n + '.jpg', im, [1, 96])
        # Tiefe: Gesamtbild, dazu 2x3 Kacheln fuer feine Kanten
        da = netz(BK + '../ana/onx/da.onnx', (1, 3, 392, 686), 'bf16'); ein = lambda q: ((cv2.resize(q, (686, 392), interpolation=3)[..., ::-1].astype('f4') / 255 - [.485, .456, .406]) / [.229, .224, .225]).astype('f4').transpose(2, 0, 1)[None]
        K = [(0, 0, w, h)] + [(int(x), int(y), int(x + w * .5), int(y + h * .5)) for y in (0, h * .5) for x in (0, w * .25, w * .5)] + [(int(w * .1), int(h * .25), int(w * .6), int(h * .75)), (int(w * .4), int(h * .25), int(w * .9), int(h * .75))]
        T = durch(da, (ein(im[y0:y1, x0:x1]) for x0, y0, x1, y1 in K), lambda t: np.array(t)); kw = 1600; kh = int(h * kw / w); g0 = cv2.resize(T[0], (kw, kh), interpolation=2); lo, hi = map(float, np.percentile(g0, (1, 99))); g0 = (g0 - lo) / (hi - lo); f = kw / w; s = np.zeros((kh, kw), 'f4'); g = s + 1e-3; s = g0 * 1e-3
        for (x0, y0, x1, y1), t in zip(K[1:], T[1:]):
            x0, y0, x1, y1 = [int(v * f) for v in (x0, y0, x1, y1)]; y1 = min(y1, kh); x1 = min(x1, kw); t = cv2.resize(t, (x1 - x0, y1 - y0), interpolation=2); r = g0[y0:y1, x0:x1]; A = np.polyfit(t[::8, ::8].ravel(), r[::8, ::8].ravel(), 1); t = t * A[0] + A[1] if A[0] > 0 else r
            m = np.outer(np.hanning(y1 - y0 + 2)[1:-1], np.hanning(x1 - x0 + 2)[1:-1]).astype('f4') + 1e-3; s[y0:y1, x0:x1] += t * m; g[y0:y1, x0:x1] += m
        z = s / g; z = cv2.GaussianBlur(g0, (0, 0), 12) + z - cv2.GaussianBlur(z, (0, 0), 12); L = cv2.resize(cv2.cvtColor(im, 6), (kw, kh), interpolation=3).astype('f4') / 255; z = fuehre(L, np.dstack([z, z]), 6, 2e-3)[..., 0]
        cv2.imwrite(FO + n + '_d.png', (z.clip(0, 1) * 255 + .5).astype('u1')); print(n, im.shape[1], im.shape[0], flush=True)


# ------------------------------------------------------------------ raeumlich abfilmen
from motor import W, H, QX, QY, XX, YY, kl, ss, mix, gross, funken, dunst
NP = 26


def fuelle(im, m):
    """Luecken aus der Umgebung fuellen (Bildpyramide)"""
    py = [(im * m[..., None], m)]
    while min(py[-1][1].shape) > 4: a, b = py[-1]; s = (max(1, a.shape[1] // 2), max(1, a.shape[0] // 2)); py.append((cv2.resize(a, s, interpolation=3), cv2.resize(b, s, interpolation=3)))
    a, b = py[-1]; c = a / np.maximum(b, 1e-4)[..., None]
    for a, b in py[-2::-1]: u = cv2.resize(c, (a.shape[1], a.shape[0])); k = np.clip(b, 0, 1)[..., None]; c = np.where(k > 1e-3, a / np.maximum(k, 1e-3), 0) * k + u * (1 - k)
    return c


class Foto:
    """Foto in 26 Tiefenebenen; dahinter verdeckte Stellen sind ergaenzt.

    a/b = (u, v, sichtbare Breite) am Anfang/Ende; tx, ty = seitliche/senkrechte Fahrt (Pixel, Anfang/Ende);
    dol = Fahrt in die Tiefe (Anfang/Ende); fo = Tiefe, um die sich alles dreht; un = Unschaerfe ausserhalb; li = wanderndes Licht
    """
    def __init__(s, n, a, b, tx=(60, -60), ty=(0, 0), dol=(-.04, .20), fo=.45, un=(0, 0), li=.30, dreh=(0, 0), scharf=.35, zk=1.):
        im = cv2.imread(FO + n + '.jpg'); d = cv2.imread(FO + n + '_d.png', 0).astype('f4') / 255; bm = min(a[2], b[2]); q = min(W * 1.06 / (bm * im.shape[1]), 1.2); im = cv2.resize(im, None, fx=q, fy=q, interpolation=3 if q < 1 else 2)
        g = cv2.GaussianBlur(im, (0, 0), 1.4).astype('f4'); im = np.clip(im + scharf * (im - g), 0, 255).astype('f4'); s.h, s.w = h, w = im.shape[:2]; d = np.clip(.5 + (d - .5) * zk, 0, 1)
        d = cv2.medianBlur((cv2.resize(d, (w, h)) * 255).clip(0, 255).astype('u1'), 7).astype('f4') / 255; ks = int(w / 95) | 1; lo_, hi_ = cv2.erode(d, np.ones((ks, ks))), cv2.dilate(d, np.ones((ks, ks))); d = np.where(hi_ - lo_ > .06, np.where(d > lo_ * .72 + hi_ * .28, hi_, lo_), d); d = cv2.medianBlur(cv2.medianBlur((d * 255).astype('u1'), 7), 7).astype('f4') / 255
        s.zk = cv2.GaussianBlur(cv2.resize(d, (w // 4, h // 4), interpolation=3), (0, 0), 3); jr = int(w / 360) | 1; J = ((cv2.dilate(d, np.ones((jr, jr))) - d) > .055).astype('u1'); s.P = []; e = 1 / NP
        el = lambda r: cv2.getStructuringElement(2, (2 * r + 1, 2 * r + 1)); R = int(w * .045); u2 = lambda m, r: cv2.resize(cv2.dilate(cv2.resize(m, None, fx=.25, fy=.25, interpolation=3), el(max(1, r // 4))), (w, h), interpolation=0)
        for i in range(NP):
            lo = i * e; own = ((d >= lo) & (d < lo + e)).astype('u1') if i < NP - 1 else (d >= lo).astype('u1')
            if i and own.sum() < 60: continue
            near = (d >= lo + e).astype('u1')
            if i == 0: al = np.ones((h, w), 'f4')
            else: gr = cv2.morphologyEx(own, cv2.MORPH_OPEN, el(max(2, w // 500))); al = own | (near & cv2.dilate(own, el(9))) | (near & u2(gr, R)); al = cv2.GaussianBlur(al.astype('f4'), (0, 0), .8)
            val = ((d >= lo - 1.5 * e) & (d < lo + 2.6 * e)).astype('u1') & (1 - J)
            if val.sum() < 200: val = own if own.sum() > 200 else np.ones_like(own)
            if i: ys, xs = np.flatnonzero(al.max(1) > .004), np.flatnonzero(al.max(0) > .004); p = 40; y0, y1, x0, x1 = max(0, ys[0] - p), min(h, ys[-1] + p), max(0, xs[0] - p), min(w, xs[-1] + p)
            else: y0, y1, x0, x1 = 0, h, 0, w
            I, v_, hh, ww = im[y0:y1, x0:x1], val[y0:y1, x0:x1], y1 - y0, x1 - x0
            if v_.sum() < 200: v_ = np.ones_like(v_)
            c = fuelle(cv2.resize(I, None, fx=.5, fy=.5, interpolation=3), cv2.resize(v_.astype('f4'), (int(round(ww * .5)), int(round(hh * .5))), interpolation=3)); c = cv2.resize(c, (ww, hh)); vm = cv2.GaussianBlur(cv2.erode(v_, np.ones((3, 3))).astype('f4'), (0, 0), .7)[..., None]; c = c * (1 - vm) + I * vm
            s.P.append((lo + e / 2 if i else 0., x0, y0, np.dstack([c, al[y0:y1, x0:x1] * 255]).clip(0, 255).astype('u1')))
        s.tx, s.ty, s.dol, s.fo, s.un, s.li, s.dr = tx, ty, dol, fo, un, li, dreh; s.a, s.b = s.klemm(*a, 0), s.klemm(*b, 1)

    def klemm(s, u, v, b, i):                                               # in keiner Ebene darf der Fotorand sichtbar werden
        t, r, D, fo = abs(s.tx[i]), abs(s.ty[i]), s.dol[i], s.fo; e = 1 + 1.8 * abs(s.dr[i]); g = lambda S: [((W / 2 * e + t * abs(q - fo)) / (S * (1 + D * q) / (1 + D * fo)), (H / 2 * e + r * abs(q - fo)) / (S * (1 + D * q) / (1 + D * fo))) for q in (0., 1.)]
        for _ in range(60):
            S = W / (b * s.w); mx, my = max(p for p, _ in g(S)), max(p for _, p in g(S))
            if mx <= s.w / 2 and my <= s.h / 2: break
            b *= .985
        return min(max(u * s.w, mx), s.w - mx) / s.w, min(max(v * s.h, my), s.h - my) / s.h, b

    def bild(s, p):
        """p = 0..1 (schon geglaettet) -> Bild float 0..1, Tiefe 480x270, Funktion Fotopunkt -> Bildpunkt"""
        q_ = lambda x: mix(x[0], x[1], p); b = s.a[2] * (s.b[2] / s.a[2]) ** p; r = (b - s.a[2]) / (s.b[2] - s.a[2]) if abs(s.b[2] - s.a[2]) > 1e-4 else p; u, v = mix(s.a[0], s.b[0], r), mix(s.a[1], s.b[1], r)
        tx, ty, dol, fo, un, dr = q_(s.tx), q_(s.ty), q_(s.dol), s.fo, q_(s.un), q_(s.dr); S = W / (b * s.w); o = np.zeros((H, W, 3), 'f4'); cc, sn = math.cos(dr), math.sin(dr)
        for q, x0, y0, im in s.P:
            k = S * (1 + dol * q) / (1 + dol * fo); X = W / 2 + tx * (q - fo) - u * s.w * k; Y = H / 2 + ty * (q - fo) - v * s.h * k; h, w = im.shape[:2]; r = abs(q - fo) * un; A = np.float32([[k, 0, X + x0 * k], [0, k, Y + y0 * k]])
            if dr: A = np.float32([[cc, -sn, W / 2 - cc * W / 2 + sn * H / 2], [sn, cc, H / 2 - sn * W / 2 - cc * H / 2]]) @ np.vstack([A, [0, 0, 1]]).astype('f4')
            m = int(3 * r) + 2; E = A[:, :2] @ np.float32([[0, w, 0, w], [0, 0, h, h]]) + A[:, 2:]; ax, ay, bx, by = (max(0, int(E[0].min()) - m), max(0, int(E[1].min()) - m), min(W, int(E[0].max()) + m + 1), min(H, int(E[1].max()) + m + 1)) if q else (0, 0, W, H)
            if bx - ax < 3 or by - ay < 3: continue
            A = A.copy(); A[:, 2] -= (ax, ay); z = cv2.warpAffine(im, A, (bx - ax, by - ay), flags=2 if k > 1.25 else 1, borderMode=0 if q else 1)
            if r > 1.2: f = 2 if r < 5 else 4; c = z.shape; z = cv2.resize(cv2.GaussianBlur(cv2.resize(z, (max(1, c[1] // f), max(1, c[0] // f)), interpolation=3), (0, 0), r / f), (c[1], c[0]))
            if not q: o[:] = z[..., :3]; continue
            m = cv2.merge([z[..., 3]] * 3).astype('f4') / 255; R = o[ay:by, ax:bx]; R += (z[..., :3].astype('f4') - R) * m
        c = 1 / S; mx = (u * s.w + (QX * 4 + 1.5 - W / 2) * c) / 4; my = (v * s.h + (QY * 4 + 1.5 - H / 2) * c) / 4; z = cv2.remap(s.zk, mx, my, 1, borderMode=1); e = (1 + dol * z) / (1 + dol * fo); mx = (u * s.w + (QX * 4 + 1.5 - W / 2 - tx * (z - fo)) * c / e) / 4; my = (v * s.h + (QY * 4 + 1.5 - H / 2 - ty * (z - fo)) * c / e) / 4; z = cv2.remap(s.zk, mx, my, 1, borderMode=1)
        if s.li:                                                           # wanderndes Licht: Koerperlichkeit aus der Tiefe
            sg = 1 if s.tx[1] <= s.tx[0] else -1; lx = W / 2 - sg * W * .42 + sg * W * .84 * p; ly = H * .22; zz = cv2.GaussianBlur(z, (0, 0), 5) * 60; gx, gy = [np.clip(cv2.Sobel(zz, 5, *d, ksize=3) / 8, -3, 3) for d in ((1, 0), (0, 1))]; dx, dy = (QX * 4 - lx) / 1000, (QY * 4 - ly) / 850
            n = np.sqrt(gx * gx + gy * gy + 1); g = np.sqrt(dx * dx + dy * dy + .55); f = np.clip(1.42 * (gx * dx + gy * dy + .74) / (n * g) * np.exp(-(dx * dx + dy * dy) * .36) + .18, 0, 1.22); o *= (1 - s.li + s.li * gross(cv2.GaussianBlur(f.astype('f4'), (0, 0), 2.2)))[..., None]
        def ort(fu, fv):                                                   # Fotopunkt (0..1) -> Bildpunkt
            q = float(s.zk[int(kl(fv, 0, .999) * s.zk.shape[0]), int(kl(fu, 0, .999) * s.zk.shape[1])]); k = S * (1 + dol * q) / (1 + dol * fo); x, y = W / 2 + tx * (q - fo) + (fu - u) * s.w * k, H / 2 + ty * (q - fo) + (fv - v) * s.h * k
            return (x - W / 2) * cc - (y - H / 2) * sn + W / 2, (x - W / 2) * sn + (y - H / 2) * cc + H / 2, k
        return o / 255, z, ort


if __name__ == '__main__': ansehen()
