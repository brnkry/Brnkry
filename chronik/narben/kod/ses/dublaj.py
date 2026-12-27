"""Dublaj sesi: python3 dublaj.py DIL. KG/dub/DIL.mp3 + kelime zamanları + kod/ses/DIL.txt (altyazı satırları, Almancayla aynı sayıda) -> KG/dub/DIL_stimme.wav + SRT.
Satırlar: kod/ses/zeilen.txt (DE|EN|ES|PT). Her cümle Almanca karşılığının başladığı saniyede başlar; sığmayan cümlenin önce iç durakları kısalır, sonra atempo (WSOLA) ile hızlanır; kayma yok (rubberband robotik yapıyor, kullanılmaz)."""
import json, re, subprocess, difflib, os, sys, numpy as np, unicodedata
l = sys.argv[1]; KG = os.environ['KG']; K = KG + '/dub/'; D = os.path.dirname(os.path.abspath(__file__)) + '/../../'; U = D + 'untertitel/'; sr = 48000; LUFT = .22
Z = json.load(open(D + 'kod/film/zaman.json')); R = [x.strip().split('|') for x in open(D + 'kod/ses/zeilen.txt') if x.strip()]; DE = [r[0] for r in R]; L = [r[{'de': 0, 'en': 1, 'es': 2, 'pt': 3}[l]].split() for r in R]
k = 0; DS = []
for x in DE: DS.append(float(np.interp(k, Z['i'], Z['t']))); k += len(x) + 1
SON = Z['son']; ENDE = SON - 2.2
T = [w for x in L for w in x]; W = sum((json.load(open(f'{K}{l}_{i}.json')) for i in range(4)), [])
n = lambda s: re.sub(r'[^\w]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()); W = [w for w in W if n(w[0])]
sm = difflib.SequenceMatcher(None, [n(x) for x in T], [n(x[0]) for x in W], autojunk=False); ta, te = [None] * len(T), [None] * len(T); yan = []
for o, i0, i1, j0, j1 in sm.get_opcodes():
    if o == 'equal':
        for q in range(i1 - i0): ta[i0 + q], te[i0 + q] = W[j0 + q][1:]
    else:
        yan.append((' '.join(T[i0:i1]), ' '.join(x[0] for x in W[j0:j1])))
        if o == 'replace': ta[i0] = W[j0][1]; te[i1 - 1] = W[j1 - 1][2]
for a in (ta, te): x = [i for i, v in enumerate(a) if v is not None]; a[:] = list(np.interp(range(len(T)), x, [a[i] for i in x]))
print(l, 'eşleşmeyen:', yan)
A = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', K + l + '.mp3', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout, 'f4').copy(); e = np.sqrt(np.convolve(A ** 2, np.ones(960) / 960, 'same')); SES = np.percentile(e, 80) * .06
# bloklar: Almancada satır başı cümle başıysa ve çeviride de cümle başıysa yeni blok
st = []; k = 0
for i, x in enumerate(L):
    if i == 0 or L[i - 1][-1][-1] in '.!?': st.append((i, k))
    k += len(x)
S = [(i, w, (st[q + 1][1] if q + 1 < len(st) else len(T)), DS[i], DS[st[q + 1][0]] if q + 1 < len(st) else ENDE) for q, (i, w) in enumerate(st)]
# yer açmak için atlanan ara cümleler (görüntü bir önceki cümleyle dolar)
WEG = (); ab = [q for q, x in enumerate(S) if ' '.join(T[x[1]:x[2]]).startswith(WEG)] if WEG else []; assert len(ab) == len(WEG); AZ = {S[q][0] for q in ab}
S = [x for q, x in enumerate(S) if q not in ab]; S = [(*x[:4], S[q + 1][3] if q + 1 < len(S) else ENDE) for q, x in enumerate(S)]
def kes(w):
    if w == 0: return 0
    if w >= len(T): return len(A)
    i, j = int(max(te[w - 1] - .12, ta[w] - .9) * sr), int((ta[w] + .10) * sr); return i + int(np.argmin(e[i:j]))
def hiz(x, r): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-', '-af', f'atempo={r:.4f}', '-f', 'f32le', '-'], input=x.astype('f4').tobytes(), capture_output=True).stdout, 'f4').copy()   # WSOLA: dalganın kendisini kısaltır, robotik değil
def kisalt(g, hedef):   # cümle içi duraklar en çok .38 sn'ye iner
    r = np.sqrt(np.convolve(g ** 2, np.ones(960) / 960, 'same')) < SES; cut = []; i = 0
    while i < len(r):
        if r[i]:
            j = i
            while j < len(r) and r[j]: j += 1
            if j - i > .24 * sr and i > 0 and j < len(r): cut.append((i, j))
            i = j
        else: i += 1
    cut.sort(key=lambda c: c[0] - c[1]); weg = []; fazla = len(g) - hedef
    for a, b in cut:
        if fazla <= 0: break
        d = min(b - a - int(.24 * sr), int(fazla)); m = (a + b) // 2; weg.append((m - d // 2, m - d // 2 + d)); fazla -= d
    for a, b in sorted(weg)[::-1]: f = 240; p, q = g[:a].copy(), g[b:].copy(); p[-f:] *= np.linspace(1, 0, f); q[:f] *= np.linspace(0, 1, f); g = np.concatenate([p, q])
    return g, sorted(weg)
G = []
for i, a, b, ziel, naechst in S:
    i0, i1 = kes(a), kes(b); g = A[i0:i1].copy(); r_ = np.nonzero(e[i0:i1] > SES)[0]; v, h = max(0, r_[0] - int(.04 * sr)), min(len(g), r_[-1] + int(.10 * sr)); g = g[v:h]; g, weg = kisalt(g, (naechst - ziel - LUFT) * sr); G.append([g, weg, i0 + v])
# yerleşim: her cümle tam Almanca başlangıcında
N = len(S); LG = np.array([len(g[0]) / sr for g in G]); zi = np.array([x[3] for x in S]); LUFT = .16; platz = np.r_[zi[1:], ENDE] - zi - LUFT
rq = np.maximum(1, LG / platz); nb = np.maximum(np.r_[rq[1:], 1], np.r_[1, rq[:-1]]); rq = np.maximum(rq, 1 + .45 * (nb - 1))   # komşu cümleler hız farkını yumuşatır
class z: x = np.r_[zi, 1 / rq]
o = np.zeros(int(SON * sr), 'f4'); zt = [0.] * len(T); rap = []
for q, (i, a, b, ziel, naechst) in enumerate(S):
    g, weg, i0 = G[q]; start = z.x[q]; r = 1 / z.x[N + q]
    if r > 1.005: g = hiz(g, r)
    else: r = 1.
    f = 240; g[:f] *= np.linspace(0, 1, f); g[-f:] *= np.linspace(1, 0, f); p = int(start * sr); g = g[:len(o) - p]; o[p:p + len(g)] += g; cur = start + len(g) / sr
    for w in range(a, b): d = ta[w] * sr - i0; d -= sum(min(max(0, d - x), y - x) for x, y in weg); zt[w] = start + max(0, d) / sr / r
    rap.append((ziel, start - ziel, r, (z.x[q + 1] if q + 1 < N else ENDE) - cur, ' '.join(T[a:b])[:60]))
cur += LUFT * .8
for x in rap:
    if abs(x[1]) > .3 or x[2] > 1.15 or x[3] > 1.6 or x[3] < .2: print('  %6.1f geç %.2f hız %.2f boşluk %.2f  %s' % x)
print(l, 'blok', len(rap), '| hızlanan', sum(x[2] > 1.005 for x in rap), 'en çok %.2f' % max(x[2] for x in rap), '| en geç %.2f sn' % max(x[1] for x in rap), '| ara %.2f ile' % min(x[3] for x in rap), ' %.2f' % max(x[3] for x in rap), '| son %.2f' % (cur - LUFT * .8), '| ham %.1f sn' % (len(A) / sr))
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-', K + l + '_stimme.wav'], input=o.tobytes())
f = lambda t: '%02d:%02d:%02d,%03d' % (t // 3600, t % 3600 // 60, t % 60, round(t % 1 * 1000) % 1000)
def um(s):
    if len(s) <= 43: return s
    w = s.split(); i = min(range(1, len(w)), key=lambda i: abs(len(' '.join(w[:i])) - len(' '.join(w[i:])))); return ' '.join(w[:i]) + '\n' + ' '.join(w[i:])
k = 0; B = []
for x in L: B.append(zt[k]); k += len(x)
B, L = map(list, zip(*[(b, x) for i, (b, x) in enumerate(zip(B, L)) if i not in AZ]))
E = [min(b - .04, a + max(1.4, len(' '.join(x)) * .085)) for a, b, x in zip(B, B[1:] + [SON - .4], L)]
name = {'de': 'de_DE', 'en': 'en_US', 'es': 'es_LA', 'pt': 'pt_BR'}[l]; open(U + f'dublaj.{name}.srt', 'w').write('\n'.join(f'{i + 1}\n{f(a)} --> {f(b)}\n{um(" ".join(x))}\n' for i, (a, b, x) in enumerate(zip(B, E, L))))
print(l, 'SRT en kısa %.2f' % min(b - a for a, b in zip(B, E)), 'en çok işaret/sn %.1f' % max(len(' '.join(x)) / (b - a) for a, b, x in zip(B, E, L)))
