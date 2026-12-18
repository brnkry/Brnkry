# Ton Woche 2: Stimmen (unbearbeitet, Pause für Titel und Tagestafeln), Intro-Musik (Steigerung endet vor dem Titel),
# Fortsetzung Musik A (nahtlose 80-s-Schleife 58.2 -> 138.2), Schreibmaschine (Zitat + Telegramme), Uhrticken pro Tag.
# python3 audio_w2.py RAWDIR OUTDIR    (RAWDIR: 48-kHz-float32-Dateien, mono außer Musik)
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tl_w2 import OFF, SPLIT8, N, TITLE0, TAG8_0, DAY0, DUR, ENDG, ENDS, QUOTE, quote_times, tcard_times, date_ticks
sr = 48000
R, OUT = sys.argv[1], sys.argv[2]
Ns = int(DUR*sr)
def rd(n, ch=1):
    x = np.fromfile(f'{R}/{n}.raw', np.float32)
    return x.reshape(-1, 2) if ch == 2 else x
def put(dst, src, t):
    i = int(round(t*sr)); j = min(len(dst), i+len(src))
    if j > i: dst[i:j] += src[:j-i]
# Stimmen: Intro bis SPLIT8 (Stille nach „Warschau.“), Tag 8 ab TAG8_0, Tage 9-14 nach den Tafeln
v = rd('w2_intro_tag08'); vo = np.zeros(Ns, np.float32); s = int(SPLIT8*sr)
put(vo, v[:s], OFF); put(vo, v[s:], TAG8_0)
for d in range(9, 15): put(vo, rd(f'w2_tag{d:02d}'), DAY0[d])
# Intro-Musik: Steigerung endet kurz vor dem Titel, Ausklang darunter
m = rd('intro_musik_2026-12-14', 2)
CLIMAX_END = 106.9
M0 = TITLE0 - 0.3 - CLIMAX_END                 # negativ: Musik beginnt mitten in der Datei
ma = np.zeros((Ns, 2), np.float32); st = int(-M0*sr); seg = m[st:].copy()
f = int(0.8*sr); seg[:f] *= np.linspace(0, 1, f)[:, None]
n = min(len(seg), Ns); ma[:n] = seg[:n]
f1, f2 = int((TITLE0-0.3)*sr), int((TITLE0+2.6)*sr); ma[f1:f2] *= np.linspace(1, 0, f2-f1)[:, None]; ma[f2:] = 0
# Musik A: Einsatz unter dem Titel, ruhige Schleife bis zum Schluss
mc = rd('devam_musik_A_2026-12-14', 2)
L0, L1, XF = 58.2, 138.2, 1.0
C0 = TITLE0 + 1.0
seq = mc[int(19.0*sr):int(L1*sr)].copy(); x = int(XF*sr)
while len(seq) < Ns - int(C0*sr):
    nxt = mc[int((L0-XF)*sr):int(L1*sr)].copy()
    seq[-x:] = seq[-x:]*np.linspace(1, 0, x)[:, None] + nxt[:x]*np.linspace(0, 1, x)[:, None]
    seq = np.concatenate([seq, nxt[x:]])
fi = int(1.2*sr); seq[:fi] *= np.linspace(0, 1, fi)[:, None]
mb = np.zeros((Ns, 2), np.float32); i0 = int(C0*sr); n = min(len(seq), Ns-i0); mb[i0:i0+n] = seq[:n]
e0, e1, e2 = int(ENDG*sr), int(ENDS*sr), int((DUR-0.1)*sr)
mb[e0:e1] *= np.linspace(1, 0.8, e1-e0)[:, None]; mb[e1:e2] *= np.linspace(0.8, 0, e2-e1)[:, None]; mb[e2:] = 0
print('intro music file offset', round(-M0, 2), 'cont starts', round(C0, 2))
# Schreibmaschine: einzelne Anschläge aus daktilo_3
tw = rd('daktilo_3'); hits = []
for o in [0.095, 0.157, 0.219, 0.311, 0.416, 0.518, 0.605, 0.666, 0.743, 0.841]:
    h = tw[int((o-0.006)*sr):int((o+0.055)*sr)].copy()
    h[-int(0.02*sr):] *= np.linspace(1, 0, int(0.02*sr)); h[:int(0.002*sr)] *= np.linspace(0, 1, int(0.002*sr))
    hits.append(h/np.abs(h).max())
fx = np.zeros(Ns, np.float32); rng = np.random.default_rng(11)
for li, ci, tc in quote_times():
    g = 0.35 if QUOTE[li][ci] == ' ' else rng.uniform(0.75, 1.0)
    put(fx, hits[rng.integers(len(hits))]*g*0.10, tc - 0.004)
for tc, ch in tcard_times():                    # Telegramme: leiser, Stimme läuft darüber
    g = 0.35 if ch == ' ' else rng.uniform(0.75, 1.0)
    put(fx, hits[rng.integers(len(hits))]*g*0.06, tc - 0.004)
# Uhrticken: ein Tick pro Tag, wenn die Ziffer einrastet
tk = rd('saat_tik_1')
def one(o):
    h = tk[int((o-0.01)*sr):int((o+0.17)*sr)].copy(); f_ = int(0.05*sr); h[-f_:] *= np.linspace(1, 0, f_)
    return h/np.abs(h).max()
TICK, TOCK = one(2.107), one(2.295)
for j, (tt, kind) in enumerate(date_ticks()):
    put(fx, (TICK if j % 2 == 0 else TOCK)*(0.22 if kind == 'tick' else 0.07), tt - 0.012)
vo.tofile(f'{OUT}/voice.raw'); (ma + mb).astype(np.float32).tofile(f'{OUT}/music.raw'); fx.tofile(f'{OUT}/fx.raw')
print('ok', DUR)
