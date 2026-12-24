"""Yaka yamaları, gerçek ölçülerle modellenir (kabartma + iplik iplik işleme). Ölçü: TM-E 30-451 (1945) Tafel XX/XXI; metal kurukafa 2,3 x 2,2 cm, "Danziger" tipi, çenesiz.
Çıktı KG/img: b_kopf.png (yalnız rozet), c_heer.png, c_runen.png, c_rang.png, c_tk.png + _d.png derinlikleri"""
import cv2, numpy as np, os
KG = os.environ['KG']; I = KG + '/img/'; rg = np.random.default_rng(7); B = lambda a, s: cv2.GaussianBlur(np.float32(a), (0, 0), s)
def pol(h, w, P): m = np.zeros((h, w), 'u1'); cv2.fillPoly(m, [np.round(np.float32(P) * 16).astype('i4')], 255, 16, 4); return m.astype('f4') / 255
def gur(h, w, s, sd=0): r = np.random.default_rng(sd + 40); return cv2.resize(r.normal(0, 1, (max(2, int(h / s)), max(2, int(w / s)))).astype('f4'), (w, h), interpolation=2)
def norm(z, k): z = np.float32(z); x, y = cv2.Sobel(z, 5, 1, 0, ksize=3) / 8 * k, cv2.Sobel(z, 5, 0, 1, ksize=3) / 8 * k; q = 1 / np.sqrt(1 + x * x + y * y); return -x * q, -y * q, q
smax = lambda a, b, k=.05: np.maximum(a, b) + np.maximum(k - np.abs(a - b), 0) ** 2 / (4 * k)
def rozet(n=1150):
    """metal rozet: görseldeki metal baş, kemikler gerçek "Danziger" rozetindeki gibi kısa ve başın arkasında, mat çinko tonu"""
    k = cv2.imread(KG + '/../kap/kd/schaedel.png', -1).astype('f4'); P = lambda q: B(pol(790, 800, q), 1.)
    kopf = P([(448, 47), (560, 62), (640, 115), (688, 190), (699, 260), (682, 340), (642, 400), (612, 440), (560, 446), (500, 436), (458, 440), (447, 493), (390, 480), (330, 455), (272, 408), (281, 390), (300, 360), (291, 325), (262, 305), (235, 285), (232, 255), (255, 243), (262, 215), (285, 150), (340, 88), (400, 55)])
    z = n / 690; T = np.arange(n, dtype='f4') / z; X, Y = np.meshgrid(T, T); al = k[..., 3] / 255; cx, cy = 345., 300.
    # baş: 24 derece doğrultulur, yandan görünen sağ şakak daraltılır, tepe çenenin üstüne ortalanır
    t = np.radians(24); x = X - cx; y = Y - cy; x = x + .10 * np.clip(-y, -60, 230) * .55 + np.where(x > 95, (x - 95) * .32, 0); mx = 440 + x * np.cos(t) - y * np.sin(t); my = 268 + x * np.sin(t) + y * np.cos(t); hm = lambda q: cv2.remap(np.float32(q), np.float32(mx), np.float32(my), cv2.INTER_CUBIC)
    m = (hm(kopf * al)).clip(0, 1); HC = hm(k[..., :3])
    # kemikler: aynı kemiğin dört aynası, ağız hizasında çaprazlanır
    bm = P([(398, 492), (440, 508), (548, 584), (622, 590), (618, 662), (560, 708), (486, 712), (480, 640), (392, 516)]) * al; w0 = np.radians(48); C = np.zeros((n, n, 3), 'f4'); A = np.zeros((n, n), 'f4'); kx, ky = cx - 6, cy + 132; W0 = np.radians(27)
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        u = (X - kx) * sx; v = (Y - ky) * sy; r = u * np.cos(W0) + v * np.sin(W0) - 44; q = -u * np.sin(W0) + v * np.cos(W0); bx = 395 + r * np.cos(w0) - q * np.sin(w0); by = 488 + r * np.sin(w0) + q * np.cos(w0); f = lambda d: cv2.remap(np.float32(d), np.float32(bx), np.float32(by), cv2.INTER_CUBIC); g = f(bm).clip(0, 1); sh = B(np.roll(g, (int(5 * z), int(3 * z)), (0, 1)), 6 * z)
        c = f(k[..., :3]) * (.80 if sy < 0 else .94); C = C * (1 - .6 * sh)[..., None]; C = C * (1 - g[..., None]) + c * g[..., None]; A = np.maximum(A, g)
    sh = B(np.roll(m, (int(6 * z), int(4 * z)), (0, 1)), 9 * z); C = C * (1 - .80 * sh)[..., None]; C = C * (1 - m[..., None]) + HC * m[..., None]; A = np.maximum(A, m)
    l = C.mean(2) / 255; l = np.clip((l - .04) * 1.12, 0, 1) ** .92; l = l - .22 * np.clip(l - .62, 0, 1); pat = 1 + .055 * gur(n, n, 34, 5) + .04 * gur(n, n, 9, 6) + .025 * gur(n, n, 2, 8); l = np.clip(l * pat, 0, 1); l += .9 * (l - B(l, 2.2)) * .5
    Z = B(l, 5) * .35 + .65 * np.clip(cv2.distanceTransform((A > .5).astype('u1'), 2, 5) / (n * .17), 0, 1) ** .5; return np.dstack([(l * 232)[..., None] * np.float32((.99, 1., .985)), A * 255]).astype('f4'), np.clip(Z, 0, 1)
def tuch(h, w, sd=0):
    """siyah yün keçe: lif lif"""
    r = np.random.default_rng(sd); z = gur(h, w, 2.2, sd) * .5 + gur(h, w, 5, sd + 1) * .7 + gur(h, w, 60, sd + 2) * .35; f = np.zeros((h, w), 'u1')
    for _ in range(int(h * w / 170)):
        x, y = r.uniform(0, w), r.uniform(0, h); a = r.uniform(0, 6.3); P = [(x, y)]
        for _ in range(5): a += r.normal(0, .5); x += 5.5 * np.cos(a); y += 5.5 * np.sin(a); P.append((x, y))
        cv2.polylines(f, [np.round(np.float32(P) * 8).astype('i4')], False, int(r.uniform(40, 170)), 1, 16, 3)
    z += B(f.astype('f4') / 255, .7) * 3.; nx, ny, nz = norm(z, .55); l = np.clip(.60 - .42 * nx - .46 * ny, .1, 1.6); return (l * 33 + 5 + B(f.astype('f4') / 255, .8) * 16)[..., None] * np.float32((1.03, 1., .985))
def form(h, w, P, r=16):   # yuvarlatılmış köşeli paralelkenar
    m = np.zeros((h, w), 'u1'); cv2.fillPoly(m, [np.int32(P)], 255, 16); m = B(m.astype('f4') / 255, r); return np.clip((m - .5) * r * .9 + .5, 0, 1)
def rand(t, m, w=26): d = cv2.distanceTransform((m > .5).astype('u1'), 2, 5); k = np.clip(d / w, 0, 1); b = np.gradient(B(k, 5)); return t * (.42 + .58 * np.sqrt(k))[..., None] * np.clip(1 - 9 * (b[0] + b[1]), .55, 1.8)[..., None]   # içe kıvrılmış kenar
def stick(t, teile, hoch=1.):
    """makine işlemesi: her parça kendi iplik yönünde (maske, açı)"""
    h, w = t.shape[:2]; X, Y = np.meshgrid(np.arange(w, dtype='f4'), np.arange(h, dtype='f4')); al = np.zeros((h, w), 'f4')
    for m, an in teile:
        an = np.radians(an); jit = gur(h, w, 26, int(abs(an) * 100) + 3) * 1.1 + gur(h, w, 9, 77) * .35; q = X * -np.sin(an) + Y * np.cos(an) + jit; l = X * np.cos(an) + Y * np.sin(an); v = q / 5.0; fr = v - np.floor(v); idx = np.floor(v).astype('i4'); rn = np.random.default_rng(5).normal(0, 1, 4096).astype('f4')[idx % 4096]
        kante = (B(m, 3) + rn * .10 > .5).astype('f4'); kante = B(kante, .9); rund = np.sqrt(np.clip(1 - (2 * fr - 1) ** 2, 0, 1)); d = cv2.distanceTransform((kante > .5).astype('u1'), 2, 5); wo = np.clip(d / 20, 0, 1); hb = B(np.sqrt(wo), 4); gy, gx = np.gradient(hb); li = 1 - 7. * (gx * .55 + gy * .83); faser = .5 + .5 * np.sin(l * .55 + rn * 9 + fr * 5)
        c = (.36 + .64 * rund ** .8) * (.86 + .07 * rn) * np.clip(li, .45, 1.35) * (.90 + .10 * faser) * (.62 + .38 * np.sqrt(wo)); c = c * 196
        sh = B(np.roll(kante, (9, 8), (0, 1)), 6); t = t * (1 - .62 * sh * (1 - kante))[..., None]; t = t * (1 - kante[..., None]) + c[..., None] * np.float32((1.0, .985, .965)) * kante[..., None]; al = np.maximum(al, kante)
    return t, al
def yaz(n, t, m, z): cv2.imwrite(I + n + '.png', np.dstack([t.clip(0, 255), np.clip(m, 0, 1) * 255]).astype('u1')); cv2.imwrite(I + n + '_d.png', (z.clip(0, 1) * 255).astype('u1'))
def ell(h, w, c, r, a=0): m = np.zeros((h, w), 'u1'); cv2.ellipse(m, (tuple(map(float, c)), (2. * r[0], 2. * r[1]), float(a)), 255, -1, 16); return m.astype('f4') / 255
def main():
    b, bz = rozet(); cv2.imwrite(I + 'b_kopf.png', b.clip(0, 255).astype('u1')); cv2.imwrite(I + 'b_kopf_d.png', (bz * 255).astype('u1'))
    k = cv2.copyMakeBorder(b, 60, 60, 60, 60, 0); zk = cv2.copyMakeBorder(bz, 60, 60, 60, 60, 0); cv2.imwrite(I + 'c_kopf.png', k.clip(0, 255).astype('u1')); cv2.imwrite(I + 'c_kopf_d.png', (zk * 255).astype('u1'))
    # Heer: dik paralelkenar, pembe biye, dikiş, metal rozet
    h, w = 1500, 1360; P = np.float32([(60, 70), (740, 70), (1300, 1430), (620, 1430)]); m = form(h, w, P, 26); d = cv2.distanceTransform((m > .5).astype('u1'), 2, 5); inn = np.clip((d - 46) / 3, 0, 1); t = tuch(h, w, 1) * (.55 + .45 * np.clip((d - 46) / 26, 0, 1))[..., None]
    X, Y = np.meshgrid(np.arange(w, dtype='f4'), np.arange(h, dtype='f4')); web = .90 + .06 * np.sin((X + Y) * 1.05) + .05 * np.sin((X - Y) * 1.05) + .03 * gur(h, w, 8); rohr = np.sqrt(np.clip(1 - ((d - 23) / 25) ** 2, .05, 1)); gy, gx = np.gradient(B(np.clip(d / 24, 0, 1), 4)); li = np.clip(1 - 4 * (gx * .5 + gy * .8), .6, 1.3); pk = np.float32((168, 156, 207)) * (rohr * web * li * .92)[..., None]; t = pk * (1 - inn[..., None]) + t * inn[..., None]
    na = np.zeros((h, w), 'u1'); cs, _ = cv2.findContours((d > 76).astype('u1'), 0, 1); c = cs[0][:, 0]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
    for a in np.arange(0, s[-1] - 30, 38): cv2.line(na, *[tuple(int(np.interp(a + o, s, c[:, i])) for i in (0, 1)) for o in (0, 24)], 255, 4, 16)
    q = B(na.astype('f4') / 255, 1.); t = t * (1 - .5 * B(np.roll(q, 3, 0), 4))[..., None]; t = t * (1 - q[..., None] * .8) + q[..., None] * .8 * np.float32((74, 74, 72))
    g = 570 / 1150; r = cv2.resize(b, None, fx=g, fy=g, interpolation=3); rz = cv2.resize(bz, r.shape[1::-1]); n = r.shape[0]; x0, y0 = 680 - n // 2, 740 - n // 2; A = np.zeros((h, w), 'f4'); A[y0:y0 + n, x0:x0 + n] = r[..., 3] / 255; Q = np.zeros((h, w, 3), 'f4'); Q[y0:y0 + n, x0:x0 + n] = r[..., :3]; t = t * (1 - .8 * B(np.roll(A, (16, 13), (0, 1)), 12))[..., None]; t = t * (1 - A[..., None]) + Q * A[..., None]; Z = np.full((h, w), .35, 'f4') * np.clip(d / 40, 0, 1); Z[y0:y0 + n, x0:x0 + n] += rz * .6; yaz('c_heer', t, m, Z)
    # SS: siyah yün, kenarsız er yaması (levha oranı 314 x 210)
    h, w = 960, 1500; PL = [(60, 80), (1160, 80), (1440, 880), (340, 880)]; PR = [(w - x, y) for x, y in PL]
    def basis(P, sd): m = form(h, w, P, 13); return rand(tuch(h, w, sd), m), m
    t, m = basis(PL, 3); f = 3.75; ru = [(25, 10), (63, 0), (52, 60), (95, 52), (68, 150), (30, 155), (43, 91), (0, 98)]; T = []
    for ox in (405, 405 + 108 * f): T.append((pol(h, w, [(ox + x * f, 190 + y * f) for x, y in ru]), 8))
    t, a = stick(t, T); yaz('c_runen', t, m, .4 * m + .4 * B(a, 5))
    t, m = basis(PR, 5); Z = .4 * m   # iki metal yıldız: dört yüzlü piramit, basamaklı
    for cx, cy in ((590, 610), (910, 350)):
        X, Y = np.meshgrid(np.arange(w, dtype='f4') - cx, np.arange(h, dtype='f4') - cy); u, v = (X + Y) / 1.4142, (X - Y) / 1.4142; dd = np.maximum(np.abs(u), np.abs(v)); q = np.clip((100 - dd) / 1.6, 0, 1); z = np.clip((100 - dd) / 100, 0, 1); z = np.where(dd > 84, .10, np.where(dd > 34, .16 + .30 * (84 - dd) / 50 + .03 * np.sin(np.abs(np.where(np.abs(u) > np.abs(v), v, u)) * .75), .62)); z = B(z.astype('f4'), 1.4) + gur(h, w, 3) * .002; nx, ny, nz = norm(z, 100)
        l = np.clip(-.5 * nx - .62 * ny + .6 * nz, 0, 1); c = (.16 + .62 * l + .30 * l ** 9) * (.94 + .05 * gur(h, w, 12, 4)) * 235; t = t * (1 - .7 * B(np.roll(q, (12, 10), (0, 1)), 9))[..., None]; t = t * (1 - q[..., None]) + c[..., None] * np.float32((.985, 1, 1)) * q[..., None]; Z = np.maximum(Z, .4 + q * z * .7)
    yaz('c_rang', t, m, Z)
    # Totenkopf-Division: işleme kurukafa, alt çeneli (Tafel XXI)
    t, m = basis(PL, 9); cx, cy = 750, 455; e = lambda x, y, rx, ry, a=0: ell(h, w, (cx + x, cy + y), (rx, ry), a); sub = lambda a, *b: np.clip(a - np.maximum.reduce(b), 0, 1); U = lambda *b: np.maximum.reduce(b); AU = [e(-22, 5, 46, 40, -8), e(112, -6, 46, 40, 8), pol(h, w, [(cx + 40, cy + 46), (cx + 72, cy + 98), (cx + 16, cy + 98)])]
    kn = []
    for x, y, s, a in ((-250, 40, -1, 18), (-215, 160, -1, -32), (272, 26, 1, -18), (248, 146, 1, 32)): kn.append(U(e(x, y - 26, 38, 30, a), e(x, y + 26, 38, 30, a), e(x - s * 60, y, 60, 27, a)))
    sch = U(e(20, -95, 215, 170), e(40, 30, 168, 110)); ob = sub(U(sch, e(36, 95, 128, 62)), *AU); kief = pol(h, w, [(cx - 118, cy + 92), (cx - 78, cy + 128), (cx - 60, cy + 196), (cx + 128, cy + 196), (cx + 158, cy + 128), (cx + 182, cy + 92), (cx + 180, cy + 190), (cx + 162, cy + 232), (cx + 128, cy + 262), (cx + 80, cy + 276), (cx + 10, cy + 276), (cx - 42, cy + 262), (cx - 84, cy + 232), (cx - 110, cy + 190)]); za = U(*[pol(h, w, [(cx - 58 + i * 33, cy + 120 + yy), (cx - 36 + i * 33, cy + 120 + yy), (cx - 36 + i * 33, cy + 152 + yy), (cx - 58 + i * 33, cy + 152 + yy)]) for i in range(6) for yy in (0, 40)])
    li = [sub(e(20 - 118, -80, 130, 190), *AU) * (ob > .5), sub(e(20 + 130, -80, 130, 190), *AU) * (ob > .5)]
    t, a = stick(t, [(sub(kn[0], ob, kief), 100), (sub(kn[1], ob, kief), 60), (sub(kn[2], ob, kief), 80), (sub(kn[3], ob, kief), 120), (kief, 12), (ob, 86), (li[0], 68), (li[1], 108), (sub(za, *AU), 88)])
    for au in AU: q = B(au, 2)[..., None]; t = t * (1 - q) + np.float32((13, 12, 12)) * q
    yaz('c_tk', t, m, .4 * m + .4 * B(a, 5))
if __name__ == '__main__': main()
