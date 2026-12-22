# Altyazı: python3 srt.py words.json zeilen.txt OUTDIR (zaman: Almanca sesin kelimeleri)
import json, sys, textwrap
D = json.load(open(sys.argv[1])); S = []; c = []
for i, (a, b, w) in enumerate(D):
    c.append((a, b, w))
    if w[-1] in '.?!' and not (w[:-1].isdigit() and i + 1 < len(D) and D[i + 1][2][0].islower()): S.append(c); c = []
cue = []; used = []
for l in open(sys.argv[2], encoding='utf8').read().strip().split('\n'):
    n, de, en = l.split('#'); r = [int(x) for x in n.split('-')]; ws = sum((S[i] for i in range(r[0], r[-1] + 1)), []); used += range(r[0], r[-1] + 1)
    de, en = de.split('|'), en.split('|'); assert len(de) == len(en), n
    tot = sum(len(x) for x in de); W = sum(len(x[2]) + 1 for x in ws); cut = [0]; acc = 0
    for x in de[:-1]:
        acc += len(x) / tot; pos = 0; best = min(range(1, len(ws)), key=lambda j: abs(sum(len(q[2]) + 1 for q in ws[:j]) / W - acc) - (.03 if ws[j - 1][2][-1] in ',.' else 0)); cut.append(best)
    cut.append(len(ws))
    for i in range(len(de)): cue.append([ws[cut[i]][0], ws[cut[i + 1] - 1][1], de[i], en[i], ws[cut[i]][2]])
assert used == list(range(len(S)))
for i, q in enumerate(cue):
    nx = cue[i + 1][0] if i + 1 < len(cue) else q[1] + 1.5; q[1] = min(max(q[1] + .5, q[0] + 1.3), nx - .04)
f = lambda t: '%02d:%02d:%02d,%03d' % (t // 3600, t // 60 % 60, t % 60, round(t % 1 * 1000) % 1000)
for k, nm in ((2, 'captions.de.srt'), (3, 'captions.en_US.srt')):
    o = ''
    for i, q in enumerate(cue):
        L = q[k]; ls = [L]
        if len(L) > 42: j = min((p for p in range(len(L)) if L[p] == ' '), key=lambda p: abs(p - len(L) / 2)); ls = [L[:j], L[j + 1:]]
        if max(map(len, ls)) > 47: print('uzun', k, i, ls)
        cps = len(L) / (q[1] - q[0]);
        if cps > 21: print('hızlı', nm, i, round(cps, 1), L)
        o += f'{i + 1}\n{f(q[0])} --> {f(q[1])}\n' + '\n'.join(ls) + '\n\n'
    assert '—' not in o and '–' not in o; open(f'{sys.argv[3]}/{nm}', 'w', encoding='utf8').write(o)
print(len(cue), 'satır, son', cue[-1][1]); [print(q[0], q[4], '|', q[2][:28]) for q in cue if q[4].lower().strip(',.')[:4] != q[2].strip('„').lower()[:4]]
