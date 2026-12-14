# Thumbnail v5, Folge 1: gleiches Bild wie v4, Titel als Frage "WAS GESCHAH AM ERSTEN TAG?".
# Größere Schrift, engere Laufweite, Text näher am Streifen.
# python3 make_thumbs5.py SRC_DIR OUT_DIR
import sys
src = open(__file__.replace('make_thumbs5', 'make_thumbs4')).read().split("\nb2('Woche1_Angriff_auf_Polen'")[0]
for a, b in [("(SX - 60, 1000)", "(SX - GL, 1000)"), ("xa = SX + 165", "xa = SX + GR"),
             ("[760, 860], 260, tr)", "MAXW, 320, tr)"), ("+ (len(t2) - 1) * tr + 40", "+ (len(t2) - 1) * tr + WG")]:
    assert a in src, a; src = src.replace(a, b)
__file__ = __file__.replace('make_thumbs5', 'make_thumbs4')  # v4 liest v3 relativ dazu
exec(src)
GL, GR, MAXW, WG = 22, 112, [810, 960], 30
TITLES['de'] = ('WAS GESCHAH', 'AM ERSTEN', 'TAG?')
b2('Woche1_Was_geschah_am_ersten_Tag', week=1, lang='de', tr=-3)
