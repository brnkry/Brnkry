# Zeitachse v2: neue Stimme (91 s) mit Spannungspausen.
# T(v): Zeit v der ALTEN Stimme -> Videozeit (alle Ereignisse im Renderer sind in alten Zeiten notiert)
# N(v): Zeit v der NEUEN Stimme -> Videozeit
import json, os, numpy as np
_d = os.path.dirname(__file__)
OFF = 9.5
WO = json.load(open(f'{_d}/words_old.json')); WN = json.load(open(f'{_d}/words_new.json'))
# Schnitte in der neuen Stimme (Stillemitte, Pause s)
# nur an Satzenden, kurz (Boran: keine Pausen mitten im Satz, insgesamt kürzer)
CUTS = [(3.30, .4), (8.48, 1.0), (12.68, .8), (15.98, .6), (20.25, 1.0), (28.89, .8), (31.72, .4), (34.42, .5),
        (41.40, 1.0), (49.55, .6), (53.40, 1.0), (57.37, .6), (58.50, .25), (61.25, .6), (65.47, .8), (72.33, 1.0),
        (77.27, 1.2), (79.57, 1.2), (84.59, 1.2), (88.70, 1.0)]
OLD_CUTS = [9.68, 14.88, 18.90, 24.17, 34.25, 37.77, 40.98, 49.13, 58.81, 63.30, 68.24, 72.84, 78.05, 86.08, 91.91, 94.86, 100.82, 106.08]
VOICE_LEN = 91.17
ao, an = [0.0], [0.0]
for i in range(len(WO)):
    for a, b in ((WO[i][0], WN[i][0]), (WO[i][1], WN[i][1])):
        if a > ao[-1] + 1e-3 and b > an[-1] + 1e-3: ao.append(a); an.append(b)
# alte Schnitte auf die entsprechende neue Lücke legen
for c in OLD_CUTS:
    k = max(i for i in range(len(WO)) if WO[i][1] <= c + 0.05)
    ge, gs = WN[k][1], WN[k+1][0]
    nc = [x for x, _ in CUTS if ge - 0.4 <= x <= gs + 0.4]
    tgt = nc[0] if nc else (ge+gs)/2
    j = int(np.searchsorted(ao, c))
    if ao[j-1] < c < ao[j] and an[j-1] < tgt < an[j]: ao.insert(j, c); an.insert(j, tgt)
ao.append(200.0); an.append(200.0 - 108.5 + 91.0)
AO, AN = np.array(ao), np.array(an)
def O2N(v): return float(np.interp(v, AO, AN))
def N(v): return OFF + v + sum(p for c, p in CUTS if c < v)
def T(v): return N(O2N(v))
VOICE_END = N(VOICE_LEN)
# ---- Zitat: Schreibmaschine (Bild und Ton aus demselben Zeitplan)
QUOTE = ['„ICH WERDE PROPAGANDISTISCHEN ANLASS', 'ZUR AUSLÖSUNG DES KRIEGES GEBEN,', 'GLEICHGÜLTIG, OB GLAUBHAFT.',
         'DER SIEGER WIRD SPÄTER NICHT DANACH GEFRAGT,', 'OB ER DIE WAHRHEIT GESAGT HAT ODER NICHT.“']
Q_T0, Q_T1, Q_LINE = 0.35, 7.0, 0.22
def quote_times():
    """Zeitpunkt jedes Zeichens (Zeile, Index, t)"""
    n = sum(len(l) for l in QUOTE); dt = (Q_T1 - Q_T0 - Q_LINE*(len(QUOTE)-1))/n
    out = []; t = Q_T0
    for li, l in enumerate(QUOTE):
        for ci in range(len(l)): out.append((li, ci, t)); t += dt
        t += Q_LINE
    return out
# ---- Übergang: Herauszoomen zum Globus (Titel), wieder hinein, Tag 1
P0 = N(90.2)                    # während "begonnen"
SEG1, SEG2, SEG3 = 3.4, 2.0, 3.2
TITLE0, TITLE1 = P0 + 2.0, P0 + SEG1 + SEG2 + 0.6
TAG1_0 = P0 + SEG1 + SEG2 + SEG3 + 0.3
TAG1_LEN = 129.15
DUR = TAG1_0 + TAG1_LEN + 3.0
def T1(v): return TAG1_0 + v
