# Panther (long 16:9, German): engine from Oppeln/Ehrler, three narration parts, archive films in HD, animations over moving film
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
Image.MAX_IMAGE_PIXELS = None
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anim
E = '/tmp/claude-0/-home-user-Brnkry/20fcd4ae-a45e-586b-9e5a-d5e860e017bc/scratchpad/panther/'
U = '/tmp/claude-0/-home-user-Brnkry/20fcd4ae-a45e-586b-9e5a-d5e860e017bc/scratchpad/urs/'
OUT = E + 'build/'; os.makedirs(OUT + 'shots', exist_ok=True)
W, H, FPS, XF = 1920, 1080, 30, 1.0
LS = '/usr/share/fonts/truetype/liberation/'
def run(c): subprocess.run(c, check=True)
def ease(u): u = min(max(u, 0), 1); return u * u * (3 - 2 * u)
def norm(w): return re.sub(r'[^a-zäöüßåę0-9]', '', w.lower())
# narration: three parts with a short pause between them. PANTHER_LANG=en builds the English version on the same edit:
# every cue is a German phrase; in English its time is carried over sentence by sentence (same position inside the matching sentence).
LANG = os.environ.get('PANTHER_LANG', 'de')
if LANG == 'en': OUT = E + 'build_en/'; os.makedirs(OUT + 'shots', exist_ok=True)
FINAL = E + ('Panther_Long_EN.mp4' if LANG == 'en' else 'Panther_lang.mp4')
PARTS = ('e1', 'e2', 'e3') if LANG == 'en' else ('p1', 'p2', 'p3')
GAP = 0.9; T1 = 0.6
def load(parts):
    off, offs, wd = T1, [], []
    for p in parts:
        w = json.load(open(E + p + '/words.json')); offs.append(off)
        wd += [(a, b + off, c + off) for a, b, c in w]; off = wd[-1][2] + GAP
    return wd, offs
WD_DE, OFFS_DE = load(('p1', 'p2', 'p3'))
WD, OFFS = load(PARTS) if LANG == 'en' else (WD_DE, OFFS_DE)
TOTAL = WD[-1][2] + 1.0
TOK = [norm(w[0]) for w in WD_DE]
def sent_ranges(wd):
    """sentence word ranges; a number or Roman numeral with a full stop (dates, 1961., IV., 2,304.) does not end a sentence"""
    out, s = [], 0
    for i, w in enumerate(wd):
        if w[0][-1] in '.:?!' and not re.fullmatch(r'([0-9][0-9,]*|[IVX]+)\.', w[0]): out.append((s, i + 1)); s = i + 1
    if s < len(wd): out.append((s, len(wd)))
    return out
def sent_ranges_from(lines, wd):
    out, s = [], 0
    for l in lines: n = len(l.split()); out.append((s, s + n)); s += n
    assert s == len(wd), (s, len(wd)); return out
SR_DE = sent_ranges(WD_DE)
SR = sent_ranges_from([l for l in open(os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/script_en_sentences.txt').read().split('\n') if l.strip()], WD) if LANG == 'en' else SR_DE
if LANG == 'en': assert len(SR_DE) == len(SR), (len(SR_DE), len(SR))
def K(ph):
    if isinstance(ph, (int, float)): return float(ph)
    p = [norm(x) for x in ph.split()]
    h = [k for k in range(len(TOK) - len(p) + 1) if TOK[k:k + len(p)] == p]
    assert len(h) == 1, (ph, len(h))
    i = h[0]
    if LANG != 'en': return WD_DE[i][1] - 0.15
    s = next(n for n, (a, b) in enumerate(SR_DE) if a <= i < b); a, b = SR_DE[s]; f = (i - a) / (b - a)
    a2, b2 = SR[s]; j = a2 + int(round(f * (b2 - a2))); j = min(j, b2 - 1)
    return WD[j][1] - 0.15
A = E + 'arch/'
VID = {  # key: (file, content box x, y, w, h (None = full frame), colour)
    'c15': (A + 'comp15.webm', (40, 70, 1760, 990), False), 'gd': (A + 'gd1944.mp4', (72, 110, 1132, 600), False),
    'w2': (A + 'w672.webm', (228, 8, 1466, 1064), False), 'w3': (A + 'w673.webm', (228, 8, 1466, 1064), False), 'w4': (A + 'w674.webm', (228, 8, 1466, 1064), False),
    'kb': (A + 'koeln_bates.mov', (220, 0, 1480, 1080), False), 'kd': (A + 'koeln_dvids.mp4', None, False),
    'bsk': (A + 'bsk.mp4', (190, 80, 995, 560), True), 'tk': (A + 'tigerk.mp4', (180, 90, 1640, 923), True), 'kf': (A + 'kf51.mp4', (240, 0, 1440, 810), True),
    'sr': (A + 'saumur_run.webm', None, True),
    'w5': (A + 'w725.webm', (228, 8, 1466, 1064), False)}      # DW 725 (27.7.1944): Panther demonstration                 # Saumur Panther running (Militracks 2019), colour 1080p
def vf_crop(key):
    src, cr, col = VID[key]
    if cr: x, y, w, h = cr; h2 = min(h, w * 9 / 16); w2 = h2 * 16 / 9; return f'crop={int(w2)}:{int(h2)}:{int(x + (w - w2) / 2)}:{int(y + (h - h2) / 2)},'
    return 'crop=iw:iw*9/16,'
IMG = E + 'img/'; CM = E + 'cm/'
IMGCY = {}
FIT = {39, 51, 52}                           # drawings: shown whole, never cropped, almost no zoom
IMGBOX = {62: (0.30, 0.0, 1.0, 0.80)}            # crop (fractions) to drop a museum watermark                                   # vertical centre for 4:3 photos cropped to 16:9 (0..1)
def load_img(src):
    if isinstance(src, int):
        im = Image.open(IMG + '%02d.jpg' % src).convert('RGB')
        if src in IMGBOX: w, h = im.size; b = IMGBOX[src]; im = im.crop((int(b[0] * w), int(b[1] * h), int(b[2] * w), int(b[3] * h)))
        return im
    return Image.open(CM + src).convert('RGB')
def frame_src(im, cy=0.5, fit=False):
    """16:9 canvas at 2x: landscape photos fill the frame, portraits sit on a blurred, darkened copy of themselves"""
    w, h = im.size; r = W / H
    if w / h >= 1.2 and not fit:
        cw, ch = (w, w / r) if w / h < r else (h * r, h); x0 = (w - cw) / 2; y0 = min(max(cy * h - ch / 2, 0), h - ch)
        return im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W * 2, H * 2), Image.LANCZOS)
    bg = im.resize((W * 2, int(h * W * 2 / w)), Image.LANCZOS); y0 = (bg.height - H * 2) // 2
    bg = bg.crop((0, y0, W * 2, y0 + H * 2)).filter(ImageFilter.GaussianBlur(40))
    bg = Image.blend(bg, Image.new('RGB', bg.size, (0, 0, 0)), 0.55)
    fg = im.resize((int(w * H * 2 / h), H * 2), Image.LANCZOS); bg.paste(fg, ((W * 2 - fg.width) // 2, 0)); return bg
def pipe(out):
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                             '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', out + '.part.mp4'], stdin=subprocess.PIPE)
def img_shot(src, d, out, zin):
    S = frame_src(load_img(src), IMGCY.get(src, 0.5), src in FIT); n = int(round(d * FPS)); p = pipe(out); zz = 1.025 if src in FIT else 1.08; z0, z1 = (1.0, zz) if zin else (zz, 1.0)
    for f in range(n):
        z = z0 + (z1 - z0) * ease(f / max(1, n - 1)) * 0.7 + (z1 - z0) * (f / max(1, n - 1)) * 0.3; a = 2 / z
        p.stdin.write(S.transform((W, H), Image.AFFINE, (a, 0, W - a * W / 2, 0, a, H - a * H / 2), resample=Image.BILINEAR).tobytes())
    p.stdin.close(); p.wait(); os.replace(out + '.part.mp4', out)
def vid_shot(key, ss, d, out):
    src, cr, col = VID[key]
    run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-i', src, '-t', f'{d:.3f}', '-vf',
         vf_crop(key) + f'scale={W}:{H}:flags=lanczos,fps={FPS},' + ('' if col else 'format=gray,') + 'format=yuv420p,setsar=1',
         '-an', '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', out + '.part.mp4'])
    os.replace(out + '.part.mp4', out)
def anim_shot(name, bg, ss, d, out, kw):
    anim.anim_shot(name, VID[bg][0], vf_crop(bg), ss, d, out, kw)

# ---------------- text ----------------
WEAK = {'der', 'die', 'das', 'den', 'dem', 'des', 'ein', 'eine', 'einen', 'einem', 'einer', 'eines', 'und', 'an', 'in', 'im', 'zu', 'zur', 'zum', 'von', 'vom', 'mit', 'auf', 'aus', 'bei', 'nach', 'vor', 'über', 'um', 'als', 'wie', 'es', 'er', 'sie', 'wurde', 'war'}
def chunks(WDL):
    def stop(w, prev=''): return w[-1] in '.:?!' and not (re.fullmatch(r'([0-9]+|[IVX]+)\.', w) and prev.lower() not in ('panzer',))
    ph, cur = [], []
    for i, w in enumerate(WDL):
        cur.append(w)
        nxt_gap = WDL[i + 1][1] - w[2] if i + 1 < len(WDL) else 9
        if stop(w[0], cur[-2][0] if len(cur) > 1 else '') or (w[0][-1] in ',;' and len(cur) >= 3) or nxt_gap > 0.8: ph.append(cur); cur = []
    if cur: ph.append(cur)
    out = []
    def split(c):
        txt = ' '.join(x[0] for x in c)
        if len(txt) <= 58 or len(c) < 4: out.append(c); return
        best, bk = 1e9, None
        for k in range(2, len(c) - 1):
            a = len(' '.join(x[0] for x in c[:k])); pen = abs(a - len(txt) / 2) + (40 if c[k - 1][0].lower() in WEAK else 0) + (40 if c[k][0][:1].isdigit() and c[k - 1][0][:1].isdigit() else 0)
            if pen < best: best, bk = pen, k
        split(c[:bk]); split(c[bk:])
    for c in ph: split(c)
    return [(c[0][1], c[-1][2], ' '.join(x[0] for x in c)) for c in out]
def ass(out):
    def ts(t): return '%d:%02d:%05.2f' % (t // 3600, t % 3600 // 60, t % 60)
    L = ['[Script Info]', 'ScriptType: v4.00+', f'PlayResX: {W}', f'PlayResY: {H}', '', '[V4+ Styles]',
         'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
         'Style: Sub,Liberation Serif,48,&H2070C3CD,&H000000FF,&H9E000000,&H9E000000,-1,0,0,0,100,100,0,0,3,7,0,2,60,60,72,1',
         '', '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
    cs = chunks(WD)
    for i, (a, b, t) in enumerate(cs):
        b2 = cs[i + 1][0] - 0.05 if i + 1 < len(cs) and cs[i + 1][0] - b < 0.7 else b + 0.45
        L.append(f'Dialogue: 0,{ts(a)},{ts(b2)},Sub,,0,0,0,,{{\\fad(380,150)}}{t}')
    open(out, 'w').write('\n'.join(L) + '\n')
def label_png(big, small, out):
    GOLD, CREAM = (214, 190, 120), (236, 226, 204)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fb = ImageFont.truetype(LS + 'LiberationSerif-Bold.ttf', 44); fs = ImageFont.truetype(LS + 'LiberationSerif-Italic.ttf', 30)
    x, y = 90, 90; bs = ' '.join(big); wb = max(d.textlength(bs, font=fb), d.textlength(small, font=fs))
    d.rectangle((x - 30, y - 24, x + wb + 30, y + 122), fill=(0, 0, 0, 80))
    d.line((x, y - 8, x + wb, y - 8), fill=GOLD + (255,), width=2); d.text((x, y), bs, font=fb, fill=CREAM + (255,))
    d.text((x, y + 60), small, font=fs, fill=GOLD + (255,)); d.line((x, y + 106, x + wb, y + 106), fill=GOLD + (255,), width=2)
    im.save(out)
