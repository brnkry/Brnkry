"""Zusammenbau des Films: Szenen, Uebergaenge, Schrift, Filmlook.

  python film.py bilder AUS SPALTEN BREITE t1 t2 ...      Pruefbilder auf einem Bogen
  python film.py lauf AUS.mp4 von bis [breite] [crf]      Abschnitt (s) rechnen, 4 Prozesse
"""
import sys, os, subprocess, time, bisect, cv2, numpy as np
from motor import *
from uebergang import ALLE
from szenen import SEG, UE, TEXTE

VON = [s['von'] for s in SEG]


def bild(n, roh=False):
    t = n / F; i = max(0, bisect.bisect_right(VON, t + 1e-6) - 1); u = None
    for j in (i, i + 1):
        x = UE.get(j)
        if x and x['von'] <= t < x['von'] + x['dauer']: u = (j, x)
    if u:
        j, x = u; a = SEG[j - 1]['f'](t); b = SEG[j]['f'](max(t, SEG[j]['von'])); p = (t - x['von']) / x['dauer']; y = dict(x, zA=a[1], zB=b[1], t=t, seed=x.get('seed', j))
        for k in ('a', 'b', 'c', 'g'):                                     # Angaben, die erst im Bild feststehen
            if callable(y.get(k)): y[k] = y[k](a, b, t)
        im = ALLE[x['art']](f32(a[0]), f32(b[0]), p, y); m = ss((p - x.get('sm', .3)) / .4); z = a[1] * (1 - m) + b[1] * m; st = (SEG[j - 1]['stil'], SEG[j]['stil'], m)
    else: a = SEG[i]['f'](t); im, z, st = f32(a[0]), a[1], SEG[i]['stil']
    for a, e, f in TEXTE:
        if a <= t < e: im = f(im, z, t)
    return aus(look(im, st, n, **SEG[i].get('look', {})))


def _eins(t, br): im = bild(int(round(t * F))); im = cv2.resize(im, (br, br * 9 // 16), interpolation=3); cv2.putText(im, f'{t:.2f}', (8, 26), 0, .7, (0, 0, 0), 4); cv2.putText(im, f'{t:.2f}', (8, 26), 0, .7, (255, 255, 255), 1); return im


def bogen(aus_, sp, br, T):
    """Pruefbilder, auf mehrere Prozesse verteilt (zusammenhaengende Zeiten bleiben beieinander)"""
    import multiprocessing as mp
    a = time.time(); np_ = min(int(os.environ.get('PROZ', '3')), len(T))
    with mp.Pool(np_) as pool: R = pool.starmap(_eins, [(t, br) for t in T], chunksize=max(1, -(-len(T) // np_)))
    while len(R) % sp: R.append(R[0] * 0)
    assert cv2.imwrite(aus_, np.vstack([np.hstack(R[i:i + sp]) for i in range(0, len(R), sp)]), [1, 88]), aus_; print(f'{len(T)} Bilder, {time.time() - a:.0f} s')


def lauf(aus_, a, e, br=1920, crf=14):
    """Stueck a..e (Bildnummern) rechnen und kodieren"""
    hh = br * 9 // 16; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{br}x{hh}', '-r', '25', '-i', '-', '-an', '-c:v', 'libx264', '-preset', 'veryfast' if br < 1900 else 'medium', '-threads', '1', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-g', '50', '-bf', '2', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', aus_], stdin=subprocess.PIPE)
    for n in range(a, e): im = bild(n); p.stdin.write((im if br == 1920 else cv2.resize(im, (br, hh), interpolation=3)).tobytes())
    p.stdin.close(); assert p.wait() == 0


if __name__ == '__main__':
    a = sys.argv
    if a[1] == 'bilder': bogen(a[2], int(a[3]), int(a[4]), [float(x) for x in a[5:]])
    elif a[1] == 'stueck': lauf(a[2], int(a[3]), int(a[4]), int(a[5]), int(a[6]))
    elif a[1] == 'lauf':                                                    # kurze Stuecke, von 4 Prozessen abgearbeitet
        fe = [s['sid'] for s in SEG if s['sid'] != 'foto' and s['bis'] > float(a[3]) and s['von'] < float(a[4]) and not os.path.exists(f"{V}/{s['sid']}.json")]; assert not fe, ('fehlen noch', fe)
        v, e = int(round(float(a[3]) * F)), int(round(float(a[4]) * F)); br = a[5] if len(a) > 5 else '1920'; crf = a[6] if len(a) > 6 else '14'; L = int(os.environ.get('STUECK', '100')); d = a[2] + '.teile/'; os.makedirs(d, exist_ok=True); J = [(k, min(k + L, e)) for k in range(v, e, L)]; P, fertig, t0 = [], 0, time.time(); offen = J[:]; NPR = int(os.environ.get('PROZ', '4'))
        while offen or P:
            while offen and len(P) < NPR: j = offen.pop(0); P.append((j, subprocess.Popen([sys.executable, __file__, 'stueck', f'{d}{j[0]:05d}.tmp.mp4', str(j[0]), str(j[1]), br, crf])))
            time.sleep(.3)
            for q in P[:]:
                if q[1].poll() is None: continue
                assert q[1].returncode == 0, q[0]; os.replace(f'{d}{q[0][0]:05d}.tmp.mp4', f'{d}{q[0][0]:05d}.mp4'); P.remove(q); fertig += q[0][1] - q[0][0]; print(f'{fertig}/{e - v} Bilder, {time.time() - t0:.0f} s', flush=True)
        open(d + 'liste.txt', 'w').write(''.join(f"file '{d}{j[0]:05d}.mp4'\n" for j in J)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', d + 'liste.txt', '-c', 'copy', '-movflags', '+faststart', a[2]], check=True); print('fertig', a[2])
