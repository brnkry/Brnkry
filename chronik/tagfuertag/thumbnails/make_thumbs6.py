# Thumbnail v6, Folge 1: Hitler (LOC cph.3a49682) links gegen Marschall Edward Rydz-Śmigły
# (LOC Harris & Ewing, hec 27123, "No known restrictions") rechts; Titel "WAS GESCHAH AM ERSTEN TAG?".
# python3 make_thumbs6.py SRC_DIR OUT_DIR   (SRC_DIR: hitler_rede.jpg, rydz_full.jpg, quarterback.otf)
import sys
src = open(__file__.replace('make_thumbs6', 'make_thumbs4')).read().split("\nb2('Woche1_Angriff_auf_Polen'")[0]
for a, b in [("(SX - 60, 1000)", "(SX - GL, 1000)"), ("xa = SX + 165", "xa = SX + GR"),
             ("[760, 860], 260, tr)", "MAXW, 320, tr)"), ("+ (len(t2) - 1) * tr + 40", "+ (len(t2) - 1) * tr + WG")]:
    assert a in src, a; src = src.replace(a, b)
__file__ = __file__.replace('make_thumbs6', 'make_thumbs4')
exec(src)

RC = (600, 540, 3430, 4500)          # Innenbild ohne Passepartout
RS, FACE_X, SCALP_Y = 0.36, 1450, 315  # Gesicht rechts, Scheitel unter der Serienkennung
def tank(w):
    im = Image.open(SRC + 'rydz_full.jpg').convert('L').crop(RC)
    im = im.resize((int(im.width * RS), int(im.height * RS)), Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.22); im = im.filter(ImageFilter.UnsharpMask(2, 60, 2))
    can = Image.new('L', (w, H), BG[0])
    px = FACE_X - (W - w) - int((1920 - RC[0]) * RS); py = SCALP_Y - int((810 - RC[1]) * RS)
    can.paste(im, (px, py))
    a = np.asarray(can).astype(np.float32)
    ys = np.arange(H)[:, None]; xs = np.arange(w)[None, :]
    dark = np.clip((ys - py - 10) / 300, 0, 1) ** 0.8          # Vorhang oben abdunkeln (Serienkennung)
    dark = dark * (0.6 + 0.4 * np.clip(1 - (xs - w * 0.78) / (w * 0.22), 0, 1))   # rechter Rand dunkler
    a = a * dark + BG[0] * (1 - dark)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGB')
TW, TY = 1028, 0
GL, GR, MAXW, WG = 46, 150, [790, 880], 30
TITLES['de'] = ('WAS GESCHAH', 'AM ERSTEN', 'TAG?')
b2('Woche1_Hitler_Rydz_Was_geschah', week=1, lang='de', tr=-3)
