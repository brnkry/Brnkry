# Panzerfunker clip (Boran's colourised 9:16 4K edit): adds a footage-style title on top, a hook under the film at the start and
# German subtitles right under the film (the English ones are already burned into the picture), word by word with the original narration.
# Overlay frames are written only when they change (concat list), then laid over the untouched source; source audio is kept.
import sys, os, json, hashlib, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
T = '/tmp/claude-0/-home-user-Brnkry/20fcd4ae-a45e-586b-9e5a-d5e860e017bc/scratchpad/tank/'
SRC = T + 'dl/src.mp4'; OUTD = T + 'ov/'; os.makedirs(OUTD, exist_ok=True)
W, H, FPS = 2160, 3840, 30; S = 2.0                     # all layout numbers below are in 1080x1920 units, times S
DUR = 45.1667
BAND_TOP, BAND_BOT = 1126, 2713                         # the film inside the frame (measured)
CREAM = (240, 236, 226); YEL = (236, 182, 40); RED = (205, 40, 40)
def mont(px, wg=900):
    f = ImageFont.truetype('/home/user/Brnkry/chronik/fonts/Montserrat.ttf', int(px)); f.set_variation_by_axes([wg]); return f
def mono(px): return ImageFont.truetype('/tmp/claude-0/fonts/SpecialElite.ttf', int(px))
def clamp(x): return max(0.0, min(1.0, x))
def eout(x): x = clamp(x); return 1 - (1 - x) ** 3
# German narration (whisper, word times); "Funkkladde" = radio log (English on screen: "radio records")
CUES = [
 [('Nicht', 2.0), ('leicht', 2.66), ('ist', 2.9), ('es', 3.2), ('für', 3.34), ('den', 3.44), ('künftigen', 3.58), ('Panzerfunker.', 4.0)],
 [('Er', 5.16), ('muss', 5.28), ('es', 5.48), ('lernen,', 5.72), ('auch', 6.32), ('bei', 6.42), ('noch', 6.5), ('so', 6.76), ('bewegter', 6.9), ('Fahrt,', 7.36)],
 [('seine', 8.0), ('Funkkladde', 8.1), ('sauber', 8.82), ('zu', 9.16), ('führen.', 9.42)],
 [('Ein', 39.15), ('finnischer', 39.27), ('Offizier', 39.69), ('unter', 40.19), ('den', 40.41), ('Schülern.', 40.63)],
]
ENDS = [4.95, 7.85, 10.3, 41.6]
KEY = {'Panzerfunker.', 'Funkkladde', 'finnischer'}
def shadowed(can, draw_fn, blur=10 * S, off=(4 * S, 7 * S), a=0.75):
    L = Image.new('RGBA', can.size, (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(L))
    sh = Image.new('RGBA', can.size, (0, 0, 0, 0)); sh.putalpha(L.getchannel('A').point(lambda v: int(v * a)))
    can.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)), (int(off[0]), int(off[1]))); can.alpha_composite(L)
def lines_of(words, f, maxw):
    out = [[]]
    for w in words:
        test = ' '.join(x for x, _ in out[-1] + [w])
        if out[-1] and f.getlength(test.upper()) > maxw: out.append([])
        out[-1].append(w)
    return out
def subs(can, t):
    for cue, end in zip(CUES, ENDS):
        if not (cue[0][1] - 0.05 <= t < end + 0.25): continue
        fo = clamp((end + 0.25 - t) / 0.25); f = mont(50 * S); fk = mont(50 * S * 1.08)
        ls = lines_of(cue, f, 740 * S); lh = 64 * S; y0 = BAND_BOT + 110 * S - (len(ls) - 1) * lh / 2 + 20 * S
        def draw(d):
            for i, l in enumerate(ls):
                sp = f.getlength(' ') * 0.8
                ws = [(w.upper(), wt, fk if w in KEY else f) for w, wt in l]
                tot = sum(ff.getlength(s) for s, _, ff in ws) + sp * (len(ws) - 1); x = W / 2 - tot / 2
                for s, wt, ff in ws:
                    a = clamp((t - wt + 0.04) / 0.18) * fo
                    if a > 0: d.text((x, y0 + i * lh), s, font=ff, fill=(YEL if ff is fk else CREAM) + (int(255 * a),), anchor='lm')
                    x += ff.getlength(s) + sp
        shadowed(can, draw)
def title(can, t):
    """footage-style label on top: REC dot + typewriter archive tag, then the big two-line title typing on; stays all video"""
    a0 = clamp(t / 0.3)
    tag = 'ARCHIVAUFNAHMEN  ·  WEHRMACHT'; ft = mono(34 * S); n = int(clamp((t - 0.1) / 0.9) * len(tag) + 0.999)
    ty = 300 * S
    def d1(d):
        tw = ft.getlength(tag); x = W / 2 - tw / 2 + 18 * S
        if (t % 1.0) < 0.6 or t < 1.2: d.ellipse((x - 34 * S, ty - 9 * S, x - 16 * S, ty + 9 * S), fill=RED + (int(255 * a0),))
        d.text((x, ty), tag[:n], font=ft, fill=(225, 220, 205, int(255 * a0)), anchor='lm')
    shadowed(can, d1, 6 * S, (2 * S, 4 * S))
    L1, L2 = 'SO WURDEN DEUTSCHE', 'PANZERFUNKER AUSGEBILDET'
    f1 = mont(76 * S); f2 = mont(76 * S)
    while f2.getlength(L2) > 800 * S: f2 = mont(f2.size - 2)
    f1 = mont(f2.size * 0.86)
    def d2(d):
        for s, f, y, col, t0 in ((L1, f1, 385 * S, CREAM, 0.5), (L2, f2, 465 * S, YEL, 0.95)):
            tw = f.getlength(s); x = W / 2 - tw / 2
            for i, ch in enumerate(s):
                a = clamp((t - t0 - i * 0.025) / 0.15)
                if a > 0: d.text((x, y), ch, font=f, fill=col + (int(255 * a),), anchor='lm')
                x += f.getlength(ch)
        u = eout((t - 1.6) / 0.5)
        if u > 0: tw = f2.getlength(L2); d.rectangle((W / 2 - tw / 2, 512 * S, W / 2 - tw / 2 + 170 * S * u, 520 * S), fill=RED + (255,))
    shadowed(can, d2)
def hook(can, t):
    """under the film before the narration starts: a question that holds the viewer"""
    if t > 2.05: return
    a = clamp(t / 0.25) * clamp((2.05 - t) / 0.2); f = mont(54 * S); y = BAND_BOT + 130 * S
    s1, s2 = 'HÄTTEST DU', 'DAS GESCHAFFT?'
    def d(dr):
        dy = 20 * S * (1 - eout(t / 0.35))
        dr.text((W / 2, y - 34 * S + dy), s1, font=f, fill=CREAM + (int(255 * a),), anchor='mm')
        dr.text((W / 2, y + 34 * S + dy), s2, font=mont(62 * S), fill=YEL + (int(255 * a),), anchor='mm')
    shadowed(can, d)
@__import__('functools').lru_cache(None)
def backing():
    a = np.zeros((H, W), np.float32); yy = np.arange(H)[:, None]
    top = np.clip(1 - np.abs(yy - 400 * S) / (210 * S), 0, 1) ** 0.8 * 0.55
    bot = np.clip(1 - np.abs(yy - (BAND_BOT + 130 * S)) / (150 * S), 0, 1) ** 0.8 * 0.6
    a = np.broadcast_to(np.maximum(top, bot), (H, W)).copy()
    L = Image.new('RGBA', (W, H), (8, 8, 10, 0)); L.putalpha(Image.fromarray((a * 255).astype(np.uint8))); return L
def overlay(t):
    can = backing().copy(); title(can, t); subs(can, t); return can   # hook question removed (Boran)
if __name__ == '__main__':
    if sys.argv[1] == 'p':
        ts = [float(x) for x in sys.argv[2:]]; P = Image.new('RGB', (len(ts) * 360, 640))
        for i, t in enumerate(ts):
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', SRC, '-frames:v', '1', T + 'pf.png'])
            im = Image.open(T + 'pf.png').convert('RGBA'); im.alpha_composite(overlay(t))
            d = ImageDraw.Draw(im); d.rectangle((930 * S, 680 * S, W, 1580 * S), outline=(0, 255, 255), width=6); d.line((0, 1580 * S, W, 1580 * S), fill=(0, 255, 255), width=6)
            P.paste(im.convert('RGB').resize((360, 640)), (i * 360, 0))
        P.save(T + sys.argv[0].split('/')[-1] + '.jpg'); sys.exit()
    N = int(round(DUR * FPS)); last = None; lst = []; cnt = 0
    for n in range(N):
        im = overlay(n / FPS); h = hashlib.md5(im.tobytes()).hexdigest()
        if h != last:
            p = OUTD + '%05d.png' % n; im.save(p, compress_level=1); lst.append([p, 1]); last = h; cnt += 1
        else: lst[-1][1] += 1
    with open(OUTD + 'list.txt', 'w') as fh:
        for p, k in lst: fh.write("file '%s'\nduration %.6f\n" % (p, k / FPS))
        fh.write("file '%s'\n" % lst[-1][0])
    print('unique', cnt)
