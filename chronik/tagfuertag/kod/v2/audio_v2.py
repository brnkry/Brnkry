# Ton v2: neue Stimme mit Pausen, Musik ohne Anfangsstille, Schreibmaschine, Geigen-Riser bei Datumswechseln
# python3 audio_v2.py VOICE48.raw MUSIC48.raw SFXDIR OUTDIR DURATION
import sys, json, numpy as np, subprocess
sys.path.insert(0, __import__('os').path.dirname(__file__))
from tl import CUTS, OFF, N, T
sr = 48000
V, M, SFX, OUT, DUR = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5])
v = np.fromfile(V, np.float32)
parts = []; prev = 0
for c, p in CUTS:
    parts.append(v[int(prev*sr):int(c*sr)]); parts.append(np.zeros(int(p*sr), np.float32)); prev = c
parts.append(v[int(prev*sr):])
nv = np.concatenate(parts)
Ns = int(DUR*sr)
vv = np.zeros(Ns, np.float32); vv[int(OFF*sr):int(OFF*sr)+len(nv)] = nv[:Ns-int(OFF*sr)]
# Musik: Anfangsstille weg
m = np.fromfile(M, np.float32).reshape(-1, 2)
lvl = np.abs(m).max(1)
st = int(np.argmax(lvl > 0.003)); st = max(0, st - int(0.01*sr))
m = m[st:]
print('music start cut', st/sr)
# verlängern per Schnitt (bestes Korrelationsstück)
need = Ns
if len(m) < need:
    mono = m.mean(1); t2 = 98.3; best = None
    for L in np.arange(28.0, 32.0, 0.0005):
        a = mono[int(t2*sr):int(t2*sr)+sr//2]; b = mono[int((t2-L)*sr):int((t2-L)*sr)+sr//2]
        c = (a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum())
        if best is None or c > best[0]: best = (c, L)
    print('splice', best)
    L = best[1]; i2 = int(t2*sr); i1 = int((t2-L)*sr); xf = int(0.6*sr); r = np.linspace(0, 1, xf)[:, None]
    m = np.concatenate([m[:i2], m[i2:i2+xf]*(1-r) + m[i1:i1+xf]*r, m[i1+xf:]])
m = m[:Ns]
if len(m) < Ns: m = np.concatenate([m, np.zeros((Ns-len(m), 2), np.float32)])
fo = int(3*sr); m[-fo:] *= np.linspace(1, 0, fo)[:, None]
def load(f):
    return np.fromfile(f, np.float32)
# Schreibmaschine: Anschläge während das Zitat erscheint (0.5 .. 5.6 s)
tw = [load(f'{SFX}/tw3.raw')[:int(1.85*sr)], load(f'{SFX}/tw2.raw')[:int(0.95*sr)], load(f'{SFX}/tw1.raw')[:int(1.25*sr)], load(f'{SFX}/tw3.raw')[:int(1.2*sr)]]
xf = int(0.03*sr); seq = tw[0]
for p in tw[1:]:
    r = np.linspace(0, 1, xf); seq = np.concatenate([seq[:-xf], seq[-xf:]*(1-r) + p[:xf]*r, p[xf:]])
seq = seq[:int(5.1*sr)]; seq[-int(0.08*sr):] *= np.linspace(1, 0, int(0.08*sr))
fx = np.zeros(Ns, np.float32); fx[int(0.5*sr):int(0.5*sr)+len(seq)] += seq*0.18
# Geigen-Riser: Spitze auf den Datums-Puls
vio = load(f'{SFX}/vio1.raw')
env = np.convolve(vio**2, np.ones(2400)/2400, 'same'); pk = int(np.argmax(env))
vio = vio[:int(pk + 0.75*sr)]; vio[-int(0.5*sr):] *= np.linspace(1, 0, int(0.5*sr))**2
print('violin peak', pk/sr)
DATES = json.load(open(f'{OUT}/date_peaks.json'))
for tp in DATES:
    s = int(tp*sr) - pk
    a = max(0, s); b = min(Ns, s+len(vio))
    fx[a:b] += vio[a-s:b-s]*0.20
vv.tofile(f'{OUT}/voice.raw'); m.astype(np.float32).tofile(f'{OUT}/music.raw'); fx.tofile(f'{OUT}/fx.raw')
