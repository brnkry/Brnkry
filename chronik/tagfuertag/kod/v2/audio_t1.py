# Ton Intro + Tag 1: Stimmen (Intro mit kurzen Satzpausen, Tag 1 unverändert), Intro-Musik + Fortsetzung,
# Schreibmaschine Anschlag für Anschlag synchron zum Text, ruhiges Uhrticken bei Datumswechseln.
# python3 audio_t1.py VOICE_INTRO48 VOICE_TAG1_48 MUSIC_INTRO48(st) MUSIC_CONT48(st) SFXDIR TICK48 OUTDIR
import sys, numpy as np
sys.path.insert(0, __import__('os').path.dirname(__file__))
from tl import CUTS, OFF, N, quote_times, P0, TAG1_0, DUR
sr = 48000
VI, VT, MI, MC, SFX, TK, OUT = sys.argv[1:8]
Ns = int(DUR*sr)
def put(dst, src, t):
    i = int(round(t*sr)); j = min(len(dst), i+len(src))
    if j > i: dst[i:j] += src[:j-i]
# Stimme Intro mit Pausen
v = np.fromfile(VI, np.float32); parts = []; prev = 0
for c, p in CUTS:
    parts.append(v[int(prev*sr):int(c*sr)]); parts.append(np.zeros(int(p*sr), np.float32)); prev = c
parts.append(v[int(prev*sr):])
va = np.zeros(Ns, np.float32); put(va, np.concatenate(parts), OFF)
vb = np.zeros(Ns, np.float32); put(vb, np.fromfile(VT, np.float32), TAG1_0)
# Musik: Intro ab 0; Fortsetzung ab 104 s (ab 6 s ihres leisen Anfangs), überlappt das Intro-Ende
m = np.fromfile(MI, np.float32).reshape(-1, 2)
st = max(0, int(np.argmax(np.abs(m).max(1) > 0.003)) - int(0.01*sr)); m = m[st:]
ma = np.zeros((Ns, 2), np.float32); n = min(len(m), Ns); ma[:n] = m[:n]
mc = np.fromfile(MC, np.float32).reshape(-1, 2)
C0 = 104.0; mc = mc[int(6.0*sr):].copy(); fi = int(1.5*sr); mc[:fi] *= np.linspace(0, 1, fi)[:, None]
mb = np.zeros((Ns, 2), np.float32); i0 = int(C0*sr); n = min(len(mc), Ns-i0); mb[i0:i0+n] = mc[:n]
fo = int(2.5*sr); mb[Ns-fo:] *= np.linspace(1, 0, fo)[:, None]; ma[Ns-fo:] *= np.linspace(1, 0, fo)[:, None]
print('intro music ends at', round(len(m)/sr, 2), 'cont starts', C0)
# Schreibmaschine: einzelne Anschläge aus tw1
tw = np.fromfile(f'{SFX}/tw1.raw', np.float32)
hits = []
for o in [0.03, 0.155, 0.29, 0.415, 0.58, 0.71, 0.845, 0.97, 1.07, 1.185]:
    h = tw[int((o-0.006)*sr):int((o+0.085)*sr)].copy()
    h[-int(0.025*sr):] *= np.linspace(1, 0, int(0.025*sr)); h[:int(0.002*sr)] *= np.linspace(0, 1, int(0.002*sr))
    hits.append(h/np.abs(h).max())
fx = np.zeros(Ns, np.float32); rng = np.random.default_rng(11)
from tl import QUOTE
for li, ci, tc in quote_times():
    ch = QUOTE[li][ci]
    g = 0.35 if ch == ' ' else rng.uniform(0.75, 1.0)
    put(fx, hits[rng.integers(len(hits))]*g*0.10, tc - 0.004)
# Uhrticken bei Datumswechseln (Ziffern rollen von t0+0.53 bis t0+1.49)
tk = np.fromfile(TK, np.float32)[:int(1.3*sr)].copy(); f_ = int(0.25*sr); tk[-f_:] *= np.linspace(1, 0, f_)
tk /= np.abs(tk).max()
for t0 in (N(20.25)+0.15, N(53.40)+0.1, N(72.33)+0.15):
    put(fx, tk*0.22, t0 + 0.47)
for name, a in (('voice_a', va), ('voice_b', vb), ('music_a', ma), ('music_b', mb), ('fx', fx)):
    a.astype(np.float32).tofile(f'{OUT}/{name}.raw')
