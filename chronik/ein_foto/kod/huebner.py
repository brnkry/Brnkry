# Ein Foto, eine Geschichte | Folge 1: Willi Hübner, Lauban 1945. 1080x1920, 30 fps.
# One photo: a slow camera over Boran's high-res original; the black-and-white print turns steadily into his colourised version
# over the whole video and is fully coloured (and fully visible) at the reveal. No bar.
# python3 huebner.py SW.jpg COLOR.jpg AUDDIR(voice.raw f32 48k mono + words.json) MUSIC_A.raw MUSIC_B.raw FONT.otf WORK OUT.mp4 [preview t1,t2,...]
# Shots: separate slow push-ins joined by soft dissolves (no sweeps across the photo, so the boy stays hidden until the reveal).
import sys, os, json, subprocess, numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SWP, COLP, AUD, MUSA, MUSB, FONT, WORK, OUT = sys.argv[1:9]
W, H, FPS, SR = 1080, 1920, 30, 48000
VY0, VH = 300, 1320                    # photo viewport (centred: 960)
IV, GR, DK = (236, 232, 222), (150, 148, 142), 10
os.makedirs(WORK, exist_ok=True)
WS = json.load(open(f'{AUD}/words.json'))['words']
def WT(txt, n=0): return [w for w in WS if w['text'] == txt][n]['start']
DUR = WS[-1]['end'] + 1.6
NF = int(DUR * FPS)
REV = WT('Sein')                          # reveal: "Sein Name ist Willi Hübner."

g_sw = np.asarray(Image.open(SWP).convert('L')).astype(np.float32)
g_co = np.asarray(Image.open(COLP).convert('RGB')).astype(np.float32)
SH_, SW_ = g_sw.shape
FULL = SW_ * VH / W / SH_
SW_IM = Image.fromarray(g_sw.astype(np.uint8)); CO_IM = Image.fromarray(g_co.astype(np.uint8))                  # zoom that shows the whole width

# one continuous camera over the single photo: a smooth path (monotone cubic, no stops, no overshoot) through
# the details the narration names. The path goes around the boy's face (it never enters the face area before the reveal).
from scipy.interpolate import PchipInterpolator
PATH = [(0.0, .50, .76, .46), (5.4, .50, .74, .40),        # handshake, slow push-in
        (7.2, .44, .45, .48), (8.4, .42, .27, .54),          # up the line of soldiers
        (12.0, .47, .25, .51),
        (13.7, .28, .30, .46), (22.0, .27, .30, .40),       # Goebbels
        (23.3, .36, .70, .36), (24.6, .63, .66, .32),       # down along his coat, across the handshake to the chest
        (31.6, .65, .645, .28),                             # Iron Cross
        (32.9, .90, .68, .34), (34.2, .91, .26, .42),       # along the coats to the right, then up
        (REV - 0.4, .91, .21, .38)]                         # soldiers on the right (right edge of the crop = photo edge)
TR0, TR1 = REV - 0.4, REV + 2.6                             # reveal: one smooth pull-back to the whole photo
_pt = np.array([p[0] for p in PATH])
_px = PchipInterpolator(_pt, [p[1] for p in PATH]); _py = PchipInterpolator(_pt, [p[2] for p in PATH]); _pz = PchipInterpolator(_pt, np.log([p[3] for p in PATH]))
def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def shotcam(k, t):
    t = min(max(t, 0), DUR)
    if t < TR0: return float(_px(t)), float(_py(t)), float(np.exp(_pz(t)))
    if t < TR1:   # zoom about a fixed point: positions interpolated in 1/zoom, so the move has no drift or wobble
        u = 0.5 - 0.5 * np.cos(np.pi * (t - TR0) / (TR1 - TR0))
        z0, z1 = PATH[-1][3], FULL; z = float(np.exp(np.log(z0) + (np.log(z1) - np.log(z0)) * u))
        w = (z - z0) / (z1 - z0)
        return PATH[-1][1] + (.5 - PATH[-1][1]) * w, PATH[-1][2] + (.5 - PATH[-1][2]) * w, z
    u = (t - TR1) / (DUR - TR1); u = u * u * (3 - 2 * u) * 0.6 + u * 0.4
    return .5, .5, float(FULL * (1 - 0.035 * u))
def shots_at(t): return [(0, 1.0)]
def colmix(t): return ease(t / (REV + 0.7)) if t < REV + 0.7 else 1.0

def font(s): return ImageFont.truetype(FONT, s)
LAB = [(WT('Lauban,'), WT('Im') - 0.2, 'LAUBAN, MÄRZ 1945', 'NIEDERSCHLESIEN', 1400),
       (WT('Joseph'), WT('Er') + 1.2, 'JOSEPH GOEBBELS', 'REICHSMINISTER FÜR PROPAGANDA', 1400),
       (WT('Eiserne'), WT('Bei') + 1.5, 'EISERNES KREUZ', '2. KLASSE', 1400),
       (WT('Willi'), DUR + 1, 'WILLI HÜBNER', None, 1310)]
SUB2 = [(WT('16'), '16 JAHRE ALT', 1440), (WT('starb'), 'GESTORBEN 2010', 1515)]

def shadowtext(lay, xy, s, f, fill, a):
    dl = ImageDraw.Draw(lay)
    for o in range(10, 0, -2): dl.text(xy, s, font=f, fill=(0, 0, 0, int(30 * a)), stroke_width=o)
    dl.text(xy, s, font=f, fill=fill + (int(255 * a),))

def view(cx, cy, z, cm, clamp=True):
    ch = SH_ * z; cw = ch * W / VH
    x0 = cx * SW_ - cw / 2; y0 = cy * SH_ - ch / 2
    if clamp and cw <= SW_: x0 = min(max(x0, 0), SW_ - cw)
    if clamp and ch <= SH_: y0 = min(max(y0, 0), SH_ - ch)
    # crop with padding (the whole-photo view is wider than the viewport's photo area)
    sx = W / cw
    ox, oy = -x0 * sx, -y0 * sx                       # position of the photo's origin in the viewport
    pw, ph = SW_ * sx, SH_ * sx
    vp = np.full((VH, W, 3), DK, np.float32)
    # region of the viewport covered by the photo
    ax0, ay0 = max(0, int(np.floor(ox))), max(0, int(np.floor(oy))); ax1, ay1 = min(W, int(np.ceil(ox + pw))), min(VH, int(np.ceil(oy + ph)))
    bx = (max(0, (ax0 - ox) / sx), max(0, (ay0 - oy) / sx), min(SW_, (ax1 - ox) / sx), min(SH_, (ay1 - oy) / sx))
    a = np.asarray(SW_IM.resize((ax1 - ax0, ay1 - ay0), Image.BICUBIC, box=bx)).astype(np.float32)
    b = np.asarray(CO_IM.resize((ax1 - ax0, ay1 - ay0), Image.BICUBIC, box=bx)).astype(np.float32)
    mix = a[..., None] * (1 - cm) + b * cm
    # soft edge where the photo ends inside the viewport (reveal)
    yy, xx = np.mgrid[ay0:ay1, ax0:ax1].astype(np.float32)
    e = np.minimum.reduce([np.clip((xx - ox) / 18, 0, 1), np.clip((ox + pw - xx) / 18, 0, 1), np.clip((yy - oy) / 18, 0, 1), np.clip((oy + ph - yy) / 18, 0, 1)])
    vp[ay0:ay1, ax0:ax1] = mix * e[..., None] + DK * (1 - e[..., None])
    return vp

def frame(t):
    cm = colmix(t); vp = None
    for k, w in shots_at(t):
        v = view(*shotcam(k, t), cm, clamp=t < TR0); vp = v * w if vp is None else vp + v * w
    im = np.full((H, W, 3), DK, np.float32); im[VY0:VY0 + VH] = vp
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vig = 1 - 0.40 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - 960) / 760.0) ** 2).clip(0, 1.6) / 1.6
    fade = np.clip((yy - VY0) / 160, 0, 1) * np.clip((VY0 + VH - yy) / 160, 0, 1)
    flick = 1 + 0.012 * np.sin(t * 23.0) + 0.008 * np.sin(t * 7.3 + 1)
    im = im * (vig * fade)[..., None] * flick + DK * (1 - fade[..., None])
    im += np.random.default_rng(int(t * FPS)).normal(0, 5, (H, W))[..., None]
    img = Image.fromarray(im.clip(0, 255).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(img)
    f = font(46); s = 'EIN FOTO, EINE GESCHICHTE'; d.text(((W - d.textlength(s, f)) / 2, 150), s, font=f, fill=IV)
    d.line((390, 230, 690, 230), fill=GR, width=2)
    f = font(34); s = 'FOLGE 1'; d.text(((W - d.textlength(s, f)) / 2, 255), s, font=f, fill=GR)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for ta, tb, lab, sub, y in LAB:
        if not (ta - 0.05 <= t <= tb + 0.4): continue
        al = min(ease((t - ta + 0.05) / 0.35), 1 - ease((t - tb) / 0.4)); rise = 24 * (1 - ease((t - ta + 0.05) / 0.45))
        big = sub is None; sz = 112 if big else 78; f = font(sz)
        while ImageDraw.Draw(lay).textlength(lab, f) > 820: sz -= 4; f = font(sz)
        x = (W - ImageDraw.Draw(lay).textlength(lab, f)) / 2
        if sub:   # soft dark backing so the words read on light coats
            bh = sz + 18 + 52; bw = max(ImageDraw.Draw(lay).textlength(lab, f), 600) + 120
            bk = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(bk).rounded_rectangle(((W - bw) / 2, y - 20, (W + bw) / 2, y + bh + 20), 30, fill=(4, 5, 6, int(150 * al)))
            lay.alpha_composite(bk.filter(ImageFilter.GaussianBlur(28)))
        shadowtext(lay, (x, y + rise), lab, f, IV, al)
        if sub:
            f2 = font(40); ImageDraw.Draw(lay).text(((W - ImageDraw.Draw(lay).textlength(sub, f2)) / 2, y + sz + 18 + rise), sub, font=f2, fill=(205, 200, 190, int(255 * al)), stroke_width=3, stroke_fill=(0, 0, 0, int(160 * al)))
    for ta, s, y in SUB2:
        if t < ta - 0.05: continue
        al = ease((t - ta + 0.05) / 0.35); rise = 18 * (1 - ease((t - ta + 0.05) / 0.45)); f2 = font(52 if '16' in s else 40)
        col = IV if '16' in s else (190, 186, 176)
        x = (W - ImageDraw.Draw(lay).textlength(s, f2)) / 2; shadowtext(lay, (x, y + rise), s, f2, col, al)
    img.alpha_composite(lay)
    return img.convert('RGB')

def render_chunk(args):
    c, a, b = args; out = f'{WORK}/part{c:02d}.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-b:v', '14M', '-maxrate', '18M', '-bufsize', '28M', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(a, b): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); return out

def breath_gate(v, below=24.0, hold=0.08, pre=0.03, minlen=0.06, ramp=0.025):
    n = int(0.01 * SR); m = len(v) // n
    db = 20 * np.log10(np.sqrt((v[:m * n].reshape(m, n) ** 2).mean(1)) + 1e-9)
    ref = np.median([db[int(w['start'] * 100):int(w['end'] * 100) + 1].max() for w in WS if w['end'] > w['start'] + 0.02])
    q = db < ref - below; keep = ~q
    h, p_ = int(hold * 100), int(pre * 100); k2 = keep.copy()
    for i in np.where(keep)[0]: k2[max(0, i - p_):i + h + 1] = True
    i = 0
    while i < m:   # only gate runs that are long enough
        if not k2[i]:
            j = i
            while j < m and not k2[j]: j += 1
            if j - i < int(minlen * 100): k2[i:j] = True
            i = j
        else: i += 1
    g = np.repeat(k2.astype(np.float32), n); g = np.concatenate([g, np.ones(len(v) - len(g), np.float32)])
    r = int(ramp * SR); c = np.cumsum(np.concatenate([np.zeros(1), g])); g2 = (c[r:] - c[:-r]) / r
    g = np.concatenate([np.full(r // 2, g2[0]), g2, np.full(len(g) - len(g2) - r // 2, g2[-1])])[:len(v)]
    return v * g

def audio():
    v = np.fromfile(f'{AUD}/voice.raw', np.float32); v = v / np.abs(v).max() * 0.89; v = breath_gate(v)
    N = int(DUR * SR); voice = np.zeros(N, np.float32); voice[:min(N, len(v))] = v[:N]
    # music as in "Eine Minute vor": the build-up of the long video (ends at 114.2) runs from the first second and peaks at the name,
    # then the quiet continuation carries the reveal
    ma = np.fromfile(MUSA, np.float32).reshape(-1, 2); mb = np.fromfile(MUSB, np.float32).reshape(-1, 2)
    nR = int(REV * SR); i0 = int((114.2 - REV) * SR)
    mus = np.zeros((N, 2), np.float32); mus[:nR] = ma[i0:i0 + nR] + mb[i0:i0 + nR]
    fc = int(0.35 * SR); mus[nR - fc:nR] *= np.linspace(1, 0, fc)[:, None] ** 2
    n1 = N - nR + int(0.3 * SR); j0 = nR - int(0.3 * SR); src0 = int(120.0 * SR)
    tail = mb[src0:src0 + n1].copy(); fi_ = int(1.2 * SR); tail[:fi_] *= np.linspace(0, 1, fi_)[:, None]
    fo = int(2.5 * SR); tail[-fo:] *= np.linspace(1, 0, fo)[:, None]
    mus[j0:j0 + len(tail)] += tail * 0.7
    def mavg(x, n):
        c = np.cumsum(np.concatenate([np.zeros(n // 2), x, np.zeros(n - n // 2)]).astype(np.float64)); c = np.concatenate([[0], c])
        return ((c[n:n + len(x)] - c[:len(x)]) / n).astype(np.float32)
    env = mavg(np.sqrt(mavg(voice ** 2, int(0.05 * SR))), int(0.25 * SR))
    duck = 1 - 0.55 * np.clip(env / 0.08, 0, 1)
    vr = np.sqrt((voice[voice != 0] ** 2).mean()); mr = np.sqrt((mus[:nR] ** 2).mean())
    mus *= (vr / mr) * 10 ** (-9 / 20); mus *= duck[:, None]
    mix = voice[:, None] + mus
    mix.astype(np.float32).tofile(f'{WORK}/mix.raw')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', f'{WORK}/mix.raw',
                    '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), '-c:a', 'pcm_s16le', f'{WORK}/mix.wav'], check=True)

if __name__ == '__main__':
    if len(sys.argv) > 9:
        ts = [float(x) for x in sys.argv[9].split(',')]
        P = Image.new('RGB', (len(ts) * 270, 480))
        for i, tt in enumerate(ts): P.paste(frame(tt).resize((270, 480)), (i * 270, 0))
        P.save(f'{WORK}/preview.jpg', quality=90); print('REV', REV, 'DUR', DUR); sys.exit()
    audio()
    nc = os.cpu_count(); per = int(np.ceil(NF / nc))
    with Pool(nc) as p: parts = p.map(render_chunk, [(c, c * per, min(NF, (c + 1) * per)) for c in range(nc)])
    with open(f'{WORK}/list.txt', 'w') as fl:
        for q in parts: fl.write(f"file '{os.path.abspath(q)}'\n")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{WORK}/list.txt', '-i', f'{WORK}/mix.wav',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', OUT], check=True)
    print('fertig', OUT, round(DUR, 2))
