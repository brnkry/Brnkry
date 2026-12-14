# Zeitachse v2: neue Stimme (91 s) mit Spannungspausen.
# T(v): Zeit v der ALTEN Stimme -> Videozeit (alle Ereignisse im Renderer sind in alten Zeiten notiert)
# N(v): Zeit v der NEUEN Stimme -> Videozeit
import json, os, numpy as np
_d = os.path.dirname(__file__)
OFF = 9.5
WO = json.load(open(f'{_d}/words_old.json')); WN = json.load(open(f'{_d}/words_new.json'))
# Schnitte in der neuen Stimme (Stillemitte, Pause s)
CUTS = [(3.30, .6), (8.48, 2.2), (12.68, 1.6), (15.98, 1.2), (20.25, 2.4), (24.91, 1.6), (28.89, 1.8), (31.72, .8), (34.42, 1.0),
        (38.78, .4), (41.40, 2.2), (43.95, .6), (46.34, .3), (49.55, 1.2), (53.40, 2.2), (57.37, 2.0), (58.50, .3), (61.25, 1.2),
        (65.47, 2.0), (72.33, 2.4), (77.27, 3.0), (79.57, 2.6), (84.59, 2.8), (88.70, 2.2)]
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
