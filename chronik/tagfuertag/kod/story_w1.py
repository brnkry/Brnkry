# Instagram-/Facebook-Story Woche 1 (9:16, 18 s): Einstieg mit der Stimme aus dem Video
# ("1. September, 4.45 Uhr." / Danzig, Westerplatte / "200 Soldaten ... 12 Stunden"), Frage "Wie lange hielten sie?",
# dann Karte "Jetzt auf YouTube, hier tippen" mit gestricheltem Rahmen für den Link-Sticker.
# python3 story_w1.py ARCH_DIR VOICE48_RAW MUSIC_A_RAW MUSIC_B_RAW QUARTERBACK_OTF OUT_MP4
import sys, os, math, subprocess
import numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ARCH, VOICE, MA, MB, QB, OUT = sys.argv[1:7]
W, H, FPS, CFPS = 1080, 1920, 30, 25
T = 18.0
PW, RED, BG = (238, 236, 230), (214, 34, 48), (8, 9, 11)
SR = 48000

# Stimme: Ausschnitte aus der Rohstimme (Schnitt in den Pausen), Platz in der Story
VSEG = [(58.55, 61.10, 0.10), (79.70, 84.55, 2.95), (84.60, 88.70, 8.20)]
def vt(raw, k):        # Rohzeit eines Wortes -> Storyzeit im Abschnitt k
    a, b, s = VSEG[k]; return s + raw - a
Q0, C0 = 12.45, 14.40  # Frage, Schlusskarte

def qb(n): return ImageFont.truetype(QB, n)
def eio(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)

CLIPS = {}
def clip(name):
    if name not in CLIPS:
        CLIPS[name] = np.memmap(f'{ARCH}/{name}.raw', np.uint8, mode='r').reshape(-1, 540, 720)
    return CLIPS[name]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1.1 - 0.6 * (((xx - W / 2) / (W * 0.8)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2), 0.3, 1)

# (von, bis, Clip, Startbild, Bildmitte x im Clip, Schwenk px)
SHOTS = [(0.0, 2.95, 'border', 10, 250, 40), (2.95, 8.20, 'ship', 20, 430, -30),
         (8.20, Q0, 'art', 5, 430, 30), (Q0, T, 'bomb', 0, 470, -40)]
def film(t):
    for a, b, name, f0, cx, pan in SHOTS:
        if a <= t < b or (b == T and t >= a): break
    c = clip(name); i = min(len(c) - 1, f0 + int((t - a) * CFPS))
    g = np.asarray(c[i], np.float32)
    cw = 540 * W / H; x = cx + pan * ((t - a) / (b - a) - 0.5) - cw / 2; x = max(0, min(720 - cw, x))
    im = Image.fromarray(g.astype(np.uint8)).resize((W, H), Image.BICUBIC, box=(x, 0, x + cw, 540))
    im = im.filter(ImageFilter.UnsharpMask(4, 70, 2))
    a_ = np.asarray(im, np.float32); a_ = (a_ - 128) * 1.12 + 124
    a_ = a_ * VIG
    rgb = np.stack([a_ * 1.0, a_ * 0.985, a_ * 0.96], -1)
    return rgb

def layer(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
def put(can, s, xy, size, col, k, anchor='mm', slant=0.0, rise=26):
    if k <= 0: return
    L = layer(); d = ImageDraw.Draw(L); f = qb(size)
    while f.getlength(s) > 960: size -= 4; f = qb(size)
    x, y = xy; y += (1 - k) * rise
    d.text((x, y), s, font=f, fill=col + (int(255 * k),), anchor=anchor)
    if slant: L = L.transform(L.size, Image.AFFINE, (1, slant, -slant * y, 0, 1, 0), Image.BICUBIC)
    sh = layer(); sh.paste((0, 0, 0, int(225 * k)), (0, 0), L.getchannel('A'))
    can.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)), (5, 9)); can.alpha_composite(L)
def bars(can, y, w, k):     # weißer und roter Streifen (Polens Farben) unter der Serienkennung
    d = ImageDraw.Draw(can); w = w * eio(k)
    d.rectangle((W / 2 - w / 2, y, W / 2 + w / 2, y + 9), fill=PW + (255,))
    d.rectangle((W / 2 - w / 2, y + 15, W / 2 + w / 2, y + 24), fill=RED + (255,))
def dashed(can, box, k):
    d = ImageDraw.Draw(can); x0, y0, x1, y1 = box; per = 2 * (x1 - x0) + 2 * (y1 - y0)
    def pt(q):
        q %= per
        if q < x1 - x0: return (x0 + q, y0)
        q -= x1 - x0
        if q < y1 - y0: return (x1, y0 + q)
        q -= y1 - y0
        if q < x1 - x0: return (x1 - q, y1)
        return (x0, y1 - (q - (x1 - x0)))
    for i in range(0, int(per * k), 36): d.line([pt(i), pt(i + 20)], fill=PW + (220,), width=5)

def frame(n):
    t = n / FPS
    rgb = film(t)
    dark = 0.0
    if t >= Q0: dark = 0.55 * eio((t - Q0) / 0.35)
    if t >= C0: dark = 0.55 + 0.17 * eio((t - C0) / 0.35)
    rgb = rgb * (1 - dark) + np.array(BG, np.float32) * dark
    noise = np.random.default_rng(n).normal(0, 7, (H, W, 1)).astype(np.float32)
    can = Image.fromarray(np.clip(rgb + noise, 0, 255).astype(np.uint8)).convert('RGBA')
    if t < 2.95:
        put(can, '1. SEPTEMBER 1939', (W / 2, 520), 92, PW, eio((t - vt(58.76, 0)) / 0.3), slant=0.2)
        put(can, '4:45 UHR', (W / 2, 690), 200, RED, eio((t - vt(59.78, 0)) / 0.3))
    elif t < 8.20:
        put(can, 'LINIENSCHIFF', (W / 2, 1080), 64, PW, eio((t - vt(81.40, 1)) / 0.3))
        put(can, 'SCHLESWIG-HOLSTEIN', (W / 2, 1160), 64, PW, eio((t - vt(81.92, 1)) / 0.3))
        put(can, 'WESTERPLATTE', (W / 2, 1320), 150, RED, eio((t - vt(83.82, 1)) / 0.3))
    elif t < Q0:
        put(can, '200 SOLDATEN', (W / 2, 760), 150, PW, eio((t - vt(85.10, 2)) / 0.3))
        put(can, 'SOLLEN', (W / 2, 900), 70, PW, eio((t - vt(86.64, 2)) / 0.3))
        put(can, '12 STUNDEN', (W / 2, 1040), 170, RED, eio((t - vt(87.20, 2)) / 0.3))
        put(can, 'DURCHHALTEN', (W / 2, 1180), 96, PW, eio((t - vt(87.90, 2)) / 0.3))
    elif t < C0:
        u = t - Q0
        put(can, 'WIE LANGE', (W / 2, 820), 150, PW, eio(u / 0.3))
        put(can, 'HIELTEN SIE?', (W / 2, 990), 170, RED, eio((u - 0.35) / 0.3))
    else:
        u = t - C0
        put(can, 'DIE ERSTE WOCHE', (W / 2, 380), 84, PW, eio(u / 0.3), slant=0.2)
        put(can, 'DES ZWEITEN WELTKRIEGS', (W / 2, 470), 64, PW, eio((u - 0.1) / 0.3))
        if u > 0.25: bars(can, 540, 620, (u - 0.25) / 0.35)
        put(can, 'JETZT AUF YOUTUBE', (W / 2, 900), 104, PW, eio((u - 0.4) / 0.3))
        put(can, 'HIER TIPPEN', (W / 2, 1070), 160, RED, eio((u - 0.6) / 0.3))
        if u > 0.9:      # Pfeil nach unten auf den Rahmen für den Link-Sticker
            k = eio((u - 0.9) / 0.3); bob = 10 * math.sin(u * 6); d = ImageDraw.Draw(can); ax, ay = W / 2, 1270 + bob
            d.rectangle((ax - 16, ay - 70, ax + 16, ay), fill=PW + (int(255 * k),))
            d.polygon([(ax - 50, ay), (ax + 50, ay), (ax, ay + 56)], fill=PW + (int(255 * k),))
        if u > 1.0: dashed(can, (190, 1400, 890, 1580), eio((u - 1.0) / 0.5))
    return np.asarray(can.convert('RGB')).tobytes()

def audio(path):
    v = np.fromfile(VOICE, np.float32); N = int(T * SR); vo = np.zeros(N, np.float32)
    for a, b, s in VSEG:
        seg = v[int(a * SR):int(b * SR)].copy(); f = int(0.015 * SR)
        seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        i = int(s * SR); vo[i:i + len(seg)] += seg
    # Musik wie im Video: die Steigerung der Intro-Musik läuft durch und erreicht ihr Ende kurz vor Schluss
    M0 = 114.2 - (T - 1.0)
    m = (np.fromfile(MA, np.float32).reshape(-1, 2) + np.fromfile(MB, np.float32).reshape(-1, 2))[int(M0 * SR):int(M0 * SR) + N]
    m = m / (np.sqrt((m ** 2).mean()) + 1e-9)
    vr = np.sqrt((vo[vo != 0] ** 2).mean())
    env = np.convolve(np.abs(vo), np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same'); duck = 1 - 0.5 * np.clip(env / (vr * 0.6), 0, 1)
    g = np.full(N, 0.30, np.float32); tq = int(Q0 * SR); g[tq:] = np.linspace(0.30, 0.55, N - tq) if N > tq else 0.55
    fo = int(1.6 * SR); g[-fo:] *= np.linspace(1, 0, fo)
    mix = m * (vr * g * duck)[:, None] + vo[:, None]
    mix.astype(np.float32).tofile(path)

if __name__ == '__main__':
    raw = OUT + '.f32'; audio(raw)
    nf = int(T * FPS)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', raw,
                          '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-map', '0:v', '-map', '1:a',
                          '-c:v', 'libx264', '-preset', 'slow', '-b:v', '9M', '-maxrate', '12M', '-bufsize', '18M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                          '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    with Pool(os.cpu_count()) as pool:
        for b in pool.imap(frame, range(nf), chunksize=4): p.stdin.write(b)
    p.stdin.close(); p.wait(); os.remove(raw); print(OUT)
