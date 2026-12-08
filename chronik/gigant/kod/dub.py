"""Me 323 Gigant: cut each TTS take into sentences at real silence, place on scenes, mix with the
original bed, write audio tracks, SRTs and the German video. Run from the scratch vo folder."""
import json, subprocess, textwrap, os, sys, difflib, re, numpy as np
OUT = '/home/user/Brnkry/chronik/gigant'
CLEAN = f'{OUT}/out/Gigant_clean.mp4'
DUR = 118.766
TARGET = [0.5, 5.1, 8.7, 13.0, 19.5, 25.6, 29.6, 33.7, 46.4, 56.3, 60.6, 68.9, 72.0, 86.6, 90.1, 92.5, 96.0, 105.6, 110.6]
TEMPO = {'de': 1.08, 'en': 1.03, 'es': 1.08, 'pt': 1.08}   # slight speed-up so the story fits 118.8 s
TXT = {k: [l.strip() for l in open(f'{OUT}/kod/text_{k}.txt') if l.strip()] for k in ('de', 'en', 'es', 'pt')}

ALIAS = {('es', 12): 'que'}   # 'Cabían' transcribed as 'que habían'

FIX = {('en', 1): 'vo_en_s2.mp3'}   # re-recorded line: 'Gigant' spoken with a hard G (Gee-gahnt)

def norm(w): return re.sub(r'[^\wäöüßáéíóúâêôãõç]', '', w.lower())

def load(lang, f=None):
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f or f'vo_{lang}.mp3', '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'],
                                     capture_output=True).stdout, np.float32)
    hop = 480; n = len(a) // hop
    rms = np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12)
    return 20 * np.log10(rms)          # dB per 10 ms

def segments(lang):
    W = json.load(open(f'w_{lang}.json')); db = load(lang); thr = db.max() - 40
    cuts = [0.0]; p = 0
    R = lambda x, y: difflib.SequenceMatcher(None, norm(x), norm(y)).ratio()
    for i, line in enumerate(TXT[lang][1:]):
        f = line.split(); best = None
        if (lang, i + 2) in ALIAS: f[0] = ALIAS[(lang, i + 2)]   # whisper heard a different word
        for j in range(p + 1, len(W) - 2):
            gap = W[j][1] - W[j - 1][2]
            if R(W[j][0], f[0]) > 0.6 and max(R(W[j + d][0], f[e]) for d in (1, 2, 3) for e in (1, 2) if j + d < len(W)) > 0.5 \
               and (W[j - 1][0][-1] in '.:' or (lang, i + 2) in ALIAS) \
               and (len(norm(f[0])) > 3 or norm(W[j][0]) == norm(f[0])):
                best = j - 1; break
        if best is None: sys.exit(f'{lang}: no boundary before line {i+2} ({f[0]})')
        p = best + 1
        a = (W[best][1] + W[best][2]) / 2; b = (W[best + 1][1] + W[best + 1][2]) / 2
        ia, ib = int(a * 100), int(b * 100)
        q = db[ia:ib] < thr; runs = []; st = None       # longest quiet run between the two words
        for x, v in enumerate(list(q) + [False]):
            if v and st is None: st = x
            if not v and st is not None: runs.append((x - st, st, x)); st = None
        if not runs: sys.exit(f'{lang}: no silence before line {i+2}')
        L, r0, r1 = max(runs); k = ia + (r0 + r1) // 2
        if L < 15: print(f'  warn {lang} line {i+2}: pause only {L*10} ms')
        cuts.append(k / 100)
    cuts.append(len(db) / 100)
    seg = []
    for a, b in zip(cuts[:-1], cuts[1:]):
        ia, ib = int(a * 100), int(b * 100)
        on = np.where(db[ia:ib] > thr)[0]
        s = (ia + on[0]) / 100 - 0.04; e = (ia + on[-1]) / 100 + 0.14
        seg.append((round(max(a, s), 2), round(min(b, e), 2)))
    for (l, i), f in FIX.items():
        if l == lang:
            d = load(l, f); on = np.where(d > d.max() - 40)[0]
            seg[i] = (round(on[0] / 100 - 0.04, 2), round(on[-1] / 100 + 0.14, 2))
    return seg

def place(seg, T=1.0):
    at, prev = [], 0
    for (a, b), t in zip(seg, TARGET):
        s = max(t, prev + 0.35); at.append(round(s, 2)); prev = s + (b - a) / T
    return at

def ts(s):
    ms = int(round(s * 1000)); return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"

def srt(lang, seg, path, T):
    at = place(seg, T); out = []
    for i, ((a, b), s, txt) in enumerate(zip(seg, at, TXT[lang])):
        e = s + (b - a) / T + 0.4
        nxt = at[i + 1] if i + 1 < len(at) else DUR - 0.1
        e = min(e, nxt - 0.03)
        out.append(f"{i+1}\n{ts(s)} --> {ts(e)}\n" + "\n".join(textwrap.wrap(txt, 42)) + "\n")
    open(path, 'w').write("\n".join(out))

def mix(lang, seg, out):
    T = TEMPO[lang]; at = place(seg, T); fc = []; labs = []
    for i, ((a, b), s) in enumerate(zip(seg, at)):
        d = int(s * 1000); L = (b - a) / T
        src = 2 + sorted(k[1] for k in FIX if k[0] == lang).index(i) if (lang, i) in FIX else 1
        fc.append(f"[{src}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,atempo={T},afade=in:d=0.02,afade=out:st={L-0.06:.3f}:d=0.06,adelay={d}|{d}[s{i}]"); labs.append(f"[s{i}]")
    fc.append("".join(labs) + f"amix=inputs={len(labs)}:normalize=0,loudnorm=I=-15:TP=-2,aresample=48000,aformat=channel_layouts=stereo,apad,asplit[vo][sc]")
    fc.append(f"[0:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-19:TP=-3,apad=whole_dur={DUR}[bed0]")
    fc.append("[bed0][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[bed]")
    fc.append(f"[bed][vo]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95,atrim=0:{DUR}[a]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', CLEAN, '-i', f'vo_{lang}.mp3', *sum([['-i', FIX[k]] for k in sorted(FIX) if k[0] == lang], []), '-filter_complex', ';'.join(fc),
                    '-map', '[a]', '-c:a', 'aac', '-b:a', '256k', out], check=True)

if __name__ == '__main__':
    SEG = {l: segments(l) for l in ('de', 'en', 'es', 'pt')}
    json.dump(SEG, open('seg.json', 'w'))
    for l, s in SEG.items():
        at = place(s, TEMPO[l])
        print(l, 'ends', round(at[-1] + (s[-1][1] - s[-1][0]) / TEMPO[l], 2), 'late', [(i + 1, round(x - t, 1)) for i, (x, t) in enumerate(zip(at, TARGET)) if x - t > 0.4])
        print('   dur', [round(b - a, 1) for a, b in s])
    if 'mix' in sys.argv:
        os.makedirs(f'{OUT}/social/dub', exist_ok=True); os.makedirs(f'{OUT}/untertitel', exist_ok=True)
        for l in SEG:
            mix(l, SEG[l], f'{OUT}/social/dub/Gigant_audio_{l}.m4a')
            loc = {'de': 'de_DE', 'en': 'en_US', 'es': 'es_LA', 'pt': 'pt_BR'}[l]
            srt(l, SEG['de'], f'{OUT}/untertitel/Gigant.{loc}.srt', TEMPO['de'])   # one set for YouTube and Facebook, timed to the German voice
