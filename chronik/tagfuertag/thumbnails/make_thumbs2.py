# Thumbnails v2 "Der Zweite Weltkrieg Tag für Tag", Folge 1: eine Person groß, eine Flagge, ein Datum (Serienvorlage).
# python3 make_thumbs2.py SRC_DIR OUT_DIR
# SRC_DIR: map.jpg, quarterback.otf, hitler.png, chamberlain.png (freigestellt), pl.png, uk.png
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
SRC, OUT = sys.argv[1] + '/', sys.argv[2] + '/'
ANTON = '/home/user/Brnkry/chronik/fonts/Anton.ttf'
W, H = 1920, 1080
YEL, RED, WHITE, DARK = (244, 199, 15), (200, 30, 40), (246, 246, 242), (12, 14, 18)
def anton(s): return ImageFont.truetype(ANTON, s)
def qb(s): return ImageFont.truetype(SRC + 'quarterback.otf', s)

def shadowed(can, L, off=(10, 14), blur=16, a=200):
    sh = Image.new('RGBA', can.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, a), (0, 0), L.getchannel('A'))
    can.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)), off); can.alpha_composite(L)
def text(can, xy, s, font, fill, anchor='lm', stroke=0):
    L = Image.new('RGBA', can.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.text(xy, s, font=font, fill=fill + (255,), anchor=anchor, stroke_width=stroke, stroke_fill=(8, 8, 10, 255))
    shadowed(can, L, (6, 10), 14, 230); return ImageDraw.Draw(can).textbbox(xy, s, font=font, anchor=anchor)
def plate(can, xy, s, font, bg, fg, pad=(28, 12), anchor='lm', rot=0):
    L = Image.new('RGBA', can.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); b = d.textbbox(xy, s, font=font, anchor=anchor)
    d.rectangle((b[0] - pad[0], b[1] - pad[1], b[2] + pad[0], b[3] + pad[1]), fill=bg + (255,)); d.text(xy, s, font=font, fill=fg + (255,), anchor=anchor)
    if rot: L = L.rotate(rot, center=xy, resample=Image.BICUBIC)
    shadowed(can, L, (8, 12), 12, 190)
def badge(can, x, y, h=84):
    f = anton(int(h * 0.82)); d = ImageDraw.Draw(can)
    wc = d.textlength('C', font=f); gap, pad = h * 0.07, h * 0.06; cy = y + h * 0.48; xd = x + wc + gap + pad
    b = d.textbbox((xd, cy), 'DM', font=f, anchor='lm')
    sh = Image.new('RGBA', can.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x - h * 0.22, y - h * 0.16, b[2] + pad + h * 0.22, y + h * 1.12), h * 0.12, fill=(8, 9, 11, 170))
    can.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6))); d = ImageDraw.Draw(can)
    d.text((x, cy), 'C', font=f, fill=WHITE, anchor='lm')
    d.rectangle((b[0] - pad, b[1] - h * 0.06, b[2] + pad, b[3] + h * 0.05), fill=YEL); d.text((xd, cy), 'DM', font=f, fill=DARK, anchor='lm')
    d.rectangle((b[0] - pad, b[3] + h * 0.12, b[0] + h * 0.42, b[3] + h * 0.16), fill=RED)

def background(tint=0.35):
    """Karte aus dem Video, entsättigt und dunkel, Polen bleibt rötlich"""
    m = Image.open(SRC + 'map.jpg').convert('RGB').crop((240, 150, 1380, 791)).resize((W, H), Image.LANCZOS)
    m = ImageEnhance.Color(m).enhance(0.75); m = ImageEnhance.Brightness(m).enhance(0.62)
    return m.convert('RGBA')
def wave_flag(fl, w, h, amp=0.05, waves=1.3):
    """Flagge mit Wellen: vertikale Verschiebung + Licht/Schatten"""
    a = np.asarray(fl.convert('RGB').resize((w, h), Image.LANCZOS)).astype(np.float32)
    A = int(h * amp); out = np.zeros((h + 2 * A, w, 4), np.float32)
    for x in range(w):
        ph = 2 * math.pi * waves * x / w; off = A + A * math.sin(ph) * (0.3 + 0.7 * x / w)
        sh = 1.0 + 0.22 * math.cos(ph) * (0.3 + 0.7 * x / w)
        y0 = int(round(off)); out[y0:y0 + h, x, :3] = np.clip(a[:, x] * sh, 0, 255); out[y0:y0 + h, x, 3] = 255
    return Image.fromarray(out.astype(np.uint8), 'RGBA')
def person(name, hgt, bw=True, contrast=1.15):
    p = Image.open(SRC + name).convert('RGBA'); s = hgt / p.height; p = p.resize((int(p.width * s), hgt), Image.LANCZOS)
    rgb = p.convert('RGB')
    if bw: rgb = ImageOps.grayscale(rgb).convert('RGB')
    rgb = ImageEnhance.Contrast(rgb).enhance(contrast); rgb = ImageEnhance.Sharpness(rgb).enhance(1.3)
    out = rgb.convert('RGBA'); out.putalpha(p.getchannel('A')); return out
def rim(can, P, xy, col=(255, 255, 255), a=120):
    """weiße Kontur um die Person (trennt sie vom Hintergrund)"""
    A = P.getchannel('A').filter(ImageFilter.MaxFilter(13)); L = Image.new('RGBA', can.size, (0, 0, 0, 0))
    g = Image.new('RGBA', P.size, col + (0,)); g.putalpha(A.point(lambda v: int(v * a / 255))); L.alpha_composite(g, xy)
    can.alpha_composite(L.filter(ImageFilter.GaussianBlur(2)))
def diag_band(can, col, x0, x1, a=255):
    L = Image.new('RGBA', can.size, (0, 0, 0, 0)); ImageDraw.Draw(L).polygon([(x0, H), (x0 + 520, 0), (x1 + 520, 0), (x1, H)], fill=col + (a,)); can.alpha_composite(L)
def vign(can, k=150):
    L = Image.new('L', (W // 4, H // 4), 0); ImageDraw.Draw(L).ellipse((-W // 10, -H // 8, W // 4 + W // 10, H // 4 + H // 8), fill=255)
    m = ImageOps.invert(L.filter(ImageFilter.GaussianBlur(40))).resize((W, H)); V = Image.new('RGBA', (W, H), (0, 0, 0, 0)); V.putalpha(m.point(lambda v: int(v * k / 255))); can.alpha_composite(V)
def date_banner(can, s, y=70):
    f = qb(86); d = ImageDraw.Draw(can); w = d.textlength(s, font=f)
    L = Image.new('RGBA', can.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
    dl.polygon([(0, y - 8), (w + 120, y - 8), (w + 80, y + 112), (0, y + 112)], fill=(10, 11, 14, 255))
    dl.rectangle((0, y + 112, w + 80, y + 122), fill=RED + (255,))
    dl.text((50, y + 52), s, font=f, fill=WHITE + (255,), anchor='lm'); shadowed(can, L, (8, 12), 12, 200)
def save(can, name):
    can.convert('RGB').save(OUT + name + '.jpg', quality=92)
    can.convert('RGB').resize((1280, 720), Image.LANCZOS).save(OUT + name + '_1280.jpg', quality=90); print(name)

PL = Image.open(SRC + 'pl.png'); UK = Image.open(SRC + 'uk.png')

# A ★: Hitler groß rechts, polnische Flagge links, "ÜBERFALL AUF POLEN"
def a():
    can = background(); diag_band(can, RED, 1060, 1900, 235)
    G = Image.new('RGBA', can.size, (0, 0, 0, 0)); dg = ImageDraw.Draw(G)
    for x in range(0, 1000): dg.line((x, 0, x, H), fill=(6, 7, 9, int(150 * (1 - x / 1000))))
    can.alpha_composite(G)
    f = wave_flag(PL, 640, 400).rotate(6, expand=True, resample=Image.BICUBIC); shadowed(can, Image.new('RGBA', can.size, (0, 0, 0, 0)), (0, 0))
    L = Image.new('RGBA', can.size, (0, 0, 0, 0)); L.alpha_composite(f, (70, 250)); shadowed(can, L, (12, 18), 18, 200)
    P = person('hitler.png', 1150); xy = (W - P.width + 150, H - P.height + 120); rim(can, P, xy); can.alpha_composite(P, xy)
    vign(can, 110); date_banner(can, '1. SEPTEMBER 1939')
    text(can, (70, 790), 'ÜBERFALL', anton(150), WHITE)
    plate(can, (100, 950), 'AUF POLEN', anton(130), RED, WHITE, pad=(30, 8))
    badge(can, 1720, 50); save(can, 'Woche1_A_Hitler_Polen')

# B: Hitler gegen Chamberlain, Polen dazwischen, "KRIEG"
def b():
    can = background(); diag_band(can, RED, 560, 1040, 235)
    f = wave_flag(PL, 420, 262, waves=1.0).rotate(-4, expand=True, resample=Image.BICUBIC)
    L = Image.new('RGBA', can.size, (0, 0, 0, 0)); L.alpha_composite(f, (700, 280)); shadowed(can, L, (10, 14), 16, 200)
    C = person('chamberlain.png', 900); xy2 = (-40, H - C.height + 40); rim(can, C, xy2); can.alpha_composite(C, xy2)
    P = person('hitler.png', 1000); xy = (W - P.width + 170, H - P.height + 90); rim(can, P, xy); can.alpha_composite(P, xy)
    vign(can, 110); date_banner(can, '3. SEPTEMBER 1939')
    text(can, (W / 2 - 10, 760), 'KRIEG', anton(250), WHITE, anchor='mm')
    plate(can, (W / 2 - 10, 950), 'DIE ERSTE WOCHE', anton(84), DARK, WHITE, anchor='mm')
    badge(can, 1720, 50); save(can, 'Woche1_B_Hitler_Chamberlain')

# C: Serienlook ohne viel Text: Hitler, Karte mit Pfeilen, Flagge, "WOCHE 1"
def c():
    can = Image.open(SRC + 'map.jpg').convert('RGB').crop((330, 150, 1370, 735)).resize((W, H), Image.LANCZOS)
    can = ImageEnhance.Brightness(can).enhance(0.9).convert('RGBA')
    L = Image.new('RGBA', can.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for x in range(1000, W): d.line((x, 0, x, H), fill=(6, 7, 9, int(190 * ((x - 1000) / 920) ** 1.2)))
    can.alpha_composite(L)
    P = person('hitler.png', 980); xy = (W - P.width + 230, H - P.height + 110); rim(can, P, xy); can.alpha_composite(P, xy)
    vign(can, 120); date_banner(can, '1. SEPTEMBER 1939')
    plate(can, (90, 920), 'WOCHE 1', anton(120), RED, WHITE, pad=(34, 8), anchor='lm', rot=0)
    badge(can, 1720, 50); save(can, 'Woche1_C_Karte_Hitler')

a(); b(); c()
