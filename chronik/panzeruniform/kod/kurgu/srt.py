"""zeilen.txt (DE|EN) + zaman.json -> captions.de_DE.srt, captions.en_US.srt"""
import json, os
D = os.path.dirname(os.path.abspath(__file__)); U = D + '/../../untertitel/'; Z = json.load(open(D + '/zaman.json')); L = [l.rstrip('\n').split('|') for l in open(U + 'zeilen.txt') if l.strip()]
W = [w for w, _ in Z]; assert ' '.join(l[0] for l in L).split() == W, [(a, b) for a, b in zip(' '.join(l[0] for l in L).split(), W) if a != b][:3]
f = lambda t: '%02d:%02d:%02d,%03d' % (t // 3600, t % 3600 // 60, t % 60, round(t % 1 * 1000) % 1000)
def um(s):
    if len(s) <= 43: return s
    w = s.split(); i = min(range(1, len(w)), key=lambda i: abs(len(' '.join(w[:i])) - len(' '.join(w[i:])))); return ' '.join(w[:i]) + '\n' + ' '.join(w[i:])
k = 0; T = []
for l in L: T.append(Z[k][1]); k += len(l[0].split())
E = [min(b - .04, a + max(1.2, len(l[0]) * .085)) for a, b, l in zip(T, T[1:] + [328.6], L)]
for c, n in ((0, 'de_DE'), (1, 'en_US')): open(U + f'captions.{n}.srt', 'w').write('\n'.join(f'{i + 1}\n{f(a)} --> {f(b)}\n{um(l[c])}\n' for i, (a, b, l) in enumerate(zip(T, E, L))))
print(len(L), min(b - a for a, b in zip(T, E)), max(b - a for a, b in zip(T, E)), max(len(x) for l in L for y in l for x in um(y).split('\n')))
