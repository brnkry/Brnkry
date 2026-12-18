# Zeitachse Woche 2 (Tag 8 bis 14). Stimmen: assets/audio_w2/*.mp3 (Jon - Catalyst), Wortzeiten: *.words.json (faster-whisper small)
# Aufbau wie Woche 1: Zitat (Schreibmaschine, ohne Stimme) -> Globus -> Intro -> Globus mit Titel (WOCHE 2) -> Tag 8 ... Tag 14 -> Schluss
import json, os
_d = os.path.dirname(os.path.abspath(__file__))
def words(name): return json.load(open(f'{_d}/{name}.words.json'))
# ---- Zitat (Molotow, 9.9.1939)
QUOTE = ['„ICH HABE IHRE MITTEILUNG ÜBER DEN EINZUG', 'DER DEUTSCHEN TRUPPEN IN WARSCHAU ERHALTEN.', 'BITTE ÜBERMITTELN SIE DER REGIERUNG',
         'DES DEUTSCHEN REICHES MEINE GLÜCKWÜNSCHE UND GRÜSSE.“']
QATTR = ['WJATSCHESLAW MOLOTOW AN DEN DEUTSCHEN BOTSCHAFTER', 'MOSKAU, 9. SEPTEMBER 1939']
Q_T0, Q_T1, Q_LINE = 0.35, 7.0, 0.22
def quote_times():
    n = sum(len(l) for l in QUOTE); dt = (Q_T1 - Q_T0 - Q_LINE*(len(QUOTE)-1))/n
    out = []; t = Q_T0
    for li, l in enumerate(QUOTE):
        for ci in range(len(l)): out.append((li, ci, t)); t += dt
        t += Q_LINE
    return out
# ---- Intro (erste Datei bis 29.75 s), danach Tag 8 in derselben Datei
OFF = 9.5                         # Stimme beginnt (Globus dreht sich schon)
SPLIT8 = 29.75                    # Stille nach „... vor Warschau.“
def N(v): return OFF + v          # Intro-Zeit -> Video
P0 = N(29.45)                     # Ende „Warschau.“: Karte fährt zum Globus, Titel
SEG1, SEG2, SEG3 = 3.4, 2.0, 3.2
TITLE0, TITLE1 = P0 + 2.0, P0 + SEG1 + SEG2 + 0.6
TAG8_0 = P0 + SEG1 + SEG2 + SEG3 + 0.3
def T8(v): return TAG8_0 + (v - SPLIT8)  # v = Zeit in w2_intro_tag08.mp3 (ab SPLIT8)
LEN = {'tag08': 99.71, 'tag09': 69.49, 'tag10': 63.32, 'tag11': 32.37, 'tag12': 55.17, 'tag13': 48.77, 'tag14': 67.00}
DG = 3.4                          # Tagestafel
DAYS = [(9, 'SAMSTAG'), (10, 'SONNTAG'), (11, 'MONTAG'), (12, 'DIENSTAG'), (13, 'MITTWOCH'), (14, 'DONNERSTAG')]
DAY0 = {8: TAG8_0}
t = T8(LEN['tag08']) + 0.3
DAYCARDS = []                     # (Beginn Tafel, Tag, Wochentag)
for d, wd in DAYS:
    DAYCARDS.append((t, d, wd)); DAY0[d] = t + DG; t = DAY0[d] + LEN[f'tag{d:02d}'] + 0.3
def TD(d, v): return DAY0[d] + v  # Tag d, Zeit v in w2_tagDD.mp3
VEND = TD(14, LEN['tag14'])
END0 = VEND + 0.4; ENDZ = END0 + 0.8; ENDG = ENDZ + 3.2; ENDS = ENDG + 0.6; DUR = ENDS + 2.4
DATES = [(9.3, 7, 'SEPTEMBER', 'DONNERSTAG'), (TAG8_0 - 2.6, 8, 'SEPTEMBER', 'FREITAG')] + [(g + 0.5, d, 'SEPTEMBER', wd) for g, d, wd in DAYCARDS]
if __name__ == '__main__':
    print(f'Titel {TITLE0:.1f}  Tag 8 {TAG8_0:.1f}')
    for g, d, wd in DAYCARDS: print(f'Tafel Tag {d} {g:.1f}')
    print(f'Ende Stimme {VEND:.1f}  Dauer {DUR:.1f} s = {int(DUR//60)}:{DUR%60:04.1f}')
