# Panther 60 s Shorts in the poster-illustration style (English). Only still illustrations; every word and effect is printed INTO the picture:
# screen-print ink with grain and misregistration, some words sit behind the tank (the tank mask is laid over them), everything moves with the camera.
import os, sys, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
E = '/tmp/claude-0/-home-user-Brnkry/20fcd4ae-a45e-586b-9e5a-d5e860e017bc/scratchpad/panther/'
IL = E + 'illu/'; OD = E + 'build_il/'; os.makedirs(OD, exist_ok=True)
VW, VH, IW, IH, FPS, XF = 1080, 1920, 1080, 1935, 30, 0.45
CREAM, ORANGE, MUSTARD, TEAL, PETROL, RED = (240, 228, 200), (214, 96, 40), (226, 168, 52), (40, 110, 112), (24, 52, 54), (190, 50, 34)
FD = '/tmp/claude-0/fonts/'
def font(z): return ImageFont.truetype(FD + 'Anton.ttf', z)
def ease(u): u = min(max(u, 0), 1); return u * u * (3 - 2 * u)
def ramp(t, a, d=0.5): return ease((t - a) / d)
WD = [tuple(w) for w in json.load(open(E + 'il/words.json'))]
TOTAL = WD[-1][2] + 1.0
_C = {}
def load(n):
    if n not in _C:
        im = Image.open(IL + n + '.jpg').convert('RGB').resize((IW, IH), Image.LANCZOS)
        m = Image.open(IL + n + '_m.png').convert('L').resize((IW, IH), Image.LANCZOS).point(lambda v: 255 if v > 128 else 0).filter(ImageFilter.GaussianBlur(1.2))
        _C[n] = (im.convert('RGBA'), m)
    return _C[n]
RNG = np.random.default_rng(7)
GRAIN = Image.fromarray((RNG.random((IH, IW)) > 0.86).astype(np.uint8) * 255).filter(ImageFilter.GaussianBlur(0.6))
# ---------- printed ink text ----------
_T = {}
def ink_mask(text, size, angle=0):
    k = (text, size, angle)
    if k not in _T:
        f = font(size); b = f.getbbox(text); w, h = b[2] - b[0] + 40, b[3] - b[1] + 40
        m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).text((20 - b[0], 20 - b[1]), text, font=f, fill=255)
        n = Image.fromarray((np.random.default_rng(len(text) * 31 + size).random((h, w)) > 0.80).astype(np.uint8) * 255).filter(ImageFilter.GaussianBlur(0.7))
        m = Image.fromarray((np.asarray(m, np.float32) * (1 - np.asarray(n, np.float32) / 255 * 0.55)).astype(np.uint8))
        if angle: m = m.rotate(angle, resample=Image.BICUBIC, expand=True)
        _T[k] = m
    return _T[k]
def ink(layer, xy, text, size, col, a=1.0, reveal=1.0, angle=0, shadow=PETROL, stamp=False):
    """screen-print word: ink colour, a misregistered darker pass under it, wipe reveal (brush) or stamp (scale in)"""
    if a <= 0 or reveal <= 0: return
    m = ink_mask(text, size, angle)
    if stamp:
        s = 1 + 0.35 * (1 - ease(reveal)); m = m.resize((int(m.width * s), int(m.height * s)), Image.BILINEAR); a *= ease(min(1, reveal * 2))
    elif reveal < 1:
        w = int(m.width * ease(reveal)); m = m.copy(); ImageDraw.Draw(m).rectangle((w, 0, m.width, m.height), fill=0)
    x, y = int(xy[0] - m.width / 2), int(xy[1] - m.height / 2)
    for off, c, al in (((7, 8), shadow, 0.55), ((0, 0), col, 0.95)):
        if c is None: continue
        L = Image.new('RGBA', m.size, c + (0,)); L.putalpha(m.point(lambda v: int(v * al * a)))
        layer.alpha_composite(L, (x + off[0], y + off[1]))
# ---------- effects (image space) ----------
def dust(d, t, box, n=60, col=CREAM, seed=1, up=False):
    r = np.random.default_rng(seed); x0, y0, x1, y1 = box
    for k in range(n):
        px, py, sp, sz, ph = r.random(), r.random(), 0.02 + 0.05 * r.random(), 1.5 + 4 * r.random(), r.random() * 6.28
        x = x0 + ((px + t * sp) % 1) * (x1 - x0); y = y0 + ((py - (t * sp * 0.6 if up else -t * sp * 0.3)) % 1) * (y1 - y0) + 6 * math.sin(t * 1.3 + ph)
        d.ellipse((x - sz, y - sz, x + sz, y + sz), fill=col + (int(120 + 100 * math.sin(t * 2 + ph) ** 2),))
def snow(d, t, n=260, seed=3):
    r = np.random.default_rng(seed)
    for k in range(n):
        px, py, sp, sz, ph = r.random(), r.random(), 0.05 + 0.10 * r.random(), 2 + 6 * r.random(), r.random() * 6.28
        x = (px * IW + 40 * math.sin(t * 0.8 + ph)) % IW; y = ((py + t * sp) % 1) * IH
        d.ellipse((x - sz, y - sz, x + sz, y + sz), fill=CREAM + (int(150 + 90 * (sz / 8)),))
def strip(layer, c, w, h, col, a, angle=0):
    """printed paper strip under a word (rough edges), so the word reads on a busy picture"""
    if a <= 0: return
    m = Image.new('L', (int(w) + 40, int(h) + 40), 0); r = np.random.default_rng(int(w + h))
    pts = [(20 + i * w / 10, 20 + r.random() * 8) for i in range(11)] + [(20 + w - r.random() * 8, 20 + h / 2)] + [(20 + w - i * w / 10, 20 + h - r.random() * 8) for i in range(11)] + [(20 + r.random() * 8, 20 + h / 2)]
    ImageDraw.Draw(m).polygon(pts, fill=int(215 * a))
    if angle: m = m.rotate(angle, resample=Image.BICUBIC, expand=True)
    L = Image.new('RGBA', m.size, col + (0,)); L.putalpha(m); layer.alpha_composite(L, (int(c[0] - m.width / 2), int(c[1] - m.height / 2)))
def smoke(d, t, src, n=14, rise=900, drift=-120, r0=30, r1=170, rate=0.18, cols=(TEAL, CREAM, PETROL), a0=170, seed=5, start=-99):
    if t < start: return
    r = np.random.default_rng(seed); N = n * 3
    for k in range(N):
        age = ((t - max(start, 0)) * rate + k / N) % 1
        if t - start < age / rate: continue
        jx, jy = (r.random() - 0.5) * 2, (r.random() - 0.5) * 2
        rad = (r0 + (r1 - r0) * age) * (0.45 + 0.35 * r.random())
        x = src[0] + drift * age + 40 * math.sin(age * 9 + k) + jx * rad * 0.9; y = src[1] - rise * age + jy * rad * 0.6
        c = cols[k % len(cols)]; d.ellipse((x - rad, y - rad, x + rad, y + rad), fill=c + (int(a0 * (1 - age) ** 1.4 * min(1, age * 6)),))
def fire(d, t, src, w=120, h=170, start=-99):
    if t < start: return
    g = ramp(t, start, 0.6)
    for k, (c, s) in enumerate(((RED, 1.0), (ORANGE, 0.75), (MUSTARD, 0.5), (CREAM, 0.25))):
        pts = []
        for i in range(9):
            u = i / 8; fl = math.sin(t * 9 + i * 1.7 + k) * 0.18 + math.sin(t * 15 + i * 3.1) * 0.1
            hh = h * s * g * (0.55 + 0.45 * math.sin(u * math.pi)) * (1 + fl)
            pts.append((src[0] - w * s / 2 + u * w * s, src[1] - hh))
        pts = [(src[0] - w * s / 2, src[1])] + pts + [(src[0] + w * s / 2, src[1])]
        d.polygon(pts, fill=c + (235,))
def flash(d, t, at, t0, ang, size=170):
    u = (t - t0) / 0.35
    if not 0 <= u <= 1: return
    s = size * (0.4 + 0.8 * u); a = int(255 * (1 - u))
    for c, f in ((ORANGE, 1.0), (MUSTARD, 0.7), (CREAM, 0.4)):
        pts = []
        for i in range(16):
            rr = s * f * (1.0 if i % 2 == 0 else 0.42); th = ang + i * math.pi / 8
            pts.append((at[0] + rr * math.cos(th) * (1.6 if i % 4 == 0 else 1), at[1] + rr * math.sin(th)))
        d.polygon(pts, fill=c + (a,))
def debris(d, t, src, t0, n=40, seed=9, spread=1.0):
    u = t - t0
    if u < 0 or u > 2.2: return
    r = np.random.default_rng(seed)
    for k in range(n):
        ang = -math.pi / 2 + (r.random() - 0.5) * 2.2 * spread; v = 500 + 900 * r.random(); sz = 3 + 7 * r.random()
        x = src[0] + math.cos(ang) * v * u; y = src[1] + math.sin(ang) * v * u + 900 * u * u
        d.rectangle((x - sz, y - sz, x + sz, y + sz), fill=(PETROL if k % 3 else ORANGE) + (int(255 * max(0, 1 - u / 2.2)),))
def outline(d, poly, col, k, width=8):
    if k <= 0: return
    L = len(poly); seg = k * L
    pts = [poly[i % L] for i in range(int(seg) + 1)]
    if seg % 1 and int(seg) < L:
        a, b = poly[int(seg) % L], poly[(int(seg) + 1) % L]; f = seg % 1; pts.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
    if len(pts) > 1: d.line(pts, fill=col + (240,), width=width, joint='curve')
def fill_poly(layer, poly, col, a):
    if a <= 0: return
    L = Image.new('RGBA', layer.size, (0, 0, 0, 0)); ImageDraw.Draw(L).polygon(poly, fill=col + (int(110 * a),)); layer.alpha_composite(L)
def W(word, k=0):
    """time of the k-th occurrence of a word in the narration"""
    import re
    h = [w[1] for w in WD if re.sub(r'[^a-z0-9]', '', w[0].lower()) == word.lower()]; return h[k]
# ---------- scenes: (image, start, camera (fx, fy, z0, z1, px0, px1), back(layer, d, t), front(layer, d, t), shake times) ----------
def s01_back(L, d, t):
    ink(L, (300, 220), '1941', 200, ORANGE, reveal=ramp(t, 0.2, 0.5), shadow=PETROL)
    ink(L, (580, 400), 'T-34', 290, RED, reveal=ramp(t, W('t34') - 0.2, 0.45), stamp=True, shadow=PETROL)
def s01_front(L, d, t): dust(d, t, (0, 900, IW, IH), 70, CREAM, 1)
def s02_back(L, d, t): ink(L, (540, 870), 'PANTHER', 270, MUSTARD, reveal=ramp(t, W('panther') - 0.25, 0.55), shadow=PETROL)
def s02_front(L, d, t): dust(d, t, (0, 1200, IW, IH), 50, CREAM, 2)
GLACIS = [(260, 1420), (620, 1330), (690, 1500), (320, 1556)]
def s03_back(L, d, t): ink(L, (760, 470), '45 T', 230, PETROL, reveal=ramp(t, W('45') - 0.1, 0.4), stamp=True, shadow=CREAM)
def s03_front(L, d, t):
    k = ramp(t, W('sloped') - 0.1, 0.9); fill_poly(L, GLACIS, MUSTARD, k); outline(d, GLACIS, CREAM, k)
    ink(L, (330, 1090), '80 MM · 55°', 100, CREAM, reveal=ramp(t, W('sloped') + 0.4, 0.5), shadow=PETROL)
def s04_back(L, d, t): pass
def s04_front(L, d, t):
    t0 = W('punch') - 0.05; flash(d, t, (150, 410), t0, math.pi * 1.12, 190)
    smoke(d, t, (140, 420), n=10, rise=260, drift=-160, r0=30, r1=150, rate=0.5, cols=(CREAM, MUSTARD), a0=160, seed=11, start=t0)
    ink(L, (720, 170), '> 1 KM', 170, CREAM, reveal=ramp(t, W('kilometre') - 0.2, 0.45), shadow=PETROL)
    dust(d, t, (0, 1100, IW, IH), 40, CREAM, 4)
def s05_front(L, d, t):
    ink(L, (540, 210), 'KURSK', 230, CREAM, reveal=ramp(t, W('kursk') - 0.3, 0.5), shadow=PETROL)
    for i, (m, ta) in enumerate((('MAY', W('delayed')), ('JUNE', W('delayed') + 0.7), ('JULY', W('wait') - 0.2))):
        x = 230 + i * 310; strip(L, (x, 400), 250, 140, PETROL, ramp(t, ta, 0.3)); ink(L, (x, 400), m, 110, MUSTARD if i == 2 else CREAM, reveal=ramp(t, ta, 0.3), stamp=True)
        if i < 2:
            k = ramp(t, ta + 0.55, 0.25); w = 150 if i == 0 else 175
            if k > 0: d.line((x - w / 2 - 10, 410, x - w / 2 - 10 + (w + 20) * k, 395), fill=RED + (240,), width=14)
def s06_front(L, d, t):
    t0 = W('burned') - 0.2
    smoke(d, t, (580, 760), n=16, rise=760, drift=-260, r0=40, r1=200, rate=0.22, cols=(CREAM, TEAL, CREAM), a0=140, seed=6, start=t0)
    fire(d, t, (600, 800), 150, 210, start=t0)
def s07_back(L, d, t):
    ink(L, (540, 100), '5 JULY 1943', 120, CREAM, reveal=ramp(t, W('july') - 0.4, 0.5), shadow=PETROL)
    a = ramp(t, W('200') - 0.15, 0.3); k = ramp(t, W('10') - 0.25, 0.55)
    if a > 0:
        n = int(round(200 - 190 * k)); col = RED if k > 0.98 else CREAM
        ink(L, (540, 300), str(n), 260, col, a=a, shadow=PETROL)
    ink(L, (540, 470), 'READY FOR ACTION', 80, CREAM, reveal=ramp(t, W('ready') - 0.1, 0.4), shadow=PETROL)
def s07_front(L, d, t): dust(d, t, (0, 900, IW, IH), 60, CREAM, 7)
def s09_front(L, d, t):
    ink(L, (540, 210), 'MINES', 200, CREAM, reveal=ramp(t, W('mines') - 0.15, 0.25), stamp=True)
    ink(L, (540, 400), 'ARTILLERY', 150, MUSTARD, reveal=ramp(t, W('artillery') - 0.15, 0.25), stamp=True)
    smoke(d, t, (560, 1350), n=12, rise=500, drift=60, r0=40, r1=220, rate=0.6, cols=(CREAM, MUSTARD, PETROL), a0=170, seed=12, start=W('mines') - 0.1)
    debris(d, t, (560, 1350), W('mines') - 0.1, 50, 13)
SIDE = [(110, 1245), (650, 1250), (650, 1385), (115, 1380)]
def s10_front(L, d, t):
    debris(d, t, (520, 900), 0.05, 60, 21, 1.3)
    k = ramp(t, W('side') - 0.1, 0.7); fill_poly(L, SIDE, RED, k); outline(d, SIDE, RED, k)
    ink(L, (380, 1580), '40 MM', 200, RED, reveal=ramp(t, W('40') - 0.15, 0.4), stamp=True, shadow=PETROL)
def s11_front(L, d, t): snow(d, t)
def s12_front(L, d, t):
    ink(L, (335, 545), '6,000', 170, PETROL, reveal=ramp(t, W('6000') - 0.15, 0.5), shadow=CREAM)
    ink(L, (335, 690), 'PANTHERS', 80, PETROL, reveal=ramp(t, W('6000') + 0.3, 0.4), shadow=None)
    ta = W('57000') - 0.15
    if t > ta:
        k = ramp(t, ta, 0.3); strip(L, (640, 1250), 860, 200, CREAM, k, 8); ink(L, (640, 1250), '57,000 T-34', 150, RED, reveal=k, angle=8, stamp=True, shadow=PETROL)
def s13_front(L, d, t):
    smoke(d, t, (650, 900), n=18, rise=900, drift=-60, r0=40, r1=230, rate=0.13, cols=(TEAL, CREAM, PETROL), a0=150, seed=31)
    fire(d, t, (700, 935), 120, 120)
SC = [('01', 0.0, (.42, .45, 1.00, 1.07), s01_back, s01_front, ()),
      ('02', W('answer') - 0.25, (.5, .55, 1.06, 1.0), s02_back, s02_front, ()),
      ('03', W('almost') - 0.15, (.40, .70, 1.0, 1.06), s03_back, s03_front, ()),
      ('04', W('gun') - 0.25, (.25, .35, 1.08, 1.0), s04_back, s04_front, (W('punch') - 0.05,)),
      ('05', W('hitler') - 0.15, (.5, .40, 1.0, 1.06), None, s05_front, ()),
      ('06', W('two') - 0.15, (.6, .45, 1.0, 1.07), None, s06_front, ()),
      ('07', W('on') - 0.15, (.5, .45, 1.0, 1.08), s07_back, s07_front, ()),
      ('09', W('mines') - 0.2, (.5, .6, 1.08, 1.02), None, s09_front, (W('mines') - 0.1,)),
      ('10', W('hits') - 0.15, (.4, .6, 1.0, 1.06), None, s10_front, (W('hits'),)),
      ('11', W('even', 1) - 0.15, (.4, .5, 1.06, 1.0), None, s11_front, ()),
      ('12', W('just', 1) - 0.15, (.4, .45, 1.0, 1.06), None, s12_front, ()),
      ('13', W('no', 1) - 0.25, (.6, .5, 1.08, 1.0), None, s13_front, ())]
def render_scene(i):
    n, t0, cam, back, front, shakes = SC[i]
    t1 = SC[i + 1][1] if i + 1 < len(SC) else TOTAL
    d = t1 - t0 + XF; N = int(round(d * FPS)); out = OD + 's%02d.mp4' % i
    if os.path.exists(out): return out
    im, m = load(n); fx, fy, z0, z1 = cam
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{VW}x{VH}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', out + '.part.mp4'], stdin=subprocess.PIPE)
    tank = im.copy(); tank.putalpha(m)
    for f in range(N):
        tl = f / FPS; ta = t0 + tl
        C = im.copy()
        if back:
            Lb = Image.new('RGBA', (IW, IH), (0, 0, 0, 0)); back(Lb, ImageDraw.Draw(Lb), ta); C.alpha_composite(Lb); C.alpha_composite(tank)
        Lf = Image.new('RGBA', (IW, IH), (0, 0, 0, 0)); front(Lf, ImageDraw.Draw(Lf), ta); C.alpha_composite(Lf)
        if n == '07':
            g = ramp(ta, W('10') - 0.2, 1.2) * 0.55
            if g > 0: C = Image.blend(C, ImageEnhance.Color(C).enhance(0.15), g)
        u = tl / d; z = z0 + (z1 - z0) * (0.3 * u + 0.7 * ease(u))
        sx = sy = 0
        for s in shakes:
            e = ta - s
            if 0 <= e < 0.6: amp = 22 * (1 - e / 0.6); sx += amp * math.sin(e * 71); sy += amp * math.cos(e * 53)
        cw, ch = VW / z, VH / z; x0 = min(max(fx * IW - cw / 2, 0), IW - cw) + sx / z; y0 = min(max(fy * IH - ch / 2, 0), IH - ch) + sy / z
        fr = C.convert('RGB').transform((VW, VH), Image.AFFINE, (cw / VW, 0, x0, 0, ch / VH, y0), resample=Image.BILINEAR)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait(); os.replace(out + '.part.mp4', out); print('scene', i, flush=True); return out
def concat(clips):
    out = OD + 'cut.mp4'
    if os.path.exists(out): return out
    inp, fl, prev, acc = [], [], '[0:v]', None
    durs = [(SC[i + 1][1] if i + 1 < len(SC) else TOTAL) - SC[i][1] + XF for i in range(len(SC))]
    acc = durs[0] - XF
    for c in clips: inp += ['-i', c]
    for i in range(1, len(clips)):
        o = f'[x{i}]'; fl.append(f'{prev}[{i}:v]xfade=transition=fade:duration={XF}:offset={acc:.3f}{o}'); prev = o; acc += durs[i] - XF
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *inp, '-filter_complex', ';'.join(fl), '-map', prev, '-t', f'{TOTAL:.3f}', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', out], check=True)
    return out
def subs(out):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import vv
    def ts(t): t = max(t, 0); return '%d:%02d:%05.2f' % (t // 3600, t % 3600 // 60, t % 60)
    L = ['[Script Info]', 'ScriptType: v4.00+', f'PlayResX: {VW}', f'PlayResY: {VH}', 'WrapStyle: 2', '', '[V4+ Styles]',
         'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
         'Style: Sub,Anton,80,&H00C8E4F0,&H000000FF,&H1E363418,&H1E363418,0,0,0,0,100,100,1,0,3,12,0,2,150,150,470,1',
         '', '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
    cs = vv.chunks(WD, 28)
    for i, (a, b, t) in enumerate(cs):
        b2 = cs[i + 1][0] - 0.05 if i + 1 < len(cs) and cs[i + 1][0] - b < 0.7 else b + 0.4
        L.append(f'Dialogue: 0,{ts(a)},{ts(b2)},Sub,,0,0,0,,{{\\fad(150,100)}}{t.upper()}')
    open(out, 'w').write('\n'.join(L) + '\n')
def sound(out):
    if os.path.exists(out): return
    fl = (f"[0]aformat=sample_rates=48000:channel_layouts=stereo,apad=whole_dur={TOTAL:.3f}[v];[1]atrim=0:{TOTAL:.3f},afade=t=out:st={TOTAL - 5:.3f}:d=5,aformat=sample_rates=48000:channel_layouts=stereo,volume=0.12[m];"
          "[v]asplit[v1][v2];[m][v2]sidechaincompress=threshold=0.03:ratio=5:attack=30:release=900[md];[v1][md]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', E + 'il/vcut.wav', '-i', '/home/user/Brnkry/chronik/musik/documentary_show.mp3', '-filter_complex', fl, '-map', '[a]', '-t', f'{TOTAL:.3f}', '-c:a', 'aac', '-b:a', '192k', out], check=True)
if __name__ == '__main__':
    if 'frames' in sys.argv:            # test stills: one frame per scene at the given offsets
        for i, (n, t0, *_r) in enumerate(SC):
            t1 = SC[i + 1][1] if i + 1 < len(SC) else TOTAL; print(i, n, round(t0, 2), round(t1 - t0, 2))
        sys.exit()
    from multiprocessing import Pool
    with Pool(os.cpu_count()) as pool: clips = pool.map(render_scene, range(len(SC)))
    cut = concat(clips); sound(OD + 'mix.m4a'); subs(OD + 'subs.ass')
    fin = E + 'Panther_Illustrated_EN.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', cut, '-i', OD + 'mix.m4a', '-vf', f"noise=alls=5:allf=t,subtitles={OD}subs.ass:fontsdir={FD}",
                    '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-c:a', 'copy', '-t', f'{TOTAL:.3f}', '-movflags', '+faststart', fin], check=True)
    print('IL_DONE', flush=True)
