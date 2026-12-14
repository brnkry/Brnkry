# Ton Intro + Tag 1-4: Stimmen (Intro mit kurzen Satzpausen, Tage unverändert, Pausen für die Tagestafeln),
# Intro-Musik (Steigerung endet vor „Der Zweite Weltkrieg hat begonnen“) + Fortsetzung (nahtlose 80-s-Schleife),
# Schreibmaschine Anschlag für Anschlag synchron zum Text, ein Uhrticken pro Tag synchron zu den rollenden Ziffern.
# python3 audio_t1.py VOICE_INTRO48 VOICE_TAG1_48 VOICE_TAG2_4_48 VOICE_TAG5_7_48 MUSIC_INTRO48(st) MUSIC_CONT48(st) SFXDIR TICK48 OUTDIR WORDS_INTRO WORDS_T1 WORDS_T2 WORDS_T5
# Atemgeräusche zwischen den Wörtern werden um 12 dB abgesenkt (weich, nie in Wörter hinein).
import sys, numpy as np
sys.path.insert(0, __import__('os').path.dirname(__file__))
from tl import CUTS, OFF, N, quote_times, P0, TAG1_0, DUR, T2, SPL1, SPL2, date_ticks, VOICE_END, T3, SPL3, SPL4, SPL5, ENDG, ENDS, ENDTV
sr = 48000
VI, VT, V2, V5, MI, MC, SFX, TK, OUT = sys.argv[1:10]
WJ = sys.argv[10:14]
import json
def words(p):
    w = json.load(open(p)); out = []
    for x in w:
        nums = [y for y in x if not isinstance(y, str)]; out.append((float(nums[0]), float(nums[1])))
    return sorted(out)
def debreath(v, wp):
    ws = words(wp); g = np.ones(len(v), np.float32); f = int(0.03*sr)
    for (a0, a1), (b0, b1) in zip(ws, ws[1:]):
        s0, s1 = a1 + 0.07, b0 - 0.07
        if s1 - s0 < 0.12: continue
        i, j = int(s0*sr), int(s1*sr)
        seg = v[i:j]
        if not len(seg) or 20*np.log10(np.sqrt((seg**2).mean()) + 1e-9) < -58: continue
        k = 10**(-12/20)
        g[i:j] = np.minimum(g[i:j], k)
        g[i:i+f] = np.minimum(g[i:i+f], np.linspace(1, k, f)); g[j-f:j] = np.minimum(g[j-f:j], np.linspace(k, 1, f))
    return v*g
Ns = int(DUR*sr)
def put(dst, src, t):
    i = int(round(t*sr)); j = min(len(dst), i+len(src))
    if j > i: dst[i:j] += src[:j-i]
# Stimme Intro mit Pausen
v = debreath(np.fromfile(VI, np.float32), WJ[0]); parts = []; prev = 0
for c, p in CUTS:
    seg = v[int(prev*sr):int(c*sr)].copy(); f = int(0.012*sr)   # weiche Schnitte, keine Klicks
    if prev > 0: seg[:f] *= np.linspace(0, 1, f)
    seg[-f:] *= np.linspace(1, 0, f)
    parts.append(seg); parts.append(np.zeros(int(p*sr), np.float32)); prev = c
parts.append(v[int(prev*sr):])
va = np.zeros(Ns, np.float32); put(va, np.concatenate(parts), OFF)
vb = np.zeros(Ns, np.float32); put(vb, debreath(np.fromfile(VT, np.float32), WJ[1]), TAG1_0)
# Tag 2-4: an den Tagesgrenzen auseinander (Pause für die Tafel)
v2 = debreath(np.fromfile(V2, np.float32), WJ[2]); vc = np.zeros(Ns, np.float32)
for s0, s1 in ((0, SPL1), (SPL1, SPL2), (SPL2, len(v2)/sr)):
    put(vc, v2[int(s0*sr):int(s1*sr)], T2(s0))
# Tag 5-7: Tagesgrenzen + Pause vor „Am nächsten Morgen“
v5 = debreath(np.fromfile(V5, np.float32), WJ[3])
for s0, s1 in ((0, SPL3), (SPL3, SPL4), (SPL4, SPL5), (SPL5, len(v5)/sr)):
    put(vc, v5[int(s0*sr):int(s1*sr)], T3(s0))
# Musik 1: die Steigerung endet kurz vor „Der Zweite Weltkrieg …“ (Stimme 89.02 s), Ausklang darunter, dann weg
m = np.fromfile(MI, np.float32).reshape(-1, 2)
st = max(0, int(np.argmax(np.abs(m).max(1) > 0.003)) - int(0.01*sr)); m = m[st:]
CLIMAX_END = 106.9                       # Ende der Steigerung in der Intro-Musik (Pegelabfall)
M0 = N(89.02) - 0.25 - CLIMAX_END        # Einsatz der Intro-Musik
ma = np.zeros((Ns, 2), np.float32); i0 = int(M0*sr); n = min(len(m), Ns-i0); ma[i0:i0+n] = m[:n]
f1, f2 = int((VOICE_END-0.6)*sr), int((VOICE_END+1.4)*sr); ma[f1:f2] *= np.linspace(1, 0, f2-f1)[:, None]; ma[f2:] = 0
# Musik 2: setzt nach „begonnen“ ein und läuft als ruhige Schleife weiter (57.7 -> 137.7 s passt nahtlos)
mc = np.fromfile(MC, np.float32).reshape(-1, 2)
L0, L1, XF = 57.7, 137.7, 1.0
C0 = VOICE_END + 0.1
seq = mc[int(19.0*sr):int(L1*sr)].copy()
x = int(XF*sr)
while len(seq) < Ns - int(C0*sr):
    nxt = mc[int((L0-XF)*sr):int(L1*sr)].copy()
    seq[-x:] = seq[-x:]*np.linspace(1, 0, x)[:, None] + nxt[:x]*np.linspace(0, 1, x)[:, None]
    seq = np.concatenate([seq, nxt[x:]])
fi = int(1.2*sr); seq[:fi] *= np.linspace(0, 1, fi)[:, None]
mb = np.zeros((Ns, 2), np.float32); i0 = int(C0*sr); n = min(len(seq), Ns-i0); mb[i0:i0+n] = seq[:n]
# Schluss: unter dem Globus etwas zurück, mit der Bildröhre aus
e0, e1, e2 = int(ENDG*sr), int(ENDTV*sr), int((ENDTV+0.35)*sr)
mb[e0:e1] *= np.linspace(1, 0.7, e1-e0)[:, None]; mb[e1:e2] *= np.linspace(0.7, 0, e2-e1)[:, None]; mb[e2:] = 0
print('intro music at', round(M0, 2), 'cont starts', round(C0, 2))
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
# Uhrticken: ein Tick pro Tag, genau wenn die Ziffer einrastet; viele Tage: leises schnelles Durchlaufen, Tick am Ende
tk = np.fromfile(TK, np.float32)
def one(o):
    h = tk[int((o-0.01)*sr):int((o+0.26)*sr)].copy(); f_ = int(0.08*sr); h[-f_:] *= np.linspace(1, 0, f_)
    return h/np.abs(h).max()
TICK, TOCK = one(0.06), one(0.41)
for j, (tt, kind) in enumerate(date_ticks()):
    put(fx, (TICK if j % 2 == 0 else TOCK)*(0.22 if kind == 'tick' else 0.07), tt - 0.012)
# Bildröhre aus: kurzes, leises Absinken (Hochton + Knacken + Rauschen)
rng2 = np.random.default_rng(5); L = int(0.5*sr); tt_ = np.arange(L)/sr
tone = np.sin(2*np.pi*np.cumsum(np.linspace(9000, 2500, L))/sr)*np.exp(-tt_*7)*0.035
noise = rng2.normal(0, 1, L).astype(np.float32)*np.exp(-tt_*14)*0.05
click = np.zeros(L, np.float32); click[:int(0.004*sr)] = np.hanning(int(0.008*sr))[:int(0.004*sr)]*0.25
put(fx, (tone + noise + click).astype(np.float32), ENDTV)
for name, a in (('voice_a', va), ('voice_b', vb), ('voice_c', vc), ('music_a', ma), ('music_b', mb), ('fx', fx)):
    a.astype(np.float32).tofile(f'{OUT}/{name}.raw')
