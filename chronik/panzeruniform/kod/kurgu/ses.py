"""Jon kaydı -> yeni sıra: stimme.wav (KG) + zaman.json + script_de.txt. Cümleler sessizliğin ortasından kesilir, yeniden üretim yok."""
import json, re, subprocess, difflib, os, numpy as np
KG = os.environ['KG']; KU = KG + '/../kur/'; D = os.path.dirname(os.path.abspath(__file__)) + '/../../'; sr = 48000
T = open(D + 'script_v4_de.txt').read().split(); W = []
for i in range(4):
    for w in json.load(open(KU + f'w{i}.json')):
        if i * 90 + (0 if i == 0 else 1) <= w[1] < (i + 1) * 90 + 1: W.append(w)
n = lambda s: re.sub(r'[^\wäöüß]', '', s.lower()); sm = difflib.SequenceMatcher(None, [n(x) for x in T], [n(x[0]) for x in W], autojunk=False); t = [None] * len(T)
for o, i0, i1, j0, j1 in sm.get_opcodes():
    if o == 'equal':
        for k in range(i1 - i0): t[i0 + k] = W[j0 + k][1]
    elif o == 'replace':
        for k in range(i1 - i0): t[i0 + k] = W[min(j1 - 1, j0 + int(k * (j1 - j0) / (i1 - i0)))][1]
x = [i for i, v in enumerate(t) if v is not None]; t = list(np.interp(range(len(T)), x, [t[i] for i in x]))
S = []; s = 0   # cümleler (kelime aralığı)
for i, w in enumerate(T):
    if (w[-1] in '.!?' and not re.fullmatch(r'\d+\.', w)) or i == len(T) - 1: S.append((s, i + 1)); s = i + 1
def nr(ph): q = [j for j, (a, b) in enumerate(S) if ' '.join(T[a:b]).startswith(ph)]; assert len(q) == 1, (ph, q); return q[0]
a, b, c, d = nr('Im Krieg sollen'), nr('Am Ende dieses'), nr('Die Verfügung, mit'), nr('Die Antwort')
R = [0, a, b, c] + list(range(d, nr('1940 erscheint'))) + list(range(nr('Den Grund für'), nr('Im Februar 1940'))) + list(range(nr('Am Kragen sitzt'), len(S)))
EX = {0: .15, a: .15, b: .45, c: .35, nr('Die Briten hatten'): .75, nr('Warum der Stoff'): .7, nr('Auf fast allen'): .7, nr('Es sind nur die'): .8, nr('Die Besatzungen der Sturm'): .7, nr('An Verbrechen'): 1.2, nr('Die Uniform, die den'): .7, nr('Drei Blicke, und'): .35, nr('Was er in diesem'): .35}
A = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', D + 'musik/stimme_jon_v1.mp3', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout, 'f4').copy(); e = np.sqrt(np.convolve(A ** 2, np.ones(960) / 960, 'same'))
def kes(w):   # cümle başındaki sessizlik noktası
    if w == 0: return 0
    if w >= len(T): return len(A)
    z = t[w]; i, j = int(max(t[w - 1] + .12, z - .55) * sr), int((z + .06) * sr); return i + int(np.argmin(e[i:j]))
out = [np.zeros(int(.12 * sr), 'f4')]; pos = len(out[0]); Z = []; prev = None; NT = []
for j in R:
    a0, b0 = S[j]; i0, i1 = kes(a0), kes(b0); g = A[i0:i1].copy()
    if prev is None or prev + 1 != j or i0 == 0:   # yeni bitişme: baş sessizliği kısalt
        f = np.nonzero(e[i0:i1] > .008)[0][0]; f = max(0, f - int(.05 * sr)); g = g[f:]; i0 += f
    f = 240; g[:f] *= np.linspace(0, 1, f); g[-f:] *= np.linspace(1, 0, f)
    for w in range(a0, b0): Z.append([T[w], round(max(0, t[w] * sr - i0 + pos) / sr, 3)]); NT.append(T[w])
    out.append(g); pos += len(g); x = int(EX.get(j, 0) * sr); out.append(np.zeros(x, 'f4')); pos += x; prev = j
o = np.concatenate(out); k = np.nonzero(np.abs(o) > .004)[0][-1]; o = o[:k + int(.4 * sr)]
# kesimden kalan iki yabancı hece çıkar, uzun boşluk 1 saniyeye iner (saniye, son saatte: başı, sonu, sonraki kelimenin gerçek yeri)
SIL = [(26.33, 27.02, 27.30), (105.72, 106.30, 106.55), (None, 243.16, 243.36)]; r_ = np.sqrt(np.convolve(o ** 2, np.ones(960) / 960, 'same'))
for a, b, yer in SIL[::-1]:
    if a is None: i = int((b + .1) * sr); q = np.nonzero(r_[:i] > .01)[0][-1] / sr; a = b - (yer - q - .70)
    i, j = int(a * sr), int(b * sr); f = 480; L = o[:i].copy(); M = o[j:].copy(); L[-f:] *= np.linspace(1, 0, f); M[:f] *= np.linspace(0, 1, f); o = np.concatenate([L, M]); k = min(range(len(Z)), key=lambda n: abs(Z[n][1] - yer) + (0 if Z[n][0] in ('Die', 'Auch', 'Dieses') else 9)); Z[k][1] = yer
    for z in Z[k:]: z[1] = round(z[1] - (b - a), 3)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-', KG + '/stimme.wav'], input=o.tobytes())
json.dump(Z, open(os.path.dirname(os.path.abspath(__file__)) + '/zaman.json', 'w'), ensure_ascii=False); open(D + 'script_de.txt', 'w').write(' '.join(NT) + '\n')
assert all(q[1] >= p[1] - .001 for p, q in zip(Z, Z[1:])), [(p, q) for p, q in zip(Z, Z[1:]) if q[1] < p[1]]
print(len(o) / sr, len(Z))
