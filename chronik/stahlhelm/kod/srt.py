# Altyazı: python3 srt.py  (untertitel/zeilen.txt: Almanca#İngilizce, zeilen_es_pt.txt: İspanyolca#Portekizce, satır satır eş; Almanca seslendirme metniyle birebir, zaman kelime başlangıçlarından)
import json, os
A = os.path.dirname(os.path.abspath(__file__)) + '/..'; Z = json.load(open(A + '/kod/kurgu/zaman.json')); W = [w for w, _ in Z]; T = [t for _, t in Z]
Q = [l.split('#') for l in open(A + '/untertitel/zeilen.txt', encoding='utf8').read().strip().split('\n')]; C = []; k = 0
for de, en in Q:
    n = len(de.split()); assert W[k:k + n] == de.split(), (de, W[k:k + n]); w = W[k + n - 1]; C.append([T[k], T[k + n - 1] + .16 + .062 * len(w), de, en]); k += n
assert k == len(W)
for i, c in enumerate(C): nx = C[i + 1][0] if i + 1 < len(C) else c[1] + 9; c[1] = min(max(c[1] + .45, c[0] + max(len(c[2]), len(c[3])) / 19), nx - .04)
f = lambda t: '%02d:%02d:%02d,%03d' % (t // 3600, t // 60 % 60, t % 60, min(999, round(t % 1 * 1000)))
def zwei(L):
    if len(L) <= 42: return L
    j = min((p for p in range(len(L)) if L[p] == ' '), key=lambda p: abs(p - len(L) / 2) - (4 if L[p - 1] == ',' else 0)); r = [L[:j], L[j + 1:]]
    if max(map(len, r)) > 50: print('uzun', r)
    return '\n'.join(r)
X = [l.split('#') for l in open(A + '/untertitel/zeilen_es_pt.txt', encoding='utf8').read().strip().split('\n')]; assert len(X) == len(C)
for c, (es, pt) in zip(C, X): c += [es, pt]
ST = [c[0] for c in C] + [C[-1][1] + 1]; BASE = [c[1] for c in C]
for n, nm in ((2, 'captions.de_DE.srt'), (3, 'captions.en_US.srt'), (4, 'captions.es_LA.srt'), (5, 'captions.pt_BR.srt')):
    for i, c in enumerate(C): c[1] = BASE[i] if n < 4 else max(BASE[i], min(c[0] + len(c[n]) / 19, ST[i + 1] - .04))
    o = ''.join(f'{i + 1}\n{f(c[0])} --> {f(c[1])}\n{zwei(c[n])}\n\n' for i, c in enumerate(C)); assert '—' not in o and '–' not in o; open(f'{A}/untertitel/{nm}', 'w', encoding='utf8').write(o)
    for c in C:
        if len(c[n]) / (c[1] - c[0]) > 21: print('hızlı', nm, round(len(c[n]) / (c[1] - c[0]), 1), c[n])
print(len(C), 'satır, son', C[-1][1])
