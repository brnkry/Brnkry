"""B-17 Seitenschuetze: cut the four voice takes into sentences at real silence (text aligned to whisper words),
build one shared timeline (longest language per sentence + pause), report stray noises outside words.
Run: dub.py WORKDIR   (needs v_{lang}.mp3 and w_{lang}.json in WORKDIR, writes timeline.json)"""
import json, subprocess, sys, re, difflib, unicodedata, numpy as np
W = sys.argv[1]; K = '/home/user/Brnkry/chronik/b17_seitenschuetze/kod'
LANGS = ('de', 'en', 'es', 'pt')
TXT = {k: [l.strip() for l in open(f'{K}/text_{k}.txt') if l.strip()] for k in LANGS}
N = len(TXT['de'])
GAP = 0.40                       # pause between sentences
PAUSE = {0: 0.5, 6: 0.3, 8: 0.4, 9: 0.3}   # small extra breaths after these sentences (0-based)
TAIL = 2.8

def norm(w):
    w = unicodedata.normalize('NFKD', w.lower()).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]', '', w)

def db_of(f):
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'],
                                     capture_output=True).stdout, np.float32)
    hop = 480; n = len(a) // hop
    return 20 * np.log10(np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12))

def segments(lang, report):
    Wd = json.load(open(f'{W}/w_{lang}.json')); db = db_of(f'{W}/v_{lang}.mp3'); thr = db.max() - 40
    toks, line_of = [], []
    for i, l in enumerate(TXT[lang]):
        for t in l.split():
            if norm(t): toks.append(norm(t)); line_of.append(i)
    ww = [norm(w[0]) for w in Wd]
    sm = difflib.SequenceMatcher(None, toks, ww, autojunk=False); tmap = {}
    for a, b, n in sm.get_matching_blocks():
        for k in range(n): tmap[a + k] = b + k
    cuts = [0.0]
    for i in range(N - 1):
        last = max(tmap[t] for t in tmap if line_of[t] == i); first = min(tmap[t] for t in tmap if line_of[t] == i + 1)
        ia = int((Wd[last][2] - 0.35) * 100); ib = int((Wd[first][1] + 0.35) * 100)
        ia = max(ia, int(Wd[last][1] * 100) + 5); ib = min(ib, int(Wd[first][2] * 100) - 5)
        q = list(db[ia:ib] < thr) + [False]; runs = []; st = None
        for x, v in enumerate(q):
            if v and st is None: st = x
            if not v and st is not None: runs.append((x - st, st, x)); st = None
        if not runs or max(runs)[0] < 10: report.append(f'{lang} {i+1}/{i+2}: only {max(runs)[0] if runs else 0}0 ms silence')
        k = ia + (max(runs)[1] + max(runs)[2]) // 2 if runs else (ia + ib) // 2
        cuts.append(k / 100)
    cuts.append(len(db) / 100); seg = []
    for a, b in zip(cuts[:-1], cuts[1:]):
        ia, ib = int(a * 100), int(b * 100); on = np.where(db[ia:ib] > thr)[0]
        seg.append((round(max(a, (ia + on[0]) / 100 - 0.10), 2), round(min(b, (ia + on[-1]) / 100 + 0.25), 2)))
    # stray sounds: loud frames inside a segment that no word covers (clicks, breaths, mouth noise)
    cover = np.zeros(len(db), bool)
    for w in Wd: cover[max(0, int(w[1] * 100) - 8):int(w[2] * 100) + 12] = True
    loud = (db > thr + 6) & ~cover; st = None
    for x, v in enumerate(list(loud) + [False]):
        if v and st is None: st = x
        if not v and st is not None:
            if x - st >= 4: report.append(f'{lang} stray sound {st/100:.2f}-{x/100:.2f} s peak {db[st:x].max():.0f} dB')
            st = None
    return seg

rep = []
SEG = {l: segments(l, rep) for l in LANGS}
DUR = [max(SEG[l][i][1] - SEG[l][i][0] for l in LANGS) for i in range(N)]
T = [0.15]
for i in range(N - 1): T.append(round(T[-1] + DUR[i] + GAP + PAUSE.get(i, 0), 2))
END = round(T[-1] + DUR[-1] + TAIL, 2)
json.dump({'T': T, 'END': END, 'SEG': SEG}, open(f'{W}/timeline.json', 'w'))
for i in range(N):
    print(f"{i+1:2d} {T[i]:6.2f}  " + '  '.join(f"{l}:{SEG[l][i][1]-SEG[l][i][0]:4.1f}" for l in LANGS))
print('END', END); print('\n'.join(rep) or 'no issues')
