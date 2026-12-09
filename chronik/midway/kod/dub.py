"""Midway 1942: cut the four voice takes into sentences at real silence, build one timeline that fits the
longest language per sentence plus viewing pauses, then write shot list, mixes, videos and SRTs.
Run: dub.py WORKDIR   (needs v_{de,en,es,pt}.mp3 and w_{lang}.json from faster-whisper in WORKDIR)"""
import json, subprocess, textwrap, os, sys, difflib, re, numpy as np
W = sys.argv[1]; K = '/home/user/Brnkry/chronik/midway/kod'
LANGS = ('de', 'en', 'es', 'pt')
TXT = {k: [l.strip() for l in open(f'{K}/text_{k}.txt') if l.strip()] for k in LANGS}
GAP = 0.35                                    # normal pause between sentences
PAUSE = {0: 0.8, 5: 0.5, 7: 1.2, 10: 1.0, 12: 1.0, 16: 0.8}   # viewing pauses after these sentences (0-based)
TAIL = 2.6                                    # picture after the last sentence

import unicodedata
def norm(w):
    w = unicodedata.normalize('NFKD', w.lower()).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]', '', w)

def db_of(f):
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'],
                                     capture_output=True).stdout, np.float32)
    hop = 480; n = len(a) // hop
    return 20 * np.log10(np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12))

def segments(lang):
    Wd = json.load(open(f'{W}/w_{lang}.json')); db = db_of(f'{W}/v_{lang}.mp3'); thr = db.max() - 40
    R = lambda x, y: difflib.SequenceMatcher(None, norm(x), norm(y)).ratio()
    cuts = [0.0]; p = 0
    for i, line in enumerate(TXT[lang][1:]):
        f = line.split(); best = None
        for j in range(p + 1, len(Wd) - 1):
            if Wd[j - 1][0][-1] not in '.:!?': continue
            nxt = [Wd[j + d][0] for d in (1, 2) if j + d < len(Wd)]
            if (R(Wd[j][0], f[0]) > 0.6 if len(norm(f[0])) > 3 else norm(Wd[j][0]) == norm(f[0])) and (not nxt or max(R(x, y) for x in nxt for y in f[1:3]) > 0.5):
                best = j - 1; break
        if best is None: sys.exit(f'{lang}: no boundary before line {i + 2} ({f[0]})')
        p = best + 1
        # whisper word times drift: search a wide window around the boundary for the longest real silence
        ia = max(int(Wd[best][1] * 100) + 10, int(Wd[best][2] * 100) - 40)
        ib = min(int(Wd[best + 2][1] * 100) if best + 2 < len(Wd) else len(db), int(Wd[best + 1][1] * 100) + 80)
        q = list(db[ia:ib] < thr) + [False]; runs = []; st = None
        for x, v in enumerate(q):
            if v and st is None: st = x
            if not v and st is not None: runs.append((x - st, st, x)); st = None
        if not runs or max(runs)[0] < 12: print(f'WARN {lang} line {i + 2}: silence only {max(runs)[0] if runs else 0}0 ms')
        k = ia + (max(runs)[1] + max(runs)[2]) // 2 if runs else (ia + ib) // 2
        cuts.append(k / 100)
    cuts.append(len(db) / 100); seg = []
    for a, b in zip(cuts[:-1], cuts[1:]):
        ia, ib = int(a * 100), int(b * 100); on = np.where(db[ia:ib] > thr)[0]
        seg.append((round(max(a, (ia + on[0]) / 100 - 0.10), 2), round(min(b, (ia + on[-1]) / 100 + 0.25), 2)))
    return seg

SEG = {l: segments(l) for l in LANGS}
for l in LANGS: assert len(SEG[l]) == len(TXT[l]) == 18, (l, len(SEG[l]))
DUR = [max(SEG[l][i][1] - SEG[l][i][0] for l in LANGS) for i in range(18)]
T = [0.1]
for i in range(17): T.append(round(T[-1] + DUR[i] + GAP + PAUSE.get(i, 0), 2))
END = round(T[-1] + DUR[-1] + TAIL, 2)
json.dump({'T': T, 'END': END, 'SEG': SEG}, open(f'{W}/timeline.json', 'w'))
for i in range(18):
    print(f"{i+1:2d} {T[i]:6.2f}  " + '  '.join(f"{l}:{SEG[l][i][1]-SEG[l][i][0]:4.1f}" for l in LANGS))
print('END', END)
