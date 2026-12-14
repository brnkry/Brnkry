# SRT für Woche 1 in DE/EN/ES/PT aus den Wortzeiten der Stimme (sents.json) und woche1_text.py.
# python3 make_srt.py SENTS_JSON OUTDIR
import sys, json, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from woche1_text import S, QUOTE
sents = json.load(open(sys.argv[1])); OUT = sys.argv[2]
assert len(sents) == len(S), (len(sents), len(S))
MAXC, LINE = 84, 42

def split_text(t, n):
    """t in n Teile an Wortgrenzen, möglichst nahe an gleichen Längen, Komma/Doppelpunkt bevorzugt"""
    if n == 1: return [t]
    w = t.split(' '); pos = []; c = 0
    for i, x in enumerate(w[:-1]): c += len(x) + 1; pos.append((c, i + 1, x[-1] in ',:;.'))
    parts, start = [], 0
    for k in range(1, n):
        target = len(t) * k / n
        best = min((p for p in pos if p[1] > start and p[1] < len(w) - (n - k - 1)),
                   key=lambda p: abs(p[0] - target) - (len(t) * 0.12 if p[2] else 0))
        parts.append(' '.join(w[start:best[1]])); start = best[1]
    parts.append(' '.join(w[start:])); return parts

def two_lines(t):
    if len(t) <= LINE: return t
    w = t.split(' '); best = None
    for i in range(1, len(w)):
        a, b = ' '.join(w[:i]), ' '.join(w[i:])
        sc = max(len(a), len(b)) - (6 if a[-1] in ',:;.' else 0)
        if best is None or sc < best[0]: best = (sc, a, b)
    return best[1] + '\n' + best[2]

def ts(x):
    ms = int(round(x * 1000)); return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}'

# Anzahl Teile pro Satz (aus der längsten Sprache) und Zeiten der Teile aus den Wortzeiten
plan = []
for (a, b, txt, ws), row in zip(sents, S):
    n = max(1, max((len(x) + 75) // 76 for x in row))
    if b - a > 7.5: n = max(n, 2)
    de_parts = split_text(row[0], n)
    # Zeitgrenzen: Anteil der Zeichen im DE-Text auf die Wortliste abgebildet
    times = []; acc = 0; L = len(row[0])
    for k, p in enumerate(de_parts):
        f0, f1 = acc / L, (acc + len(p)) / L; acc += len(p) + 1
        i0 = min(len(ws) - 1, int(round(f0 * len(ws)))); i1 = max(i0, min(len(ws) - 1, int(round(f1 * len(ws))) - 1))
        times.append([ws[i0][0], ws[i1][1]])
    times[0][0] = a; times[-1][1] = b
    plan.append((n, times))

def build(li, quote):
    cues = []
    if quote:
        q1, q2 = QUOTE[li].split('. ', 1); cues += [[0.4, 4.9, q1 + '.'], [4.9, 9.3, q2]]
    for (n, times), row in zip(plan, S):
        for (t0, t1), p in zip(times, split_text(row[li], n)): cues.append([t0, t1, p])
    for i, c in enumerate(cues):
        c[0] = max(0, c[0] - 0.08)
        nxt = cues[i + 1][0] - 0.08 if i + 1 < len(cues) else c[1] + 1.0
        c[1] = min(max(c[1] + 0.35, c[0] + 1.2), nxt)
    return cues

for li, (lang, code) in enumerate([('de', 'de_DE'), ('en', 'en_US'), ('es', 'es_LA'), ('pt', 'pt_BR')]):
    cues = build(li, li > 0)
    with open(f'{OUT}/TagFuerTag_Woche1.{code}.srt', 'w', encoding='utf-8') as f:
        for i, (a, b, t) in enumerate(cues, 1):
            m = re.search(r'["»“] (Adolf Hitler.*)$', t) if i <= 2 else None
            if m: body = two_lines(t[:m.start() + 1]) + '\n' + m.group(1)
            else: body = two_lines(t) if len(t) <= MAXC else '\n'.join(split_text(t, 3))
            f.write(f'{i}\n{ts(a)} --> {ts(b)}\n{body}\n\n')
    print(lang, len(cues))
