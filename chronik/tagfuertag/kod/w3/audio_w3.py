# Ton Woche 3: Zitat (Schreibmaschine) mit Intro-Musik, Stimme direkt danach, Steigerung endet vor dem Titel,
# danach Fortsetzungsmusik B (ungerade Wochen B), kurze Lücken zwischen den Tagen, Schreibmaschine für die Tafeln, Uhrticken pro Tag.
# python3 audio_w3.py ASSETS SFXRAW OUTDIR   (ASSETS: chronik/tagfuertag/assets, SFXRAW: daktilo_3.raw, saat_tik_1.raw als 48-kHz-float32)
import sys, os, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tl_w3 import OFF, TITLE0, DAY0, DUR, ENDG, ENDS, QUOTE, quote_times, tcard_times, date_ticks
sr = 48000
A, R, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
Ns = int(DUR*sr)
def load(f, ch):
    b = subprocess.run(['ffmpeg', '-v', '0', '-i', f, '-ac', str(ch), '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(b, np.float32); return (x.reshape(-1, ch) if ch == 2 else x).copy()
def rd(n): return np.fromfile(f'{R}/{n}.raw', np.float32)
def put(dst, src, t):
    i = int(round(t*sr)); j = min(len(dst), i+len(src))
    if j > i: dst[i:j] += src[:j-i]
# Stimmen: Intro direkt nach dem Zitat, Tage nach den Tagestafeln
vo = np.zeros(Ns, np.float32)
put(vo, load(f'{A}/audio_w3/w3_intro.mp3', 1), OFF)
for d in range(15, 22): put(vo, load(f'{A}/audio_w3/w3_tag{d}.mp3', 1), DAY0[d])
# Intro-Musik: Steigerung (endet bei 106.9 s in der Datei) endet kurz vor dem Titel
m = load(f'{A}/musik/intro_musik_2026-12-14.mp3', 2); CL = 106.9
off = CL - (TITLE0 - 0.3); seg = m[int(off*sr):].copy()
f = int(0.8*sr); seg[:f] *= np.linspace(0, 1, f)[:, None]
ma = np.zeros((Ns, 2), np.float32); n = min(len(seg), Ns); ma[:n] = seg[:n]
f1, f2 = int((TITLE0-0.3)*sr), int((TITLE0+2.6)*sr); ma[f1:f2] *= np.linspace(1, 0, f2-f1)[:, None]; ma[f2:] = 0
# Musik B ab dem Titel, Schleife mit 1 s Überblendung
mc = load(f'{A}/musik/devam_musik_B_2026-12-14.mp3', 2)
C0 = TITLE0 + 1.0; i0 = int(C0*sr); need = Ns - i0; x = int(1.0*sr)
seq = mc.copy()
while len(seq) < need:
    nxt = mc.copy(); seq[-x:] = seq[-x:]*np.linspace(1, 0, x)[:, None] + nxt[:x]*np.linspace(0, 1, x)[:, None]; seq = np.concatenate([seq, nxt[x:]])
seq = seq[:need]; fi = int(1.2*sr); seq[:fi] *= np.linspace(0, 1, fi)[:, None]
mb = np.zeros((Ns, 2), np.float32); mb[i0:] = seq
e0, e1, e2 = int(ENDG*sr), int(ENDS*sr), int((DUR-0.1)*sr)
mb[e0:e1] *= np.linspace(1, 0.8, e1-e0)[:, None]; mb[e1:e2] *= np.linspace(0.8, 0, e2-e1)[:, None]; mb[e2:] = 0
print('intro music file offset', round(off, 2), 'B starts', round(C0, 2), 'B length', round(len(mc)/sr, 1))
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
for tc, ch in tcard_times():                    # Tafeln: leiser, Stimme läuft darüber
    g = 0.35 if ch == ' ' else rng.uniform(0.75, 1.0)
    put(fx, hits[rng.integers(len(hits))]*g*0.06, tc - 0.004)
# Uhrticken: wenn die Datumsziffer einrastet
tk = rd('saat_tik_1')
def one(o):
    h = tk[int((o-0.01)*sr):int((o+0.17)*sr)].copy(); f_ = int(0.05*sr); h[-f_:] *= np.linspace(1, 0, f_)
    return h/np.abs(h).max()
TICK, TOCK = one(2.107), one(2.295)
for j, (tt, kind) in enumerate(date_ticks()):
    put(fx, (TICK if j % 2 == 0 else TOCK)*(0.22 if kind == 'tick' else 0.07), tt - 0.012)
vo.tofile(f'{OUT}/voice.raw'); (ma + mb).astype(np.float32).tofile(f'{OUT}/music.raw'); fx.tofile(f'{OUT}/fx.raw')
print('ok', DUR)
