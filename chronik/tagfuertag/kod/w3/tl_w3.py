# Zeitachse Woche 3 (Tag 15 bis 21). Stimmen: assets/audio_w3/*.mp3 (Jon - Catalyst), Wortzeiten: *.words.json (faster-whisper small)
# Neuer Aufbau (format_neu.md): Zitat (Schreibmaschine) -> Stimme beginnt sofort -> Titel über dem Globus während der Serienzeile
# -> Tag 15 ... Tag 21, die Tageskarten werden gesprochen ("Tag 16. Samstag, ...") -> Schluss
import json, os
_d = os.path.dirname(os.path.abspath(__file__))
def words(name): return json.load(open(f'{_d}/{name}.words.json'))
# ---- Zitat (Note der Sowjetregierung, 17.9.1939)
QUOTE = ['„DER POLNISCHE STAAT UND SEINE REGIERUNG', 'HABEN FAKTISCH AUFGEHÖRT ZU EXISTIEREN.“']
QATTR = ['NOTE DER SOWJETREGIERUNG AN DEN POLNISCHEN BOTSCHAFTER', 'MOSKAU, 17. SEPTEMBER 1939']
Q_T0, Q_T1, Q_LINE = 0.35, 5.6, 0.25
QA0 = 5.75                        # Quelle blendet ein
QX0, QX1 = 7.2, 8.2               # Überblendung Zitat -> Globus
def quote_times():
    n = sum(len(l) for l in QUOTE); dt = (Q_T1 - Q_T0 - Q_LINE*(len(QUOTE)-1))/n
    out = []; t = Q_T0
    for li, l in enumerate(QUOTE):
        for ci in range(len(l)): out.append((li, ci, t)); t += dt
        t += Q_LINE
    return out
# ---- Intro: Stimme direkt nach dem Zitat
OFF = 7.3
def N(v): return OFF + v          # Zeit in w3_intro.mp3 -> Video
LEN = {'intro': 45.64, 'tag15': 52.35, 'tag16': 36.60, 'tag17': 69.41, 'tag18': 85.55, 'tag19': 61.96, 'tag20': 43.47, 'tag21': 81.16}
P0 = N(37.9)                      # „Wir sind in der dritten Woche ...“: Karte fährt zum Globus, Titel
TITLE0, TITLE1 = N(38.3), N(45.6) + 1.2
GAP_TITLE, GAP_DAY = 2.6, 1.2
DAY0 = {15: N(LEN['intro']) + GAP_TITLE}
WD = {15: 'FREITAG', 16: 'SAMSTAG', 17: 'SONNTAG', 18: 'MONTAG', 19: 'DIENSTAG', 20: 'MITTWOCH', 21: 'DONNERSTAG'}
for d in range(16, 22): DAY0[d] = DAY0[d-1] + LEN[f'tag{d-1}'] + GAP_DAY
def TD(d, v): return DAY0[d] + v  # Tag d, Zeit v in w3_tagDD.mp3
VEND = TD(21, LEN['tag21'])
END0 = VEND + 0.4; ENDZ = END0 + 0.8; ENDG = ENDZ + 3.2; ENDS = ENDG + 0.6; DUR = ENDS + 2.4
# Datum oben rechts: rollt zu Beginn jedes Tages (die Stimme nennt den Tag)
DATES = [(OFF + 0.2, 17, 'SEPTEMBER', 'SONNTAG')] \
        + [(DAY0[d] - 0.9, d, 'SEPTEMBER', WD[d]) for d in range(15, 22)] + [(VEND - 0.8, 22, 'SEPTEMBER', 'FREITAG')]
TRD, PEAK = 2.4, 1.15
def _ss(x, a, b):
    x = min(max((x-a)/(b-a), 0.0), 1.0); return x*x*(3-2*x)
def date_ticks():
    """(Zeit, Art) pro Ziffernschritt"""
    import numpy as np
    out = []
    for i in range(1, len(DATES)):
        t0 = DATES[i][0]; n = DATES[i][1] - DATES[i-1][1]
        if n <= 0: continue           # Rücksprung 17. -> 14. (nach dem Einstieg) ohne Ticken
        ts = np.linspace(t0, t0+TRD, 4000)
        pos = np.array([_ss((t-t0)/TRD, 0.22, 0.62)*n for t in ts])
        for k in range(1, n+1):
            tk = float(ts[np.argmax(pos >= k-0.25)])
            out.append((tk, 'tick' if (n <= 3 or k == n) else 'soft'))
    return out
# ---- Schreibmaschinen-Tafeln (Bild und Ton aus demselben Zeitplan)
TDT = 0.045
TCARDS = [
 dict(x=1400, a0=N(13.0), a1=N(23.3), head=['NOTE DER SOWJETREGIERUNG', 'MOSKAU, 17. SEPTEMBER 1939, 3 UHR'],
      typed=[('POLEN „GIBT ES NICHT MEHR“', N(16.6)), ('ROTE ARMEE SOLL DIE MENSCHEN', N(19.5)), ('IM OSTEN „SCHÜTZEN“', N(21.0))]),
 dict(a0=TD(18, 61.8), a1=TD(18, 77.9), head=['GEMEINSAME ERKLÄRUNG', 'BERLIN UND MOSKAU, 18. SEPTEMBER 1939'],
      typed=[('„RUHE UND ORDNUNG IN POLEN', TD(18, 67.0)), ('WIEDERHERSTELLEN“', TD(18, 68.6)), ('TEXT VON STALIN UMGESCHRIEBEN', TD(18, 74.2))]),
 dict(a0=TD(21, 12.3), a1=TD(21, 29.2), head=['SCHNELLBRIEF', 'BERLIN, 21. SEPTEMBER 1939'],
      typed=[('KONZENTRATION IN GRÖSSEREN STÄDTEN', TD(21, 15.6)), ('JUDENRÄTE IN JEDER GEMEINDE', TD(21, 22.0)), ('ENDZIEL: STRENG GEHEIM', TD(21, 25.8))]),
]
def tcard_times():
    out = []
    for c in TCARDS:
        for txt, t0 in c['typed']:
            for i, ch in enumerate(txt): out.append((t0 + i*TDT, ch))
    return out
# Hinweis (Holocaust-Abschnitt), oben links
WARN0, WARN1 = TD(21, 4.4), TD(21, 29.4)
if __name__ == '__main__':
    print(f'Titel {TITLE0:.1f}  Tag 15 {DAY0[15]:.1f}')
    for d in range(16, 22): print(f'Tag {d} {DAY0[d]:.1f}')
    print(f'Ende Stimme {VEND:.1f}  Dauer {DUR:.1f} s = {int(DUR//60)}:{DUR%60:04.1f}')
