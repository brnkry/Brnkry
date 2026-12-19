# SRT für Woche 2 (DE, EN) aus den Wortzeiten der Stimme (kod/w2/*.words.json) und woche2_text.py.
# Satzzeiten: der an ElevenLabs gegebene Text (Lautschrift) wird Wort für Wort mit den Whisper-Wörtern abgeglichen.
# python3 make_srt_w2.py TTS_TEXTS_JSON OUTDIR   (TTS_TEXTS_JSON: Liste der 7 Sprechtexte in Reihenfolge)
import sys, os, re, json, difflib
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, '..', 'kod', 'w2'))
from woche2_text import S, QUOTE
from tl_w2 import OFF, SPLIT8, TAG8_0, DAY0, Q_T0, Q_T1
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

TT = json.load(open(sys.argv[1])); OUT = sys.argv[2]
NAMES = ['w2_intro_tag08'] + [f'w2_tag{d:02d}' for d in range(9, 15)]
def norm(w): return re.sub(r'[^a-zäöüß0-9]', '', w.lower())
def video_t(fi, v):
    if fi == 0: return OFF + v if v < SPLIT8 else TAG8_0 + (v - SPLIT8)
    return DAY0[8 + fi] + v
cues = []   # (t0, t1, de, en)
for fi, (txt, name) in enumerate(zip(TT, NAMES)):
    txt = re.sub(r'^\[[^\]]*\]\s*', '', txt).strip()
    sents = re.split(r'(?<=[.!?])\s+', txt)
    assert len(sents) == len(S[fi]), (name, len(sents), len(S[fi]))
    toks, sid = [], []
    for k, s in enumerate(sents):
        for w in s.split(): toks.append(norm(w)); sid.append(k)
    W = json.load(open(os.path.join(H, '..', 'kod', 'w2', f'{name}.words.json')))
    wn = [norm(x[2]) for x in W]
    m = {}
    for a, b, n in difflib.SequenceMatcher(None, toks, wn, autojunk=False).get_matching_blocks():
        for j in range(n): m[a + j] = b + j
    for k in range(len(sents)):
        idx = [i for i in range(len(toks)) if sid[i] == k]
        hit = [m[i] for i in idx if i in m]
        assert hit, (name, k, sents[k])
        # erstes/letztes Wort ungetroffen: auf die Nachbarn im Whisper-Strom ausweichen
        b0 = m[idx[0]] if idx[0] in m else max(0, min(hit) - (hit and 1))
        b1 = m[idx[-1]] if idx[-1] in m else min(len(W) - 1, max(hit) + 1)
        v0, v1 = W[b0][0], W[b1][1]
        if fi == 0 and v0 < SPLIT8 <= v1: v0 = SPLIT8      # Satz nach dem Titel: ganz nach Tag 8
        t0, t1 = video_t(fi, v0), video_t(fi, v1)
        de, en = S[fi][k]
        n = max(1, max((len(x) + 75) // 76 for x in (de, en)))
        if t1 - t0 > 7.5: n = max(n, 2)
        pd, pe = split_text(de, n), split_text(en, n)
        L = sum(len(x) for x in pd); c = 0
        for a, b in zip(pd, pe):
            u0 = t0 + (t1 - t0)*c/L; c += len(a); u1 = t0 + (t1 - t0)*c/L
            cues.append([u0, u1, a, b])
# Lücken: Untertitel bleiben bis kurz vor dem nächsten stehen (max 1.2 s länger), keine Überlappung
for i in range(len(cues)):
    nxt = cues[i+1][0] if i + 1 < len(cues) else cues[i][1] + 1.5
    cues[i][1] = min(max(cues[i][1], cues[i][0] + 1.0) + 0.6, cues[i][1] + 1.2, nxt - 0.05)
def write(path, rows):
    with open(path, 'w', encoding='utf-8') as f:
        for i, (a, b, t) in enumerate(rows, 1): f.write(f'{i}\n{ts(a)} --> {ts(b)}\n{two_lines(t)}\n\n')
de = [(a, b, x) for a, b, x, y in cues]
q = split_text(QUOTE[1], 3); qd = (Q_T1 + 1.5 - Q_T0)/3
en = [(Q_T0 + i*qd, Q_T0 + (i+1)*qd - 0.05, x) for i, x in enumerate(q)] + [(a, b, y) for a, b, x, y in cues]
write(f'{OUT}/TagFuerTag_Woche2.de_DE.srt', de); write(f'{OUT}/TagFuerTag_Woche2.en_US.srt', en)
print(len(de), 'cues', round(cues[-1][1], 1))
