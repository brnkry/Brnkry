# Thumbnail v7, Folge 1: Borans kolorierte Fotos, Hitler links gegen Rydz-Śmigły rechts, freigestellt (cutout.py).
# python3 make_thumbs7.py SRC_DIR OUT_DIR   (SRC_DIR: hitler_cut.png, rydz_cut.png, hitler_rede.jpg, quarterback.otf)
import sys
src = open(__file__.replace('make_thumbs7', 'make_thumbs4')).read().split("\nb2('Woche1_Angriff_auf_Polen'")[0]
for a, b in [("(SX - 60, 1000)", "(SX - GL, 1000)"), ("xa = SX + 165", "xa = SX + GR"),
             ("[760, 860], 260, tr)", "MAXW, 320, tr)"), ("+ (len(t2) - 1) * tr + 40", "+ (len(t2) - 1) * tr + WG"),
             ("series_tag(can, tag_lines(lang, week), W - 60)", "series_tag(can, tag_lines(lang, week), W - 60, y0=78, step=80, maxw=600)")]:
    assert a in src, a; src = src.replace(a, b)
__file__ = __file__.replace('make_thumbs7', 'make_thumbs4')
exec(src)

def on_bg(path, s, size, at, fade_left=0):
    """freigestelltes Foto skaliert auf dunklen Grund setzen; fade_left: harte Bildkante links weich ausblenden"""
    im = Image.open(SRC + path).convert('RGBA'); im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.06)
    if fade_left:
        a = np.asarray(im.getchannel('A')).astype(np.float32)
        a *= np.clip(np.arange(im.width) / fade_left, 0, 1)[None, :] ** 1.5
        im.putalpha(Image.fromarray(a.astype(np.uint8)))
    can = Image.new('RGBA', size, BG + (255,)); can.alpha_composite(im, at); return can.convert('RGB')
# Hitler: Nase bei x ~750, ganze Höhe
HS = 1080 / 1728
P = on_bg('hitler_cut.png', HS, (int(2304 * HS), 1080), (-70, 0))
# Rydz: Gesicht bei x ~1480, Mützenoberkante unter der Serienkennung
RS, FX, CAPY = 0.60, 1490, 250
def tank(w):
    px = FX - (W - w) - int(749 * RS); py = CAPY - int(12 * RS)
    return on_bg('rydz_cut.png', RS, (w, H), (px, py), fade_left=180)
TW, TY = 1100, 0
GL, GR, MAXW, WG = 46, 150, [790, 880], 30
TITLES['de'] = ('WAS GESCHAH', 'AM ERSTEN', 'TAG?')
b2('Woche1_Farbe_Hitler_Rydz', week=1, lang='de', tr=-3)
