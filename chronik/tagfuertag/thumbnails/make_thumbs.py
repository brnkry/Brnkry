# Thumbnails "Der Zweite Weltkrieg Tag für Tag", Folge 1 (1. bis 7. September 1939), drei Varianten, 1920x1080.
# python3 make_thumbs.py SRC_DIR OUT_DIR
# SRC_DIR: map.jpg (Kartenbild aus dem Video, Tag 1 mit Pfeilen, ohne Fahnen), border.png (Schlagbaum-Szene),
#          shipfire2.jpg (Schleswig-Holstein feuert), quarterback.otf
import sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
SRC, OUT = sys.argv[1] + '/', sys.argv[2] + '/'
ANTON = '/home/user/Brnkry/chronik/fonts/Anton.ttf'
W, H = 1920, 1080
YEL, RED, WHITE, DARK, PRED = (244, 199, 15), (196, 32, 38), (245, 245, 240), (12, 14, 18), (168, 58, 70)
def anton(s): return ImageFont.truetype(ANTON, s)
def qb(s): return ImageFont.truetype(SRC + 'quarterback.otf', s)

def cover(im, w, h, cx=0.5, cy=0.5, zoom=1.0):
    s = max(w / im.width, h / im.height) * zoom; iw, ih = int(im.width * s), int(im.height * s)
    im = im.resize((iw, ih), Image.LANCZOS); x = int((iw - w) * cx); y = int((ih - h) * cy)
    return im.crop((x, y, x + w, y + h))
def text(can, xy, s, font, fill, anchor='mm', stroke=0, shadow=True):
    if shadow:
        S = Image.new('RGBA', can.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(S)
        ds.text((xy[0] + 6, xy[1] + 10), s, font=font, fill=(0, 0, 0, 235), anchor=anchor, stroke_width=stroke + 7, stroke_fill=(0, 0, 0, 235))
        can.alpha_composite(S.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(can); d.text(xy, s, font=font, fill=fill + (255,), anchor=anchor, stroke_width=stroke, stroke_fill=(10, 10, 10, 255))
    return d.textbbox(xy, s, font=font, anchor=anchor)
def plate(can, xy, s, font, bg, fg, pad=(30, 14), anchor='mm'):
    d = ImageDraw.Draw(can); b = d.textbbox(xy, s, font=font, anchor=anchor)
    box = (b[0] - pad[0], b[1] - pad[1], b[2] + pad[0], b[3] + pad[1])
    sh = Image.new('RGBA', can.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((box[0] + 8, box[1] + 12, box[2] + 8, box[3] + 12), fill=(0, 0, 0, 190))
    can.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12))); d = ImageDraw.Draw(can)
    d.rectangle(box, fill=bg); d.text(xy, s, font=font, fill=fg, anchor=anchor); return box
def badge(can, x, y, h=96):
    """CDM-Logo: weißes C, DM auf gelber Platte, rote Linie (Kanalzeichen)"""
    f = anton(int(h * 0.82)); d = ImageDraw.Draw(can)
    wc = d.textlength('C', font=f); gap, pad = h * 0.07, h * 0.06
    cy = y + h * 0.48; xd = x + wc + gap + pad
    b = d.textbbox((xd, cy), 'DM', font=f, anchor='lm')
    sh = Image.new('RGBA', can.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    ds.rounded_rectangle((x - h * 0.22, y - h * 0.16, b[2] + pad + h * 0.22, y + h * 1.12), h * 0.12, fill=(8, 9, 11, 170))
    can.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6))); d = ImageDraw.Draw(can)
    d.text((x, cy), 'C', font=f, fill=WHITE, anchor='lm')
    d.rectangle((b[0] - pad, b[1] - h * 0.06, b[2] + pad, b[3] + h * 0.05), fill=YEL)
    d.text((xd, cy), 'DM', font=f, fill=DARK, anchor='lm')
    d.rectangle((b[0] - pad, b[3] + h * 0.12, b[0] + h * 0.42, b[3] + h * 0.16), fill=RED)
def hgrad(can, x0, x1, a0, a1):
    L = Image.new('RGBA', can.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for x in range(min(x0, x1), max(x0, x1)):
        u = (x - x0) / (x1 - x0); d.line((x, 0, x, H), fill=(6, 7, 9, int(a0 + (a1 - a0) * u)))
    can.alpha_composite(L)
def vgrad(can, y0, y1, a0, a1):
    L = Image.new('RGBA', can.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for y in range(min(y0, y1), max(y0, y1)):
        u = (y - y0) / (y1 - y0); d.line((0, y, W, y), fill=(6, 7, 9, int(a0 + (a1 - a0) * u)))
    can.alpha_composite(L)
def vignette(can, k=150):
    L = Image.new('L', (W // 4, H // 4), 0); d = ImageDraw.Draw(L); d.ellipse((-W // 10, -H // 8, W // 4 + W // 10, H // 4 + H // 8), fill=255)
    m = ImageOps.invert(L.filter(ImageFilter.GaussianBlur(40))).resize((W, H)); V = Image.new('RGBA', (W, H), (0, 0, 0, 0)); V.putalpha(m.point(lambda v: int(v * k / 255))); can.alpha_composite(V)
def archive(im, w, h, cx=0.5, cy=0.5, zoom=1.0):
    """altes SW-Filmbild: hochskaliert, leicht geschärft, Kontrast, Korn"""
    g = cover(ImageOps.grayscale(im), w, h, cx, cy, zoom)
    g = g.filter(ImageFilter.UnsharpMask(3, 80, 2)); g = ImageEnhance.Contrast(g).enhance(1.25)
    import random; random.seed(3)
    n = Image.effect_noise((w // 2, h // 2), 18).resize((w, h)); g = Image.blend(g, n, 0.06)
    return Image.merge('RGB', (g, g, g.point(lambda v: int(v * 0.97)))).convert('RGBA')
def save(can, name):
    can.convert('RGB').save(OUT + name + '.jpg', quality=92)
    can.convert('RGB').resize((1280, 720), Image.LANCZOS).save(OUT + name + '_1280.jpg', quality=90); print(name)

# A: Karte (Format "jeden Tag"/Karte, stärkster Klickbringer im Thema)
def thumb_a():
    m = Image.open(SRC + 'map.jpg').convert('RGB').crop((300, 120, 1620, 862))
    can = ImageEnhance.Contrast(m.resize((W, H), Image.LANCZOS)).enhance(1.12).convert('RGBA')
    hgrad(can, 0, 900, 225, 0)
    text(can, (90, 250), '1. SEPTEMBER', qb(150), WHITE, anchor='lm')
    text(can, (90, 420), '1939', qb(190), WHITE, anchor='lm')
    plate(can, (120, 600), 'DIE ERSTEN 7 TAGE', anton(96), PRED, WHITE, anchor='lm')
    text(can, (96, 760), 'TAG FÜR TAG AUF DER KARTE', anton(56), (210, 214, 220), anchor='lm')
    badge(can, 1690, 60); vignette(can, 110); save(can, 'Woche1_A_Karte')

# B: Archivbild + großes Datum (SPIEGEL/Real Time History Muster) mit kleiner Karte
def thumb_b():
    can = archive(Image.open(SRC + 'wielun.jpg'), W, H, 0.5, 0.45, 1.0)
    vgrad(can, 520, H, 0, 240); vgrad(can, 0, 260, 120, 0)
    text(can, (W / 2, 800), '1. SEPTEMBER 1939', qb(150), WHITE)
    plate(can, (W / 2, 955), 'DIE ERSTE WOCHE DES KRIEGES', anton(78), PRED, WHITE)
    mp = Image.open(SRC + 'map.jpg').convert('RGB').crop((560, 170, 1460, 800)).resize((560, 392), Image.LANCZOS)
    fr = Image.new('RGBA', (580, 412), (240, 240, 236, 255)); fr.paste(mp, (10, 10))
    fr = fr.rotate(-3, expand=True, resample=Image.BICUBIC)
    sh = Image.new('RGBA', can.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 170), (1290, 80), fr.getchannel('A')); can.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    can.alpha_composite(fr, (1280, 60))
    badge(can, 70, 60); vignette(can, 120); save(can, 'Woche1_B_Archiv')

# C: Kontrast 12 Stunden / 7 Tage (Westerplatte), Neugier-Muster
def thumb_c():
    can = archive(Image.open(SRC + 'shipfire2.jpg'), W, H, 0.62, 0.45, 1.08)
    hgrad(can, 0, 1150, 230, 0); vgrad(can, 700, H, 0, 150)
    b = text(can, (100, 250), '12 STUNDEN', anton(150), WHITE, anchor='lm')
    d = ImageDraw.Draw(can); yl = (b[1] + b[3]) / 2 + 6
    d.line((b[0] - 18, yl + 18, b[2] + 18, yl - 18), fill=(0, 0, 0), width=34); d.line((b[0] - 18, yl + 18, b[2] + 18, yl - 18), fill=RED, width=22)
    text(can, (95, 540), '7 TAGE', anton(300), WHITE, anchor='lm')
    plate(can, (110, 800), 'WESTERPLATTE 1939', anton(84), PRED, WHITE, anchor='lm')
    text(can, (106, 935), 'DIE ERSTE WOCHE DES ZWEITEN WELTKRIEGS', anton(48), (210, 214, 220), anchor='lm')
    badge(can, 1690, 60); vignette(can, 120); save(can, 'Woche1_C_Westerplatte')

thumb_a(); thumb_b(); thumb_c()
