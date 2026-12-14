# Thumbnail v5, Folge 1: gleiches Bild wie v4, Titel als Frage statt "Angriff auf Polen".
# python3 make_thumbs5.py SRC_DIR OUT_DIR
import sys
src = open(__file__.replace('make_thumbs5', 'make_thumbs4')).read().split("\nb2('Woche1_Angriff_auf_Polen'")[0]
__file__ = __file__.replace('make_thumbs5', 'make_thumbs4')  # v4 liest v3 relativ dazu
exec(src)
VAR = {'Woche1_Frage_A_Was_geschah': ('WAS GESCHAH', 'AM ERSTEN', 'TAG?'),
       'Woche1_Frage_B_So_begann': ('SO BEGANN', 'DER', 'KRIEG'),
       'Woche1_Frage_C_Erster_Tag': ('DER ERSTE', 'TAG DES', 'KRIEGES')}
for name, t in VAR.items():
    TITLES['de'] = t
    b2(name, week=1, lang='de')
