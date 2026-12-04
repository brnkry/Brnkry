# Ilmari Juutilainen, CDM Short in style A exactly like Heinz-Wolfgang Schnaufer (sc.py + ss.py, Egon Mayer v6 engine):
# hook = full-bleed film of fighters taking off with the words appearing with the voice, at his name his portrait drops in, then it pulls back
# onto ONE table of prints; the camera travels from group to group and every group scatters in with the move; subtitles word by word,
# style-A titles (big number + yellow words) and torn paper strips. Only the grade differs: a cold Finnish-winter look (icy steel-blue table,
# cold film tone, light falling snow); the moving pile around the prints is sharp (not blurred).
import sys, os, json, math, subprocess, functools, glob, re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageFont, ImageChops, ImageEnhance
J = '/tmp/claude-0/-home-user-Brnkry/20fcd4ae-a45e-586b-9e5a-d5e860e017bc/scratchpad/juu/'
FD = '/home/user/Brnkry/chronik/fonts/'
W, H, FPS = 1080, 1920, 30
CREAM = (236, 238, 236); YEL = (236, 182, 40); INK = (30, 36, 44)
CX = 540; MAXW = 700
WORDS = json.load(open(J + 'v3/words.json'))
def clamp(x): return max(0.0, min(1.0, x))
def eout(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def lerp(a, b, u): return a + (b - a) * u
def wt(s, after=0.0):
    for w, a, b in WORDS:
        if a >= after - 0.01 and w.lower().startswith(s.lower()): return a
    raise KeyError(s)
def ws(s, after=0.0): return wt(s, after) - 0.04
@functools.lru_cache(None)
def mont(s, wg=800):
    f = ImageFont.truetype(FD + 'Montserrat.ttf', s); f.set_variation_by_axes([wg]); return f
@functools.lru_cache(None)
def script(s): return ImageFont.truetype(FD + 'Caveat.ttf', s)
@functools.lru_cache(None)
def grunge(seed=1):
    rng = np.random.default_rng(seed); n = rng.random((H // 8, W // 8)); n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(6)), np.float32) / 255
    sp = rng.random((H, W)); m = np.clip(1.0 - np.clip((0.42 - n) * 4, 0, 1) * 0.55 - (sp > 0.985) * 0.6, 0, 1)
    return Image.fromarray((m * 255).astype(np.uint8))
def put(can, L, cx, cy, anchor='m', alpha=1.0):
    if alpha < 1: L = L.copy(); L.putalpha(L.getchannel('A').point(lambda v: int(v * alpha)))
    x = cx - L.width / 2 if anchor == 'm' else (cx if anchor == 'l' else cx - L.width)
    sh = Image.new('RGBA', L.size, (0, 0, 0, 0)); sh.putalpha(L.getchannel('A').point(lambda v: int(v * 0.45)))
    can.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)), (int(x + 4), int(cy - L.height / 2 + 8))); can.alpha_composite(L, (int(x), int(cy - L.height / 2)))

# ---------- the Finnish-winter grade ----------
DARK = np.array((10, 17, 23), np.float32); LIGHT = np.array((150, 178, 192), np.float32)      # icy steel blue (Schnaufer: navy blue)
FILM_LO, FILM_HI = np.array((16, 22, 28), np.float32), np.array((226, 236, 242), np.float32)  # cold silver film tone (Schnaufer: warm)
def tone(im, lo=DARK, hi=LIGHT, gamma=1.0):
    g = np.asarray(ImageOps.grayscale(im), np.float32) / 255
    if gamma != 1: g = g ** gamma
    return Image.fromarray(np.clip(lo + g[..., None] * (hi - lo), 0, 255).astype(np.uint8))
def cold(im):
    g = np.asarray(ImageOps.autocontrast(ImageOps.grayscale(im), cutoff=0.5), np.float32)[..., None] / 255
    return Image.fromarray(np.clip(g * FILM_HI + (1 - g) * FILM_LO, 0, 255).astype(np.uint8))
YY, XX = np.mgrid[0:H, 0:W]
VIG = (1 - 0.42 * np.clip((np.sqrt(((XX - 540) / 760.) ** 2 + ((YY - 900) / 1150.) ** 2) - 0.5) / 0.75, 0, 1) ** 1.6)[..., None].astype(np.float32)
SNOW = [(r.random(), r.random(), 0.03 + 0.05 * r.random(), 1.2 + 2.6 * r.random(), r.random() * 6.28) for r in [np.random.default_rng(77)] for _ in range(70)]
def finish(img, t):
    """grain, dust, a cold winter grade (cool shadows, silver highlights, slightly muted), vignette and a few slow snowflakes"""
    a = np.asarray(img.convert('RGB'), np.float32) / 255
    lum = a.mean(2, keepdims=True)
    a = a + (1 - lum) * np.array([-0.018, 0.0, 0.022], np.float32) + lum * np.array([-0.006, 0.004, 0.014], np.float32)
    a = lum + (a - lum) * 0.86
    a = np.clip((a - 0.5) * 1.05 + 0.5, 0, 1) * VIG
    rng = np.random.default_rng(int(t * 30)); a = a + rng.normal(0, 0.024, (H, W, 1)).astype(np.float32)
    out = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for px, py, sp, sz, ph in SNOW:
        x = (px * W + 30 * math.sin(t * 0.7 + ph)) % W; y = ((py + t * sp) % 1) * H
        d.ellipse((x - sz, y - sz, x + sz, y + sz), fill=(240, 246, 250, int(70 + 50 * (sz / 3.8))))
    out = out.convert('RGBA'); out.alpha_composite(L.filter(ImageFilter.GaussianBlur(0.8)))
    o = np.asarray(out.convert('RGB')).astype(np.int16)
    for _ in range(14):
        x, y = int(rng.uniform(0, W)), int(rng.uniform(0, H)); o[max(0, y - 1):y + 2, max(0, x - 1):x + 2] += int(rng.choice([-45, 55]))
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))

# ---------- sources (photos from Boran, symbols blurred small where clearly visible) ----------
IL = J + 'ill/'
BLUR = {}   # Finnish markings are not Nazi symbols: nothing is blurred
@functools.lru_cache(None)
def src(n):
    p = IL + n + ('.png' if os.path.exists(IL + n + '.png') else '.jpg'); im = Image.open(p)
    if im.mode == 'RGBA':
        bg = Image.new('RGBA', im.size, (40, 46, 52, 255)); bg.alpha_composite(im); im = bg
    im = im.convert('RGB')
    for x, y, d in BLUR.get(n, []):
        r = d / 2; pad = int(d); box = (int(x - pad), int(y - pad), int(x + pad), int(y + pad)); reg = im.crop(box)
        bl = reg.resize((max(1, reg.width // 10), max(1, reg.height // 10)), Image.BILINEAR).resize(reg.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(d * 0.15))
        m = Image.new('L', reg.size, 0); c = reg.width / 2; ImageDraw.Draw(m).ellipse((c - r, c - r, c + r, c + r), fill=255)
        im.paste(Image.composite(bl, reg, m.filter(ImageFilter.GaussianBlur(r * 0.15))), box[:2])
    return im
CL = J + 'clip/'
@functools.lru_cache(maxsize=64)
def _fr(k, i): return Image.open(CL + '%s/%05d.jpg' % (k, i)).convert('RGB')
@functools.lru_cache(None)
def nfr(k): return len(os.listdir(CL + k))
def film(k, tt): return _fr(k, min(nfr(k), max(1, int(max(0.0, tt) * 25) + 1)))   # forward only
def print_im(src_, wd, cap=None, seed=1, mono=False):
    """old print with a thin white deckled border"""
    im = src_.convert('RGB'); ph = int(wd * im.height / im.width); im = im.resize((wd, ph), Image.LANCZOS)
    if mono: im = cold(im)
    bw = max(7, wd // 75); bb = bw * 5 if cap else bw; P_ = Image.new('RGBA', (wd + 2 * bw, ph + bw + bb), (236, 238, 236, 255)); P_.paste(im, (bw, bw))
    rng = np.random.default_rng(seed); a = np.asarray(P_.getchannel('A')).copy()
    for x in range(0, P_.width, 5):
        a[:int(rng.uniform(0, 3)), x:x + 5] = 0; a[P_.height - int(rng.uniform(0, 3)):, x:x + 5] = 0
    for y in range(0, P_.height, 5):
        a[y:y + 5, :int(rng.uniform(0, 3))] = 0; a[y:y + 5, P_.width - int(rng.uniform(0, 3)):] = 0
    gm = grunge(seed).resize(P_.size); P_ = Image.composite(P_, Image.new('RGBA', P_.size, (206, 210, 210, 255)), gm.point(lambda v: 255 if v > 120 else 215))
    P_.putalpha(Image.fromarray(a))
    if cap: ImageDraw.Draw(P_).text((bw + 10, ph + bw + bb * 0.5), cap, font=script(int(bb * 0.8)), fill=(60, 66, 76, 235), anchor='lm')
    return P_
@functools.lru_cache(maxsize=48)
def SP(n, wd, seed, cap=None): return print_im(src(n), wd, cap, seed)                 # colourised photo print
def FP(k, tt, wd, seed, cap=None): return print_im(film(k, tt), wd, cap, seed, mono=True)   # film plays inside a print, cold tone

# ---------- smooth (sub-pixel) print placement ----------
def paste(can, L, x, y):
    cx0, cy0 = max(0, -x), max(0, -y)
    if cx0 >= L.width or cy0 >= L.height or x >= can.width or y >= can.height: return
    if cx0 or cy0: L = L.crop((cx0, cy0, L.width, L.height))
    can.alpha_composite(L, (x + cx0, y + cy0))
def card(can, P_, cx, cy, rot, mb=(0, 0), alpha=1.0, sc=1.0):
    w0, h0 = P_.size; a = math.radians(rot); ca, sa = math.cos(a) * sc, math.sin(a) * sc
    hw = (abs(ca) * w0 + abs(sa) * h0) / 2; hh = (abs(sa) * w0 + abs(ca) * h0) / 2
    ix, iy = math.floor(cx - hw) - 1, math.floor(cy - hh) - 1; ow, oh = int(2 * hw) + 4, int(2 * hh) + 4
    if ix > W + 40 or iy > H + 40 or ix + ow < -40 or iy + oh < -40: return
    if ow * oh > 9e6: return
    ux, uy = cx - ix, cy - iy; k = 1.0 / (sc * sc)
    m = (ca * k, -sa * k, w0 / 2 - (ca * ux - sa * uy) * k, sa * k, ca * k, h0 / 2 - (sa * ux + ca * uy) * k)
    P_ = P_.transform((ow, oh), Image.AFFINE, m, resample=Image.BICUBIC)
    if alpha < 1: P_.putalpha(P_.getchannel('A').point(lambda v: int(v * alpha)))
    sh = Image.new('RGBA', P_.size, (0, 0, 0, 0)); sh.putalpha(P_.getchannel('A').point(lambda v: int(v * 0.6 * alpha)))
    paste(can, sh.filter(ImageFilter.GaussianBlur(18)), ix + 12, iy + 26)
    L = abs(mb[0]) + abs(mb[1])
    if L > 3:
        mx, my = int(abs(mb[0])) + 2, int(abs(mb[1])) + 2; loc = np.zeros((P_.height + 2 * my, P_.width + 2 * mx, 4), np.float32); a = np.asarray(P_, np.float32); n = 9
        a[..., :3] *= a[..., 3:4] / 255
        for k in range(n):
            f = (k - (n - 1) / 2) / (n - 1); dx, dy = int(round(mb[0] * f)), int(round(mb[1] * f)); loc[my + dy:my + dy + P_.height, mx + dx:mx + dx + P_.width] += a
        loc /= n; rgb = loc[..., :3] / np.maximum(loc[..., 3:4], 1e-3) * 255
        paste(can, Image.fromarray(np.dstack([np.clip(rgb, 0, 255), loc[..., 3:4]]).astype(np.uint8), 'RGBA'), ix - mx, iy - my); return
    paste(can, P_, ix, iy)
def dblur(img, vx, vy):
    L = math.hypot(vx, vy) * 0.9
    if L < 2: return img
    a = np.asarray(img.convert('RGB'), np.float32); n = 9; pd = int(L / 2) + 2; ap = np.pad(a, ((pd, pd), (pd, pd), (0, 0)), mode='edge'); acc = np.zeros_like(a)
    for k in range(n):
        f = (k - (n - 1) / 2) / (n - 1); dx, dy = int(round(vx / max(1e-6, math.hypot(vx, vy)) * L * f)), int(round(vy / max(1e-6, math.hypot(vx, vy)) * L * f))
        acc += ap[pd + dy:pd + dy + H, pd + dx:pd + dx + W]
    return Image.fromarray((acc / n).astype(np.uint8)).convert('RGBA')

# ---------- type ----------
def gtext_a(s, font, col, alphas, track=-2):
    xs = []; x = 0
    for ch in s: xs.append(x); x += font.getlength(ch) + track
    asc, desc = font.getmetrics(); L = Image.new('RGBA', (int(x) + 20, asc + desc + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for ch, xx, a in zip(s, xs, alphas):
        if a > 0: d.text((10 + xx, 10), ch, font=font, fill=col + (int(255 * a),))
    gm = grunge(len(s)).crop((0, 0, L.width, L.height)); L.putalpha(ImageChops.multiply(L.getchannel('A'), gm.point(lambda v: min(255, int(v * 1.08)))))
    return L
def typed(s, t, t0, cps=11, fade=0.22): return [clamp((t - t0 - i / cps) / fade) for i in range(len(s))]
def fit(lines, size, wg=900, track=-3, maxw=MAXW):
    while size > 24:
        f = mont(size, wg)
        if max(sum(f.getlength(c) + track for c in s) + 20 for s in lines) <= maxw: return size
        size -= 2
    return size
def quote(can, t, lines, cy, ox=0, oy=0, size=72, tout=None, lh=1.06, col=None):
    """white caps, words fading in with the voice; out: words vanish from the last one"""
    size = fit([' '.join(w_ for w_, _ in l) for l in lines], size, 900, -2); f = mont(size, 900)
    N = sum(len(l) for l in lines); idx = 0
    for li, l in enumerate(lines):
        Ls = []
        for w_, t0 in l:
            a = clamp((t - t0) / 0.45)
            if tout is not None: a *= clamp(1 - (t - tout - (N - 1 - idx) * 0.03) / 0.2)
            Ls.append((gtext_a(w_, f, (col or {}).get(li, CREAM), [a] * len(w_), -2), a)); idx += 1
        sp = f.getlength(' ') * 0.8; tot = sum(L.width for L, _ in Ls) + sp * (len(Ls) - 1); x = CX - tot / 2 + ox; y = cy + oy + li * size * lh
        for L, a in Ls:
            if a > 0: put(can, L, x, y, 'l')
            x += L.width + sp

# ---------- the table (sharp pile, icy tone) ----------
TW, TH = 2700, 3300
PILE_I = ['00', '01', '04', '05', '07', '08', '09', '10', '11', '12', '14', '16', '19', '21', '13', '18', '17']
PILE_C = ['hook', 'fly', 'bank', 'pilot', 'bomb', 'cockpit', 'low', 'crew']
def pile_im(i):
    k = i % (len(PILE_I) + len(PILE_C))
    if k < len(PILE_I): return src(PILE_I[k])
    c = PILE_C[k - len(PILE_I)]; return _fr(c, max(1, int(nfr(c) * ((i * 0.37) % 0.8 + 0.1))))
@functools.lru_cache(None)
def table():
    cache = J + 'table.png'
    if os.path.exists(cache): return Image.open(cache).convert('RGB')
    rng = np.random.default_rng(5); can = Image.new('RGBA', (TW, TH), (16, 24, 30, 255))
    for k in range(90):
        P_ = print_im(pile_im(int(rng.integers(1000))), int(rng.uniform(560, 820)), None, seed=int(rng.integers(50))).rotate(rng.uniform(-30, 30), expand=True, resample=Image.BICUBIC)
        x, y = int(rng.uniform(0, TW)), int(rng.uniform(0, TH))
        sh = Image.new('RGBA', P_.size, (0, 0, 0, 0)); sh.putalpha(P_.getchannel('A').point(lambda v: int(v * 0.6))); sh = sh.filter(ImageFilter.GaussianBlur(10))
        for dx in (-TW, 0, TW):
            for dy in (-TH, 0, TH): paste(can, sh, x + dx + 8, y + dy + 16); paste(can, P_, x + dx, y + dy)
    T_ = tone(can, DARK, LIGHT * 0.5, 1.2)                 # no blur (Boran: the pile must be sharp)
    big = Image.new('RGB', (TW + 1400, TH + 2300))
    for dx in (0, TW):
        for dy in (0, TH): big.paste(T_, (dx, dy))
    big.save(cache); return big
BGN = 560
@functools.lru_cache(None)
def bg_list():
    rng = np.random.default_rng(11); xs = [a[0] for a in ANC]; ys = [a[1] for a in ANC]
    x0, x1, y0, y1 = min(xs) - 900, max(xs) + W + 900, min(ys) - 900, max(ys) + H + 900
    return [(int(rng.integers(48)), rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(-30, 30), rng.uniform(-7, 7), rng.uniform(-7, 7), rng.uniform(-0.3, 0.3)) for _ in range(BGN)]
@functools.lru_cache(maxsize=64)
def bg_img(i):
    P_ = print_im(pile_im(i * 7 + 3), 520 + (i * 37) % 260, None, i)
    T_ = tone(P_.convert('RGB'), DARK, LIGHT * 0.92, 1.1).convert('RGBA'); T_.putalpha(P_.getchannel('A'))   # sharp, toned
    return T_
def bg_layer(can, t, cx, cy):
    for i, x, y, r, vx, vy, vr in bg_list():
        X, Y = x + vx * t - cx, y + vy * t - cy
        if X < -650 or X > W + 650 or Y < -650 or Y > H + 650: continue
        card(can, bg_img(i), X, Y, r + vr * t)
def table_view(cx, cy):
    T_ = table(); x0, y0 = cx % TW, cy % TH
    return T_.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + W, y0 + H))

# ---------- prints scattering in with the camera ----------
CUR = [0.0]; CNT = [0]; CURJ = [0]
SLOW = 1.15
def enter(c, P_, t, to, r1, ox, oy, drift=(0, 0, 0), main=False):
    a = CUR[0]; i = CNT[0]; CNT[0] += 1; j = CURJ[0]
    if j > 0: dx, dy = ANC[j][0] - ANC[j - 1][0], ANC[j][1] - ANC[j - 1][1]
    else: dx, dy = 1.0, 0.0
    n = math.hypot(dx, dy) or 1.0; dx, dy = dx / n, dy / n
    t0 = a - PRE + 0.12 * i
    if t < t0: return
    jit = ((i * 97 + j * 31) % 7 - 3) * 70.0
    def pos(tt):
        u = eout(clamp((tt - t0) / 1.35)); d = tt - a
        fx, fy = to[0] + dx * 680 - dy * jit, to[1] + dy * 680 + dx * jit
        sc = 1.0 + 0.32 * (1 - u) + (0.10 if main else 0.07) * (1 - eout(clamp((tt - t0) / 3.4))) - 0.008 * max(0.0, d)
        return lerp(fx, to[0], u) + drift[0] * d + ox, lerp(fy, to[1], u) + drift[1] * d + oy, lerp(r1 + (16 if i % 2 else -16), r1, u) + drift[2] * d, sc
    x, y, r, sc = pos(t); x2, y2, _, _ = pos(t + 1 / FPS)
    card(c, P_, x, y, r, ((x2 - x) * 1.4, (y2 - y) * 1.4), sc=sc)
def later(c, P_, t, t0, to, r1, ox, oy, frm=(1, 0), drift=(2, 3, 0.06)):
    if t < t0: return
    def pos(tt):
        u = eout(clamp((tt - t0) / 1.2)); d = tt - t0
        sc = 1.0 + 0.30 * (1 - u) + 0.08 * (1 - eout(clamp(d / 3.4))) - 0.008 * d
        return lerp(to[0] + frm[0] * 760, to[0], u) + drift[0] * d + ox, lerp(to[1] + frm[1] * 760, to[1], u) + drift[1] * d + oy, lerp(r1 + (16 if frm[0] + frm[1] > 0 else -16), r1, u) + drift[2] * d, sc
    x, y, r, sc = pos(t); x2, y2, _, _ = pos(t + 1 / FPS)
    card(c, P_, x, y, r, ((x2 - x) * 1.4, (y2 - y) * 1.4), sc=sc)
def lt(t, j): return t - (SCN[j][0] - PRE)

# ---------- scenes on the table ----------
def s_lieksa(c, t, ox, oy):
    enter(c, SP('07', 640, 11), t, (430, 600), -3, ox, oy, (2, 3, 0.08), main=True)
    later(c, FP('crew', max(0, t - ws('Pilot')), 500, 12), t, ws('Pilot') - 0.1, (770, 880), 5, ox, oy, (1, 0.2))
def s_offizier(c, t, ox, oy):
    enter(c, SP('21', 760, 21), t, (540, 560), 2, ox, oy, (-2, 3, -0.08), main=True)
def s_winter(c, t, ox, oy):
    j = 3; enter(c, FP('bank', lt(t, j), 1000, 31), t, (540, 560), -2, ox, oy, (3, 2, 0.08), main=True)
    later(c, FP('low', max(0, t - ws('Bomber')), 500, 32), t, ws('Bomber') - 0.1, (770, 880), 5, ox, oy, (1, 0.2))
def s_peace(c, t, ox, oy):
    enter(c, SP('19', 800, 41, cap='Winterkrieg'), t, (540, 560), 2, ox, oy, (-3, 2, -0.08), main=True)
def s_brewster(c, t, ox, oy):
    enter(c, SP('04', 1000, 51), t, (540, 540), -2, ox, oy, (3, 2, 0.08), main=True)
    later(c, SP('05', 500, 52), t, ws('Fehlschlag') - 0.1, (770, 880), 5, ox, oy, (1, 0.2))
def s_bw364(c, t, ox, oy):
    enter(c, SP('12', 980, 61, cap='Juni 1942'), t, (540, 540), 2, ox, oy, (-3, 2, -0.08), main=True)
    later(c, SP('14', 480, 62), t, ws('Mannerheim', 63) - 0.1, (770, 900), -5, ox, oy, (1, 0.2))
def s_1944(c, t, ox, oy):
    j = 7; enter(c, FP('fly', lt(t, j), 1000, 71), t, (540, 540), -2, ox, oy, (3, 2, 0.08), main=True)
    later(c, FP('bomb', max(0, t - ws('tausend')), 480, 72), t, ws('tausend') - 0.1, (770, 900), 5, ox, oy, (1, 0.2))
def s_bf109(c, t, ox, oy):
    enter(c, SP('10', 1000, 81), t, (540, 540), 2, ox, oy, (-3, 2, -0.08), main=True)
    later(c, SP('08', 500, 82), t, ws('sechs') - 0.1, (770, 900), -5, ox, oy, (1, 0.2))
def s_kreuz(c, t, ox, oy):
    enter(c, SP('16', 640, 91, cap='30.6.1944'), t, (420, 600), -3, ox, oy, (2, 3, 0.08), main=True)
    later(c, SP('09', 440, 92), t, ws('Mannerheim', 85) - 0.1, (780, 880), 5, ox, oy, (1, 0.2))
def s_flak(c, t, ox, oy):
    j = 10; enter(c, FP('cockpit', lt(t, j), 1000, 101), t, (540, 540), -2, ox, oy, (3, 2, 0.08), main=True)
    later(c, SP('11', 520, 102), t, ws('notlanden') - 0.1, (770, 900), 5, ox, oy, (1, 0.2))
def s_sept(c, t, ox, oy):
    enter(c, SP('01', 980, 111), t, (540, 540), 2, ox, oy, (-3, 2, -0.08), main=True)
    later(c, FP('pilot', max(0, t - ws('Waffenstillstand')), 480, 112), t, ws('Waffenstillstand') - 0.1, (770, 900), -5, ox, oy, (1, 0.2))
def s_tour(c, t, ox, oy):
    enter(c, SP('00', 980, 121), t, (540, 560), -2, ox, oy, (3, 2, 0.08), main=True)
def s_end(c, t, ox, oy):
    enter(c, SP('20', 660, 131, cap='1914 - 1999'), t, (540, 580), 2, ox, oy, (-2, 3, -0.08), main=True)

# ---------- hook ----------
HC = 'hook'
def hookbg(tt, dark=0.62):
    im = film(HC, tt); g = np.asarray(ImageOps.grayscale(im).resize((W, int(W * im.height / im.width)), Image.BICUBIC), np.float32) / 255
    hh = g.shape[0]
    if hh < H:   # 4:3 film: fill 9:16 by scaling by height, centre crop
        im2 = ImageOps.grayscale(im); sc = H / im2.height; im2 = im2.resize((int(im2.width * sc), H), Image.BICUBIC); x0 = (im2.width - W) // 2
        g = np.asarray(im2.crop((x0, 0, x0 + W, H)), np.float32) / 255
    g = np.clip((g - 0.5) * 1.15 + 0.5, 0, 1); a = DARK + g[..., None] * (LIGHT * 1.35 - DARK)
    yy = np.linspace(0, 1, H)[:, None, None]; a *= (1.0 - (1 - dark) * np.clip((yy - 0.35) / 0.35, 0, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
H1 = ws('Ilmari')
ZS = ws('Der', 12) - 0.25; ZE = ZS + 0.55
T2b = ZE + 0.15
ZH = 1.8
HOOKP = [('22', 640, 540, 560, -3, 0.0)]
def hookcard_print(tt): return print_im(hookbg(tt).convert('RGB').resize((600, 1067), Image.LANCZOS), 600, None, 7)
def hook_prints(c, t, f=1.0, ox=0.0, oy=0.0, blur=True):
    for i, (k, wd, x1, y1, r1, dl) in enumerate(HOOKP):
        t0 = H1 + dl
        if t < t0: continue
        def pos(tt):
            u = eout((tt - t0) / (1.0 * SLOW)); return x1 + 2 * (tt - t0), lerp(-800, y1, u) + 3 * (tt - t0), lerp(r1 + 9, r1, u)
        x, y, r = pos(t); x2, y2, _ = pos(t + 1 / FPS); d = t - t0; sc = 1.0 + 0.25 * (1 - eout(d / 2.8)) - 0.01 * d
        card(c, SP(k, wd, 30 + i), 540 + (x - 540) * f + ox, 960 + (y - 960) * f + oy, r, ((x2 - x) * 1.6 * f, (y2 - y) * 1.6 * f) if blur else (0, 0), sc=sc * f)
def s_hookcard(c, t, ox, oy):
    card(c, hookcard_print(t), 540 + ox, 960 + oy, 0)
    hook_prints(c, t, 1 / ZH, ox, oy, False)
def hook_frame(t):
    can = hookbg(t)
    quote(can, t, [[('437', ws('437'))], [('FEINDFLÜGE.', ws('Feindflüge'))], [('94', ws('94'))], [('ABSCHÜSSE.', ws('Abschüsse'))]], 760, size=110,
          tout=ws('Und') - 0.08, lh=1.0, col={0: YEL, 2: YEL})
    quote(can, t, [[('UND', ws('Und')), ('IN', ws('in', 4.4)), ('ALL', ws('all'))], [('DIESEN', ws('diesen')), ('JAHREN', ws('Jahren'))], [('TRAF', ws('traf')), ('IHN', ws('ihn'))],
                   [('KEIN', ws('kein')), ('EINZIGER', ws('einziger'))], [('FEINDLICHER', ws('feindlicher'))], [('JÄGER.', ws('Jäger'))]], 760, size=90, tout=ws('Finnlands') - 0.12, lh=1.02, col={3: YEL})
    hook_prints(can, t)
    quote(can, t, [[('FINNLANDS', ws('Finnlands'))], [('ERFOLGREICHSTER', ws('erfolgreichster'))], [('JAGDFLIEGER:', ws('Jagdflieger'))], [('ILMARI', ws('Ilmari'))], [('JUUTILAINEN.', ws('Juutilainen', 11))]],
          1000, size=92, tout=ZS - 0.12, lh=1.02, col={3: YEL, 4: YEL})
    return can

# ---------- camera ----------
GX, GY = 1380, 2160
PATH = [(-1, 0), (0, 0), (1, 0), (1, 1), (0, 1), (0, 2), (1, 2), (2, 2), (2, 1), (2, 0), (3, 0), (3, 1), (3, 2), (3, 3), (2, 3)]
SCN = [(ZS, s_hookcard), (T2b, s_lieksa), (ws('Eine', 22), s_offizier), (ws('Im', 27), s_winter), (ws('Nach', 37), s_peace), (ws('1941'), s_brewster),
       (ws('Mit', 57.9), s_bw364), (ws('Im', 65), s_1944), (ws('Juutilainen', 73), s_bf109), (ws('Zwei', 82), s_kreuz), (ws('Unverwundbar'), s_flak),
       (ws('Am', 94.5), s_sept), (ws('Nach', 104.7), s_tour), (ws('Der', 109.4), s_end)]
ANC = [(p[0] * GX, p[1] * GY) for p in PATH]
PRE, POST = 0.25, 1.25
TEND = WORDS[-1][2] + 1.0
def campos(t):
    k = max(i for i, (a, _) in enumerate(SCN) if a <= t) if t >= SCN[0][0] else 0
    nxt = k + 1 if k + 1 < len(SCN) and t >= SCN[k + 1][0] - PRE else None
    if nxt is not None: k, prev = nxt, k
    else: prev = k - 1 if k > 0 and t < SCN[k][0] + POST else None
    if prev is None: return ANC[k], (0.0, 0.0), k, None
    b = SCN[k][0]; f = lambda tt: eio(clamp((tt - (b - PRE)) / (PRE + POST)))
    u, u2 = f(t), f(t + 1 / FPS); (ax, ay), (bx, by) = ANC[prev], ANC[k]
    return (lerp(ax, bx, u), lerp(ay, by, u)), ((bx - ax) * (u2 - u), (by - ay) * (u2 - u)), k, (prev, u)
def zoom_at(t):
    k = max([i for i, (a, _) in enumerate(SCN) if a <= t] or [0]); a = SCN[k][0] + POST
    if k == 0: return lerp(ZH, 1.0, eio((t - ZS) / (ZE - ZS)))
    return 1.0 + 0.006 * max(0.0, t - a)
def table_frame_raw(t):
    (cx, cy), (vx, vy), k, tr = campos(t)
    can = table_view(cx, cy).convert('RGBA')
    bg_layer(can, t, cx, cy)
    for j in range(max(0, k - 1), min(len(SCN), k + 2)):
        CUR[0] = SCN[j][0]; CNT[0] = 0; CURJ[0] = j; SCN[j][1](can, t, ANC[j][0] - cx, ANC[j][1] - cy)
    if tr is not None:
        prev, u = tr; can = dblur(can, vx * 0.6, vy * 0.6)
        z = lerp(zoom_at(SCN[k][0] - PRE), 1.0, u)
    else: z = zoom_at(t)
    if z > 1.0005:
        bw, bh = W / z, H / z; can = can.resize((W, H), Image.BICUBIC, box=(540 - 540 / z, 960 - 960 / z, 540 - 540 / z + bw, 960 - 960 / z + bh))
    return can

# ---------- subtitles (ss.py mode) ----------
KEY = re.compile(r'^(\d[\d.]*|Juutilainen|Ilmari|Lieksa|Finnlands|Finnland|Sowjetunion|Fokker|Brewster|BW-364|Mannerheim-Kreuz|Messerschmitt|Bf|Karelischen|Landenge|Flak|Fluglehrer|Unteroffizier|Offizier|Deutschlands|Waffenstillstand)$')
def bare(w): return w.rstrip('.,:')
def wi(w, after=0.0): return next(i for i, (x, a, _) in enumerate(WORDS) if a >= after - 0.05 and bare(x) == w)
EM = [
    (wi('tritt'), wi('ein', 17.5), [wi('1932')], None, [[wi('Streitkräfte')]]),
    (wi('Im', 27), wi('an', 31), [wi('1939')], None, [[wi('Winter')]]),
    (wi('Am', 31.5), wi('Dezember'), [wi('19', 31.5)], None, [[wi('Dezember')]]),
    (wi('1941'), wi('erneut'), [wi('1941')], None, [[wi('kämpft')], [wi('Finnland', 44)]]),
    (wi('erzielt', 60), wi('Abschüsse', 62), [wi('28')], None, [[wi('Abschüsse', 62)]]),
    (wi('Im', 65), wi('1944', 65.5), [wi('1944', 65.5)], None, [[wi('Sommer')]]),
    (wi('mit', 71), wi('Flugzeugen', 72), [wi('tausend')], '1000', [[wi('Flugzeugen', 72)]]),
    (wi('Am', 77.5), wi('Juni'), [wi('30', 77.5)], None, [[wi('Juni')]]),
    (wi('sechs'), wi('ab', 82), [wi('sechs')], '6', [[wi('Flugzeuge', 81)]]),
    (wi('Am', 94.5), wi('1944', 95.3), [wi('1944', 95.3)], None, [[wi('3', 94.5)], [wi('September')]]),
    (wi('starb'), wi('Geburtstag'), [wi('1999')], None, [[wi('85')], [wi('Geburtstag')]]),
]
ST = [(wi('Eine', 22), wi('ab', 24.5)), (wi('Unverwundbar'), wi('nicht', 90.3)), (wi('Der', 109.4), wi('dürfen', 113.5))]
def tok(i): return (WORDS[i][0].upper(), WORDS[i][1], WORDS[i][0])
CY = 1335
PAIRS = {('Messerschmitt', 'Bf'), ('Bf', '109'), ('Karelischen', 'Landenge'), ('Ilmari', 'Juutilainen'), ('19', 'Dezember'), ('30', 'Juni'), ('3', 'September')}
def glued(a, b): return (bare(a), bare(b)) in PAIRS
def wrap(idx, maxc):
    out = []; line = []
    for i in idx:
        s = WORDS[i][0].upper()
        if line and len(' '.join(x for x, _, _ in line)) + 1 + len(s) > maxc:
            carry = [line.pop()] if len(line) > 1 and glued(line[-1][2], WORDS[i][0]) else []
            out.append(line); line = carry
        line.append(tok(i))
    if line: out.append(line)
    return out
def pages(maxc=19, nl=2):
    out = []; page = []; line = []; i = 0
    def flush():
        nonlocal page, line
        if line: page.append(line); line = []
        if page: out.append(('P', page, page[-1][-1][1])); page = []
    while i < len(WORDS):
        em = next((e for e in EM if e[0] == i), None); st = next((s for s in ST if s[0] == i), None)
        if em: flush(); out.append(('EM', em, WORDS[em[1]][1])); i = em[1] + 1; continue
        if st: flush(); out.append(('ST', st, WORDS[st[1]][1])); i = st[1] + 1; continue
        w, a, b = WORDS[i]; s = w.upper()
        if line and len(' '.join(x for x, _, _ in line)) + 1 + len(s) > maxc:
            carry = [line.pop()] if len(line) > 1 and glued(line[-1][2], w) else []
            page.append(line); line = carry
            if len(page) == nl: out.append(('P', page, page[-1][-1][1])); page = []
        line.append((s, a, w))
        if w[-1] == '.' and not re.fullmatch(r'\d+\.', w): flush()
        i += 1
    flush()
    return out
PG = pages()
def pfirst(pg): return pg[1][0][0][1] if pg[0] == 'P' else WORDS[pg[1][0]][1]
VS = []
for k, pg in enumerate(PG):
    a = pfirst(pg) - 0.05
    if k and pfirst(PG[k - 1]) >= ZS: a = max(a, PG[k - 1][2] + 0.45)
    VS.append(a if pfirst(pg) >= ZS else -1e9)
def sline(c, t, l, y, size0=58):
    size = fit([' '.join(s for s, _, _ in l)], size0, 900, -2); Ls = []
    for s_, wa, w in l:
        key = bool(KEY.match(bare(w))); f = mont(int(size * (1.12 if key else 1.0)), 900)
        al = clamp((t - wa + 0.04) / 0.2); Ls.append(gtext_a(s_, f, YEL if key else CREAM, [al] * len(s_), -2))
    sp = mont(size, 900).getlength(' ') * 0.55 - 13
    gaps = [sp + (4 if KEY.match(bare(l[k][2])) or KEY.match(bare(l[k + 1][2])) else 0) for k in range(len(l) - 1)]
    tot = sum(L.width for L in Ls) + sum(gaps); x = 540 - tot / 2
    for k, L in enumerate(Ls): put(c, L, x, y, 'l'); x += L.width + (gaps[k] if k < len(gaps) else 0)
def emph(c, t, em):
    i0, i1, ib, btxt, iys = em
    T = lambda i: WORDS[i][1] - 0.04
    smallk = [i for l in iys for i in l]; allk = ib + smallk
    pre = wrap(range(i0, min(allk)), 21); post = wrap(range(max(allk) + 1, i1 + 1), 21)
    big = btxt or ' '.join(bare(WORDS[i][0]).upper() for i in ib)
    small = [' '.join(bare(WORDS[i][0]).upper() for i in l) for l in iys]
    bigfirst = ib[0] < min(smallk)
    B, s_ = 150, 58
    while True:
        fb, fs = mont(B, 900), mont(s_, 900)
        wb = sum(fb.getlength(ch) - 6 for ch in big) + 20; wsm = max(sum(fs.getlength(ch) - 3 for ch in x) + 20 for x in small)
        if wb + 16 + wsm <= 700: break
        B = int(B * 0.96); s_ = int(s_ * 0.96)
    LH = 66; D = 0.36 * B + 0.36 * 58 + 16
    up = (len(pre) - 1) * LH + D if pre else 0.72 * B / 2; dn = (len(post) - 1) * LH + D if post else 0.72 * B / 2
    cy = CY + (up - dn) / 2; top = cy - up
    x0 = 540 - (wb + 16 + wsm) / 2
    xb, xs = (x0, x0 + wb + 16) if bigfirst else (x0 + wsm + 16, x0)
    if t >= T(ib[0]): put(c, gtext_a(big, fb, CREAM, typed(big, t, T(ib[0]), 8, 0.2), -6), xb, cy, 'l')
    lh = s_ * 0.95
    for k, (l, x) in enumerate(zip(iys, small)):
        if t >= T(l[0]):
            L = gtext_a(x, fs, YEL, typed(x, t, T(l[0]), 24, 0.15), -3)
            put(c, L, xs if bigfirst else xs + wsm - L.width, cy - (len(small) - 1) * lh / 2 + k * lh, 'l')
    for k, l in enumerate(pre): sline(c, t, l, top + k * LH)
    for k, l in enumerate(post): sline(c, t, l, cy + D + k * LH)
def paper(c, t, st, t0, cy=CY):
    lines = wrap(range(st[0], st[1] + 1), 19)
    fs = fit([' '.join(s for s, _, _ in l) for l in lines], 52, 800, 0, 660); f = mont(fs, 800); lh = int(fs * 1.3)
    w_ = int(max(f.getlength(' '.join(s for s, _, _ in l)) for l in lines) + 64); h_ = 28 + lh * len(lines)
    P_ = Image.new('RGBA', (w_, h_), (0, 0, 0, 0)); rng = np.random.default_rng(st[0])
    top = [(x, rng.uniform(0, 7)) for x in range(0, w_ + 1, 10)]; bot = [(x, h_ - rng.uniform(0, 7)) for x in range(w_, -1, -10)]
    d = ImageDraw.Draw(P_); d.polygon(top + bot, fill=(232, 234, 232, 255))
    for i, l in enumerate(lines):
        tot = f.getlength(' '.join(s for s, _, _ in l)); x = (w_ - tot) / 2
        for s_, wa, w in l:
            al = clamp((t - wa + 0.04) / 0.2)
            if al > 0: d.text((x, 14 + i * lh), s_, font=f, fill=((150, 40, 30) if KEY.match(bare(w)) else INK) + (int(255 * al),))
            x += f.getlength(s_ + ' ')
    gm = grunge(9).crop((0, 0, w_, h_)); P_.putalpha(ImageChops.multiply(P_.getchannel('A'), gm))
    k = eout((t - t0) / 0.45); m = np.clip((k * (w_ + 60) - np.arange(w_)) / 60, 0, 1)
    P_.putalpha(Image.fromarray((np.asarray(P_.getchannel('A'), np.float32) * m[None, :]).astype(np.uint8)))
    put(c, P_, 540, cy)
def subs(c, t):
    k = max([i for i, a in enumerate(VS) if a <= t] or [-1])
    if k < 0: return
    pg = PG[k]
    if pfirst(pg) < ZS: return
    if pg[0] == 'EM': emph(c, t, pg[1])
    elif pg[0] == 'ST': paper(c, t, pg[1], VS[k])
    else:
        n = len(pg[1])
        for i, l in enumerate(pg[1]): sline(c, t, l, CY - (n - 1) * 33 + i * 66)
def table_frame(t):
    can = table_frame_raw(t).convert('RGBA'); subs(can, t); return can
def frame(t):
    if t < ZS: img = hook_frame(t)
    elif t < ZS + 0.15: img = Image.blend(hook_frame(t), table_frame(t), (t - ZS) / 0.15)
    else: img = table_frame(t)
    return finish(img, t)

def _frame_bytes(n): return np.asarray(frame(n / FPS).convert('RGB')).tobytes()
if __name__ == '__main__':
    if sys.argv[1] == 'preview':
        ts = [float(x) for x in sys.argv[3:]]; n = len(ts); P_ = Image.new('RGB', (min(n, 6) * 270, ((n + 5) // 6) * 480))
        for i, t in enumerate(ts):
            f = frame(t).convert('RGBA'); d = ImageDraw.Draw(f)
            if os.environ.get('UI'): d.rectangle((930, 680, W, 1580), outline=(0, 255, 255, 255), width=4); d.line((0, 1580, W, 1580), fill=(0, 255, 255, 255), width=4)
            d.text((10, 300), '%.2f' % t, fill=(255, 0, 255, 255)); P_.paste(f.convert('RGB').resize((270, 480)), ((i % 6) * 270, (i // 6) * 480))
        P_.save(J + sys.argv[2], quality=85); sys.exit()
    from multiprocessing import Pool
    a, b = float(sys.argv[2]), float(sys.argv[3]); out = sys.argv[1]
    table()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-b:v', '10M', '-preset', 'medium', J + out], stdin=subprocess.PIPE)
    rng_ = range(int(round(a * FPS)), int(round(b * FPS)))
    with Pool(os.cpu_count()) as pool:
        for k, by in enumerate(pool.imap(_frame_bytes, rng_, chunksize=2)):
            p.stdin.write(by)
            if k % 150 == 0: print('t', (rng_[0] + k) / FPS, flush=True)
    p.stdin.close(); p.wait(); print('rc', p.returncode)
