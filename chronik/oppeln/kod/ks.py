# Oppeln-Bronikowski Shorts (9:16): the short narration starts at once
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vv
from ob import E, U, XF, run, norm
OD = E + 'build_ks/'; os.makedirs(OD, exist_ok=True)
T1 = 0.0
WD = [(w, a + T1, b + T1) for w, a, b in json.load(open(E + 'ks/words.json'))]
TOTAL = WD[-1][2] + 2.6; TOK = [norm(w[0]) for w in WD]
def K(ph):
    if isinstance(ph, (int, float)): return float(ph)
    p = [norm(x) for x in ph.split()]; h = [k for k in range(len(TOK) - len(p) + 1) if TOK[k:k + len(p)] == p]
    assert h, ph; return WD[h[0]][1] - 0.15
def t(m): a, b = m.split(':'); return int(a) * 60 + float(b)
I, V = 'img', 'vid'
SH = [(0, V, '722', t('7:32')), ('Es war der einzige', V, '719', t('11:56')), ('Die Panzer führte ein', I, 0), ('Sein Name war', I, 18),
      ('1936 gewann er in', I, 10), ('Gold mit der deutschen', I, 27), ('Dann wurde aus dem', V, '725', t('3:30')), ('Er kämpfte vor Stalingrad', V, '642', t('4:00')),
      ('1944 führte er das', I, 24), ('Im Mai fragte ihn', I, 4), ('Seine Antwort soll nur', I, 5), ('Am D-Day durften', V, '722', t('4:02')),
      ('Erst am Nachmittag konnten', V, '719', t('14:34')), ('Am Abend erreichten Panzergrenadiere', V, '719', t('4:54')), ('Dann flogen Hunderte', I, 17),
      ('und die Deutschen zogen', V, '719', t('8:31')), ('Die Chance war vorbei', V, '719', t('14:40')), ('Nach dem Krieg kehrte', V, '718', t('1:12')),
      ('und trainierte 1964', I, 22)]
LAB = [('Sein Name war', 'OPPELN-BRONIKOWSKI', 'Olympiasieger 1936'), ('Gold mit der deutschen', 'OLYMPIA 1936', 'Gold im Dressurreiten'),
       ('Am D-Day durften', 'D-DAY', '6. Juni 1944')]
def starts():
    st = [K(s[0]) for s in SH]; st[0] = 0.0
    for a, b, s in zip(st, st[1:], SH[1:]): assert b > a + 2.0, (s, round(b - a, 2))
    return st
def sound(out):
    if os.path.exists(out): return
    fl = (f"[0]aformat=sample_rates=48000:channel_layouts=stereo[v];[1]atrim=0:{TOTAL:.3f},afade=t=in:d=1.5,afade=t=out:st={TOTAL - 3:.3f}:d=3,aformat=sample_rates=48000:channel_layouts=stereo,volume=0.14[m];"
          "[v]asplit[v1][v2];[m][v2]sidechaincompress=threshold=0.03:ratio=5:attack=30:release=900[md];[v1][md]amix=inputs=2:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    run(['ffmpeg', '-v', 'error', '-y', '-i', E + 'ks/vcut.wav', '-ss', '20', '-i', U + 't1/musik.mp3', '-filter_complex', fl, '-map', '[a]', '-t', f'{TOTAL:.3f}', '-c:a', 'aac', '-b:a', '192k', out])
if __name__ == '__main__':
    st = starts(); print('TOTAL', round(TOTAL, 1), flush=True)
    if 'check' in sys.argv: sys.exit()
    c = vv.shots(SH, st, TOTAL, OD); vv.xfade(c, OD + 'cut.mp4', TOTAL, OD); print('cut ok', flush=True)
    sound(OD + 'mix.m4a'); print('sound ok', flush=True)
    vv.finish(OD + 'cut.mp4', OD + 'mix.m4a', WD, [], [(K(p) + 0.4, b, s) for p, b, s in LAB], TOTAL, OD, E + 'Oppeln_Shorts_DE.mp4'); print('KS_DONE', flush=True)
