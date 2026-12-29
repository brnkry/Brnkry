"""Dublaj sesi ve altyazılar: python3 dublaj.py de|en|es|pt
Girdi: carius/zeilen.txt (DE|EN|ES|PT, satır başına bir altyazı), carius/stimme_jon_{l}.mp3, $WZ/wz_{medium|en|es|pt}.json (kelime, başlangıç, son).
Çıktı: $KG/{l}_stimme.wav (filmle aynı uzunluk) ve carius/untertitel/*.srt. Her cümle Almanca karşılığının başladığı saniyede başlar; sığmayan cümlenin önce iç durakları kısalır, sonra ffmpeg atempo (WSOLA) ile hızlanır (rubberband robotik yapıyor, kullanılmaz)."""
import json, re, subprocess, difflib, os, sys, numpy as np, unicodedata
l = sys.argv[1]; HIER = os.path.dirname(os.path.abspath(__file__)); D = os.environ.get('FILM', HIER + '/../../carius') + '/'; KG = os.environ.get('KG', '/dev/shm/an/ton'); WZ = os.environ['WZ'] + '/'; U = D + 'untertitel/'; sr = 48000; LUFT = .16; SON = float(os.environ.get('SON', '107.0')); ENDE = SON - .75; os.makedirs(U, exist_ok=True)
R = [x.strip().split('|') for x in open(D + 'zeilen.txt') if x.strip()]; NR = {'de': 0, 'en': 1, 'es': 2, 'pt': 3}
n = lambda s: re.sub(r'[^\w]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
def lade(l): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{D}stimme_jon_{l}.mp3', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout, 'f4').copy()
def rms(x, w=960): return np.sqrt(np.convolve(x ** 2, np.ones(w) / w, 'same'))
def worte(l):
    """Wörter des Textes mit Zeiten aus der Erkennung; danach Satzanfänge an der Pause im Ton geschärft"""
    L = [r[NR[l]].split() for r in R]; T = [w for x in L for w in x]; W = [w for w in json.load(open(WZ + 'wz_%s.json' % ('medium' if l == 'de' else l))) if n(w[0])]
    ta, te = [None] * len(T), [None] * len(T); yan = []
    for o, i0, i1, j0, j1 in difflib.SequenceMatcher(None, [n(x) for x in T], [n(x[0]) for x in W], autojunk=False).get_opcodes():
        if o == 'equal':
            for q in range(i1 - i0): ta[i0 + q], te[i0 + q] = W[j0 + q][1:3]
        else:
            yan.append((' '.join(T[i0:i1]), ' '.join(x[0] for x in W[j0:j1])))
            if o == 'replace': ta[i0] = W[j0][1]; te[i1 - 1] = W[j1 - 1][2]
    for a in (ta, te): x = [i for i, v in enumerate(a) if v is not None]; a[:] = list(np.interp(range(len(T)), x, [a[i] for i in x]))
    A = lade(l); e = rms(A); s = np.percentile(e, 80) * .06; k = 0; an = []
    for i, x in enumerate(L):
        if i and L[i - 1][-1][-1] in '.!?:':       # Satzanfang: Ende der längsten Pause in der Nähe
            a, b = int(max(0, ta[k] - .75) * sr), int((ta[k] + .55) * sr); q = np.r_[0, (e[a:b] < s).astype(int), 0]; d = np.diff(q); g = list(zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0])); g = [y for y in g if y[1] < b - a - 1 and y[1] - y[0] > .05 * sr]
            if g: y = max(g, key=lambda y: y[1] - y[0]); neu = (a + y[1]) / sr; an.append((round(ta[k], 2), round(neu, 2))); ta[k] = neu
        k += len(x)
    return L, T, ta, te, A, e, s, yan, an
Ld, Td, tad, ted, Ad, ed, sd, yd, and_ = worte('de'); k = 0; DS = []
for x in Ld: DS.append(tad[k]); k += len(x)
DS[0] = 0.
f_ = lambda t: '%02d:%02d:%02d,%03d' % (t // 3600, t % 3600 // 60, t % 60, round(t % 1 * 1000) % 1000)
def um(s):
    if len(s) <= 43: return s
    w = s.split(); i = min(range(1, len(w)), key=lambda i: abs(len(' '.join(w[:i])) - len(' '.join(w[i:])))); return ' '.join(w[:i]) + '\n' + ' '.join(w[i:])
def srt(name, L, B):
    E = [min(b - .04, a + max(1.4, len(' '.join(x)) * .085)) for a, b, x in zip(B, B[1:] + [SON - .3], L)]; open(U + name, 'w').write('\n'.join(f'{i + 1}\n{f_(a)} --> {f_(b)}\n{um(" ".join(x))}\n' for i, (a, b, x) in enumerate(zip(B, E, L))))
    print(name, 'en kısa %.2f sn' % min(b - a for a, b in zip(B, E)), 'en çok işaret/sn %.1f' % max(len(' '.join(x)) / (b - a) for a, b, x in zip(B, E, L)))
if l == 'de':
    print('de eşleşmeyen:', yd); print('Satzanfänge (Erkennung, geschärft):', and_); json.dump(DS, open(KG + '/satz_de.json', 'w'))
    srt('captions.de_DE.srt', Ld, DS); srt('captions.en_US.srt', [r[1].split() for r in R], DS); sys.exit()
L, T, ta, te, A, e, SES, yan, an = worte(l); print(l, 'eşleşmeyen:', yan)
st = []; k = 0      # Blöcke: Satzanfang in beiden Sprachen
for i, x in enumerate(L):
    if i == 0 or (L[i - 1][-1][-1] in '.!?' and Ld[i - 1][-1][-1] in '.!?'): st.append((i, k))
    k += len(x)
S = [(i, w, (st[q + 1][1] if q + 1 < len(st) else len(T)), DS[i], DS[st[q + 1][0]] if q + 1 < len(st) else ENDE) for q, (i, w) in enumerate(st)]
def kes(w):
    if w == 0: return 0
    if w >= len(T): return len(A)
    i, j = int(max(te[w - 1] - .12, ta[w] - .9) * sr), int((ta[w] + .05) * sr); return i + int(np.argmin(e[i:j]))
def hiz(x, r): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-', '-af', f'atempo={r:.4f}', '-f', 'f32le', '-'], input=x.astype('f4').tobytes(), capture_output=True).stdout, 'f4').copy()
def kisalt(g, hedef):   # Pausen im Satz höchstens bis .24 s kürzen
    r = rms(g) < SES; cut = []; i = 0
    while i < len(r):
        if r[i]:
            j = i
            while j < len(r) and r[j]: j += 1
            if j - i > .24 * sr and i > 0 and j < len(r): cut.append((i, j))
            i = j
        else: i += 1
    cut.sort(key=lambda c: c[0] - c[1]); weg = []; fazla = len(g) - hedef
    for a, b in cut:
        if fazla <= 0: break
        d = min(b - a - int(.24 * sr), int(fazla)); m = (a + b) // 2; weg.append((m - d // 2, m - d // 2 + d)); fazla -= d
    for a, b in sorted(weg)[::-1]: f = 240; p, q = g[:a].copy(), g[b:].copy(); p[-f:] *= np.linspace(1, 0, f); q[:f] *= np.linspace(0, 1, f); g = np.concatenate([p, q])
    return g, sorted(weg)
G = []
for i, a, b, ziel, naechst in S:
    i0, i1 = kes(a), kes(b); g = A[i0:i1].copy(); r_ = np.nonzero(e[i0:i1] > SES)[0]; v, h = max(0, r_[0] - int(.03 * sr)), min(len(g), r_[-1] + int(.10 * sr)); g = g[v:h]; g, weg = kisalt(g, (naechst - ziel - LUFT) * sr); G.append([g, weg, i0 + v])
N = len(S); LG = np.array([len(g[0]) / sr for g in G]); zi = np.array([x[3] for x in S]); platz = np.r_[zi[1:], ENDE] - zi - LUFT
rq = np.maximum(1, LG / platz); nb = np.maximum(np.r_[rq[1:], 1], np.r_[1, rq[:-1]]); rq = np.maximum(rq, 1 + .45 * (nb - 1))      # Nachbarsätze mildern den Tempounterschied
o = np.zeros(int(SON * sr), 'f4'); zt = [0.] * len(T); rap = []
for q, (i, a, b, ziel, naechst) in enumerate(S):
    g, weg, i0 = G[q]; start = max(0., zi[q] - .03); r = float(rq[q])
    if r > 1.005: g = hiz(g, r)
    else: r = 1.
    f = 240; g[:f] *= np.linspace(0, 1, f); g[-f:] *= np.linspace(1, 0, f); p = int(start * sr); g = g[:len(o) - p]; o[p:p + len(g)] += g; cur = start + len(g) / sr
    for w in range(a, b): d = ta[w] * sr - i0; d -= sum(min(max(0, d - x), y - x) for x, y in weg); zt[w] = start + max(0, d) / sr / r
    rap.append((ziel, r, (zi[q + 1] if q + 1 < N else ENDE) - cur, ' '.join(T[a:b])[:60]))
for x in rap:
    if x[1] > 1.10 or x[2] > 1.4: print('  %6.1f hız %.2f boşluk %.2f  %s' % x)
print(l, 'blok', len(rap), '| hızlanan', sum(x[1] > 1.005 for x in rap), 'en çok %.2f' % max(x[1] for x in rap), '| ara %.2f ile %.2f' % (min(x[2] for x in rap), max(x[2] for x in rap)), '| son %.2f' % cur, '| ham %.1f sn' % (len(A) / sr))
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-', f'{KG}/{l}_stimme.wav'], input=o.tobytes())
k = 0; B = []
for x in L: B.append(zt[k]); k += len(x)
srt('dublaj.%s.srt' % {'en': 'en_US', 'es': 'es_LA', 'pt': 'pt_BR'}[l], L, B); json.dump([[w, round(z, 2)] for w, z in zip(T, zt)], open(f'{KG}/{l}_worte.json', 'w'), ensure_ascii=False)
