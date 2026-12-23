# Übersetzte Untertitel: eine Zeile je Cue, Zeiten aus der englischen SRT. python3 srt_uebersetzung.py
import re, os
U = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'untertitel')
en = [b.split('\n') for b in open(f'{U}/captions.en_US.srt', encoding='utf-8').read().strip().split('\n\n')]
def sec(t): h, m, s = t.replace(',', '.').split(':'); return int(h)*3600+int(m)*60+float(s)
def wrap(t):
    if len(t) <= 42: return t
    ks = [m.start() for m in re.finditer(' ', t)]
    k = min(ks, key=lambda i: max(i, len(t)-i-1) - (4 if t[i-1] in ',;:.' else 0))
    return t[:k] + '\n' + t[k+1:]
for q, out in (('es', 'es_LA'), ('pt', 'pt_BR')):
    z = open(f'{U}/{q}.txt', encoding='utf-8').read().strip().split('\n')
    assert len(z) == len(en), (q, len(z), len(en))
    o = []
    for i, (b, t) in enumerate(zip(en, z)):
        assert '—' not in t and '–' not in t
        a, e = map(sec, b[1].split(' --> ')); w = wrap(t)
        if len(t)/(e-a) > 21 or max(map(len, w.split('\n'))) > 47: print(q, i+1, round(len(t)/(e-a), 1), max(map(len, w.split('\n'))), t)
        o.append(f'{i+1}\n{b[1]}\n{w}\n')
    open(f'{U}/captions.{out}.srt', 'w', encoding='utf-8').write('\n'.join(o))
    print(out, len(o))
