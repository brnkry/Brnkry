# Juutilainen hook, 2.5D diorama in the manner of the Ferrari reference:
# ONE set (a long map table in a dim briefing room, the man standing behind the far edge so the table hides his lower body);
# the camera pulls back from his face and then travels sideways along the same table (fast lateral move with motion blur, never a cut);
# numbers are painted onto the table in perspective as they are spoken; a red ring is drawn around the plane on a print and the next
# scene opens inside the ring (iris transition) for the name card.
import sys, os, math, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
J = '/tmp/claude-0/-home-user-Brnkry/20fcd4ae-a45e-586b-9e5a-d5e860e017bc/scratchpad/juu/'
IL = J + 'ill/'; OD = J + 'hook/'; os.makedirs(OD, exist_ok=True)
FD = '/tmp/claude-0/fonts/'; W, H, FPS = 1080, 1920, 30
WD = json.load(open(J + 'voice/words.json'))
def wt(word, k=0):
    import re
    h = [w[1] for w in WD if re.sub(r'[^a-z0-9äöü]', '', w[0].lower()).startswith(word.lower())]; return h[k]
T_FLUG, T_94, T_UND, T_FINN, T_NAME = wt('437'), wt('94'), wt('und'), wt('finnlands'), wt('ilmari')
TOTAL = wt('der', 0) - 0.1                       # stop just before "Der junge Mann"
def ease(u): u = min(max(u, 0), 1); return u * u * (3 - 2 * u)
def eout(u): u = min(max(u, 0), 1); return 1 - (1 - u) ** 3
def font(n, z): return ImageFont.truetype(FD + n, z)
# ---------- textures ----------
def noise(w, h, base, var, blur, seed):
    r = np.random.default_rng(seed).normal(0, 1, (h // 4, w // 4))
    n = Image.fromarray(np.uint8(np.clip(128 + r * 40, 0, 255))).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(blur))
    a = np.asarray(n, np.float32)[..., None] / 255 - 0.5; return Image.fromarray(np.uint8(np.clip(np.array(base) + a * var, 0, 255))).convert('RGBA')
WALL = noise(2400, 1400, (54, 50, 46), 34, 4, 1); d = ImageDraw.Draw(WALL)
for i in range(5):                                   # two tall windows, overexposed, soft
    for j in range(4):
        for ox in (180, 1500): d.rectangle((ox + i * 120, 140 + j * 170, ox + i * 120 + 106, 140 + j * 170 + 156), fill=(236, 230, 214, 255))
WALL = WALL.filter(ImageFilter.GaussianBlur(2))
# long table: wood + a big map of Finland's border area (drawn), prints lie on it
TW, TT = 4800, 1400                               # table texture: x along the table, y = depth (0 = far edge)
TABLE = noise(TW, TT, (96, 70, 46), 46, 2, 2); dt = ImageDraw.Draw(TABLE)
for k in range(0, TW, 300): dt.line((k, 0, k + 40, TT), fill=(70, 50, 32, 120), width=3)   # plank joints
MAPC = (214, 200, 168)
dt.rectangle((150, 120, 4650, 1250), fill=MAPC + (255,))
rng = np.random.default_rng(4)
for k in range(260):                               # faint coastline/lake shapes
    x, y = rng.uniform(200, 4600), rng.uniform(160, 1200); r = rng.uniform(10, 60)
    dt.ellipse((x - r, y - r * 0.6, x + r, y + r * 0.6), outline=(150, 140, 116, 255), width=2)
for k in range(9): dt.line((150 + k * 500, 120, 150 + k * 500, 1250), fill=(170, 158, 130, 255), width=2)
for k in range(4): dt.line((150, 120 + k * 300, 4650, 120 + k * 300), fill=(170, 158, 130, 255), width=2)
TABLE = TABLE.filter(ImageFilter.GaussianBlur(0.8))
def prt(n, wd):
    im = Image.open(IL + n).convert('RGB'); ph = int(wd * im.height / im.width); im = im.resize((wd, ph), Image.LANCZOS)
    b = max(14, wd // 40); p = Image.new('RGBA', (wd + 2 * b, ph + 2 * b), (236, 232, 222, 255)); p.paste(im, (b, b)); return p
PRINT_A = [prt('12.jpg', 900), prt('04.jpg', 900), prt('14.jpg', 900)]
PRINT_B = prt('04.jpg', 1100)
MAN = Image.open(IL + '03.png').convert('RGBA'); MAN = MAN.crop(MAN.getbbox())
# ---------- tiny 3D ----------
def coeffs(dst, src):
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src): A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; B += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(B, float))
def proj(p, cam):
    cx, cy, cz, pitch, yaw, f = cam; x, y, z = p[0] - cx, p[1] - cy, p[2] - cz
    x, z = x * math.cos(yaw) - z * math.sin(yaw), x * math.sin(yaw) + z * math.cos(yaw)
    y, z = y * math.cos(pitch) + z * math.sin(pitch), -y * math.sin(pitch) + z * math.cos(pitch)
    return (W / 2 + f * x / z, H / 2 - f * y / z), z
def quad(can, tex, corners, cam, blur=0.0, shadow=0.0):
    pts = []
    for c in corners:
        p, z = proj(c, cam)
        if z < 0.3: return
        pts.append(p)
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]; x0, y0, x1, y1 = int(min(xs)) - 2, int(min(ys)) - 2, int(max(xs)) + 2, int(max(ys)) + 2
    if x1 < 0 or y1 < 0 or x0 > W or y0 > H: return
    cx0, cy0, cx1, cy1 = max(x0, -200), max(y0, -200), min(x1, W + 200), min(y1, H + 200)
    if cx1 <= cx0 or cy1 <= cy0: return
    tw, th = tex.size; c = coeffs([(p[0] - cx0, p[1] - cy0) for p in pts], [(0, 0), (tw, 0), (tw, th), (0, th)])
    L = tex.transform((cx1 - cx0, cy1 - cy0), Image.PERSPECTIVE, tuple(c), Image.BICUBIC)
    if shadow > 0:
        sh = Image.new('RGBA', L.size, (0, 0, 0, 0)); sh.putalpha(L.getchannel('A').point(lambda v: int(v * shadow))); paste(can, sh.filter(ImageFilter.GaussianBlur(16)), cx0 + 10, cy0 + 22)
    if blur > 0.4: L = L.filter(ImageFilter.GaussianBlur(blur))
    paste(can, L, cx0, cy0)
def paste(can, L, x, y):
    ax, ay = max(0, -x), max(0, -y)
    if ax >= L.width or ay >= L.height or x >= W or y >= H: return
    if ax or ay: L = L.crop((ax, ay, L.width, L.height))
    can.alpha_composite(L, (x + ax, y + ay))
# world: table top y=0, x -1.8 .. 13.8 (texture x), z 5.2 (near) .. 9.0 (far edge); man behind the far edge at x 0, z 9.5; wall z 12
TX0, TX1, TZ0, TZ1 = -1.8, 13.8, 4.6, 9.0
def table_pt(u, v): return (TX0 + (TX1 - TX0) * u / TW, 0.0, TZ1 - (TZ1 - TZ0) * v / TT)
def draw_table(can, cam, blur, extra):
    tex = TABLE.copy(); extra(tex)
    n = 14
    for i in range(n):                                   # strips along depth so the near part may pass the camera
        v0, v1 = TT * i / n, TT * (i + 1) / n
        sub = tex.crop((0, int(v0), TW, int(v1) + 2))
        a, b = table_pt(0, v0), table_pt(TW, v1)
        quad(can, sub, [(TX0, 0, a[2] + 0.01), (TX1, 0, a[2] + 0.01), (TX1, 0, b[2] - 0.01), (TX0, 0, b[2] - 0.01)], cam, blur=blur)
def paint(tex, text, cx, cy, size, col, k, fnt='Anton.ttf', rot=0):
    """paint/stencil a word onto the table texture (revealed left to right by k)"""
    if k <= 0: return
    f = font(fnt, size); bb = f.getbbox(text); w, h = bb[2] - bb[0] + 20, bb[3] - bb[1] + 20
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).text((10 - bb[0], 10 - bb[1]), text, font=f, fill=255)
    nz = Image.fromarray(np.uint8((np.random.default_rng(len(text)).random((h, w)) > 0.82) * 255)).filter(ImageFilter.GaussianBlur(0.8))
    m = Image.fromarray(np.uint8(np.asarray(m, np.float32) * (1 - np.asarray(nz, np.float32) / 255 * 0.5)))
    if k < 1: ImageDraw.Draw(m).rectangle((int(w * eout(k)), 0, w, h), fill=0)
    if rot: m = m.rotate(rot, expand=True, resample=Image.BICUBIC)
    L = Image.new('RGBA', m.size, col + (0,)); L.putalpha(m.point(lambda v: int(v * 0.92))); tex.alpha_composite(L, (int(cx - m.width / 2), int(cy - m.height / 2)))
# ---------- shots on the one set ----------
# camera x for the three table stations: A (man + "437"), B ("94"), C (print with the ring)
XA, XB, XC = 0.0, 4.4, 8.8
def cam_at(t):
    """pull back from the face to a high angle over the table, then two fast lateral moves along the same table, then a push down onto the print"""
    pull = ease(t / 2.0)
    x = 0.0; y = 1.95 + (3.2 - 1.95) * pull; z = 8.2 + (5.6 - 8.2) * pull; pitch = math.radians(2 + 38 * pull)
    x += (XB - XA) * ease((t - (T_94 - 0.30)) / 0.42) + (XC - XB) * ease((t - (T_UND - 0.25)) / 0.42)
    k = ease((t - (T_UND + 0.4)) / (T_FINN - 0.35 - T_UND - 0.4))
    x += 0.15 * k; y += (1.9 - 3.2) * k; z += (6.25 - 5.6) * k; pitch += math.radians(24) * k
    return (x, y, z, pitch, 0.0, 1350)
def table_extra(t):
    def fn(tex):
        def U(x): return (x - TX0) / (TX1 - TX0) * TW
        paint(tex, '437', U(XA), 420, 360, (156, 26, 22), (t - T_FLUG) / 0.45)
        paint(tex, 'FEINDFLÜGE', U(XA), 660, 130, (46, 38, 32), (t - T_FLUG - 0.4) / 0.45)
        paint(tex, '94', U(XB), 420, 390, (156, 26, 22), (t - T_94) / 0.4)
        paint(tex, 'ABSCHÜSSE', U(XB), 660, 130, (46, 38, 32), (t - T_94 - 0.35) / 0.4)
    return fn
def prints_on_table(can, cam, t, blur):
    drops = [(0.9, (-1.05, 8.45), 14, PRINT_A[0]), (1.15, (1.1, 8.5), -10, PRINT_A[1]), (T_94 + 0.2, (XB + 1.05, 8.45), 8, PRINT_A[2])]
    for td, (px, pz), rot, tex in drops:
        if t < td: continue
        k = eout((t - td) / 0.55); hgt = 1.1 * (1 - k); r = math.radians(rot + 40 * (1 - k)); wv = 0.5; hv = wv * tex.height / tex.width
        cs = [(-wv, hv), (wv, hv), (wv, -hv), (-wv, -hv)]
        quad(can, tex, [(px + a * math.cos(r) - b * math.sin(r), 0.012 + hgt, pz + a * math.sin(r) + b * math.cos(r)) for a, b in cs], cam, blur=blur, shadow=0.55)
    # the big print with the Brewster at station C
    wv = 0.95; hv = wv * PRINT_B.height / PRINT_B.width; px, pz, r = XC + 0.15, 7.15, math.radians(-4)
    cs = [(-wv, hv), (wv, hv), (wv, -hv), (-wv, -hv)]
    quad(can, PRINT_B, [(px + a * math.cos(r) - b * math.sin(r), 0.014, pz + a * math.sin(r) + b * math.cos(r)) for a, b in cs], cam, blur=blur, shadow=0.5)
    return proj((px + 0.05, 0.014, pz + 0.02), cam)[0]   # screen point of the plane on the print
def set_frame(t):
    cam = cam_at(t); can = Image.new('RGBA', (W, H), (24, 22, 20, 255))
    rack = ease((t - 0.8) / 0.9)                          # focus from the man to the table
    quad(can, WALL, [(-9, 8, 12), (19, 8, 12), (19, -2, 12), (-9, -2, 12)], cam, blur=3 + 5 * rack)
    mh = 2.55; mw = mh * MAN.width / MAN.height
    quad(can, MAN, [(XA - mw / 2, 1.95, 9.5), (XA + mw / 2, 1.95, 9.5), (XA + mw / 2, 1.95 - mh, 9.5), (XA - mw / 2, 1.95 - mh, 9.5)], cam, blur=0.6 + 7 * rack)
    draw_table(can, cam, 5.5 * (1 - rack), table_extra(t))
    plane = prints_on_table(can, cam, t, 0.7 * (1 - rack))
    # window light pool + dust in the light
    lp = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lp).polygon([(150, 0), (720, 0), (1080, 1920), (300, 1920)], fill=(255, 236, 200, 34)); can.alpha_composite(lp.filter(ImageFilter.GaussianBlur(70)))
    r = np.random.default_rng(11); dl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(dl)
    for k in range(26):                                  # a few dust motes, only inside the light, soft
        u = r.random(); y = (r.random() * H - t * 14 * (0.5 + r.random())) % H; x = 150 + (720 - 150) * u + (y / H) * (300 + (1080 - 720) * u - 150 * u) ; s = 1.5 + 2.5 * r.random()
        dd.ellipse((x - s, y - s, x + s, y + s), fill=(255, 240, 210, int(60 + 60 * r.random())))
    can.alpha_composite(dl.filter(ImageFilter.GaussianBlur(1.2)))
    return can, plane
NAME = Image.open(IL + '02.png').convert('RGBA'); NAME = NAME.crop(NAME.getbbox())
BACK = noise(W, H, (20, 22, 26), 30, 26, 9)
def name_frame(t):
    s = t - T_FINN; can = BACK.copy()
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((40, 180, 1040, 1300), fill=(120, 132, 150, 90)); can.alpha_composite(gl.filter(ImageFilter.GaussianBlur(150)))
    z = 1.0 + 0.05 * ease(s / 4); hgt = int(1500 * z); wd = int(NAME.width * hgt / NAME.height); M = NAME.resize((wd, hgt), Image.LANCZOS)
    a = np.asarray(M.getchannel('A'), np.float32); yy = np.arange(hgt)[:, None]; a *= np.clip((hgt * 0.98 - yy) / (hgt * 0.22), 0, 1); M.putalpha(Image.fromarray(np.uint8(a)))
    paste(can, M, int(540 - wd / 2), int(1500 - hgt + 30 * (1 - ease(s / 4))))
    def txt(s_, fnt, size, y, col, a_, sp=0):
        if a_ <= 0: return
        f = font(fnt, size); L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
        if sp:
            tw = sum(f.getlength(c) + sp for c in s_) - sp; x = 540 - tw / 2
            for c in s_: dl.text((x, y), c, font=f, fill=col + (255,), anchor='lm'); x += f.getlength(c) + sp
        else: dl.text((540, y), s_, font=f, fill=col + (255,), anchor='mm')
        L.putalpha(L.getchannel('A').point(lambda v: int(v * a_)))
        S = Image.new('RGBA', (W, H), (0, 0, 0, 0)); S.putalpha(L.getchannel('A').point(lambda v: int(v * 0.85))); can.alpha_composite(S.filter(ImageFilter.GaussianBlur(12)), (0, 6)); can.alpha_composite(L)
    txt('FINNLANDS ERFOLGREICHSTER JAGDFLIEGER', 'Marcellus-Regular.ttf', 36, 1330, (226, 196, 140), ease((s - 0.2) / 0.5), sp=3)
    k = ease((T_NAME - 0.05 - T_FINN + (t - T_FINN) - (T_NAME - T_FINN)) / 0.35) if t >= T_NAME - 0.05 else 0
    if k > 0:
        f = font('Anton.ttf', 132); s_ = 'ILMARI JUUTILAINEN'
        while f.getlength(s_) > 700: f = font('Anton.ttf', f.size - 2)
        L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(L).text((540, 1420), s_, font=f, fill=(246, 242, 232, 255), anchor='mm')
        m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rectangle((0, 0, int(W * eout(k)), H), fill=255); L.putalpha(Image.fromarray(np.minimum(np.asarray(L.getchannel('A')), np.asarray(m))))
        S = Image.new('RGBA', (W, H), (0, 0, 0, 0)); S.putalpha(L.getchannel('A').point(lambda v: int(v * 0.85))); can.alpha_composite(S.filter(ImageFilter.GaussianBlur(12)), (0, 6)); can.alpha_composite(L)
    txt('1914 - 1999', 'Marcellus-Regular.ttf', 40, 1505, (226, 196, 140), ease((t - T_NAME - 0.5) / 0.5), sp=5)
    return can
YY, XX = np.mgrid[0:H, 0:W]
VIG = np.clip(1 - 0.7 * np.clip((np.sqrt(((XX - 540) / 760.) ** 2 + ((YY - 880) / 1100.) ** 2) - 0.45) / 0.7, 0, 1) ** 1.5, 0, 1)[..., None]
def grade(im, seed):
    a = np.asarray(im.convert('RGB'), np.float32) / 255
    a = a - 0.11 * np.sin(2 * np.pi * a) / (2 * np.pi) * 2
    lum = a.mean(2, keepdims=True); a = a + (1 - lum) * np.array([-0.01, 0.005, 0.016]) + lum * np.array([0.02, 0.006, -0.012])
    hl = np.clip((lum - 0.7) / 0.3, 0, 1); g = np.asarray(Image.fromarray(np.uint8(np.clip(a * hl, 0, 1) * 255)).filter(ImageFilter.GaussianBlur(22)), np.float32) / 255
    a = (a + g * np.array([0.32, 0.2, 0.12])) * VIG + np.random.default_rng(seed).normal(0, 0.028, (H, W, 1))
    return Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255))
def hblur(a, n):
    if n < 2: return a
    c = np.cumsum(np.pad(a.astype(np.float32), ((0, 0), (n, n), (0, 0)), mode='edge'), axis=1); return ((c[:, 2 * n:] - c[:, :-2 * n]) / (2 * n))[:, :a.shape[1]].astype(np.uint8)
def title(can, s_, a, y=1450):
    if a <= 0: return
    f = font('Anton.ttf', 110); L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(L).text((540, y), s_, font=f, fill=(248, 246, 240, 255), anchor='mm')
    L.putalpha(L.getchannel('A').point(lambda v: int(v * a))); S = Image.new('RGBA', (W, H), (0, 0, 0, 0)); S.putalpha(L.getchannel('A').point(lambda v: int(v * 0.8)))
    can.alpha_composite(S.filter(ImageFilter.GaussianBlur(10)), (0, 5)); can.alpha_composite(L)
def frame(i):
    t = i / FPS
    can, plane = set_frame(min(t, T_FINN + 0.6))
    # red ring around the plane on the print, then the name scene opens inside it
    ring_t = T_UND + 0.9
    if t >= ring_t:
        k = eout((t - ring_t) / 0.6); R = 205; d = ImageDraw.Draw(can)
        L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
        dl.arc((plane[0] - R, plane[1] - R * 0.62, plane[0] + R, plane[1] + R * 0.62), -100, -100 + 360 * k, fill=(214, 34, 30, 255), width=11)
        can.alpha_composite(L)
    out = can
    if t >= T_FINN - 0.35:
        k = ease((t - (T_FINN - 0.35)) / 0.75); R = 210 + 2300 * k ** 1.6; plane = (plane[0] + (540 - plane[0]) * k, plane[1] + (760 - plane[1]) * k)
        nm = name_frame(t); m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse((plane[0] - R, plane[1] - R * 0.62 * (1 - k) - R * k, plane[0] + R, plane[1] + R * 0.62 * (1 - k) + R * k), fill=255)
        rim = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(rim).ellipse((plane[0] - R, plane[1] - R * 0.62 * (1 - k) - R * k, plane[0] + R, plane[1] + R * 0.62 * (1 - k) + R * k), outline=(214, 34, 30, int(255 * (1 - k))), width=12)
        out = Image.composite(nm, can, m.filter(ImageFilter.GaussianBlur(3))); out.alpha_composite(rim)
    # titles (bottom centre, inside the Shorts safe area)
    if t < T_FINN - 0.35:
        title(out, 'KEIN EINZIGER TREFFER', ease((t - wt('kein') - 0.05) / 0.25) * (1 - ease((t - (T_FINN - 0.5)) / 0.15)))
    g = np.asarray(grade(out, i))
    sp = 0                                                 # lateral motion blur during the fast moves
    if t < T_FINN:
        c0, c1 = cam_at(max(0, t - 1 / FPS)), cam_at(t); sp = abs(c1[0] - c0[0]) * 1350 / 5.0
    return hblur(g, int(min(70, sp * 0.8))).tobytes()
if __name__ == '__main__':
    from multiprocessing import Pool
    N = int(TOTAL * FPS); print('frames', N, 'T', TOTAL, T_FLUG, T_94, T_UND, T_FINN, T_NAME, flush=True)
    if 'test' in sys.argv:
        S = Image.new('RGB', (6 * 270, 2 * 480))
        for k, tt in enumerate([0.2, 1.0, 1.8, T_94 - 0.1, T_94 + 0.6, T_UND + 0.3, T_UND + 1.3, T_FINN - 0.6, T_FINN - 0.1, T_FINN + 0.3, T_NAME + 0.4, TOTAL - 0.1]):
            S.paste(Image.frombytes('RGB', (W, H), frame(int(tt * FPS))).resize((270, 480)), ((k % 6) * 270, (k // 6) * 480))
        S.save(OD + 'test.jpg', quality=88); sys.exit()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', J + 'voice/vcut.wav',
                          '-i', '/home/user/Brnkry/chronik/musik/documentary_show.mp3', '-filter_complex',
                          f'[1]aformat=sample_rates=48000:channel_layouts=stereo[v];[2]atrim=0:{TOTAL},aformat=sample_rates=48000:channel_layouts=stereo,volume=0.12[m];[v][m]amix=inputs=2:normalize=0:duration=first,atrim=0:{TOTAL}[a]',
                          '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-t', f'{TOTAL:.3f}', OD + 'hook.mp4'], stdin=subprocess.PIPE)
    with Pool(os.cpu_count()) as pool:
        for b in pool.imap(frame, range(N), chunksize=4): p.stdin.write(b)
    p.stdin.close(); p.wait(); print('HOOK_DONE')
