# Panther Shorts (9:16, German): Kursk, 200 to 10; the narration and the Documentary Show music start at once
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vv
from pt import E, run, norm
OD = E + 'build_ks/'; os.makedirs(OD, exist_ok=True)
WD = [(w, a, b) for w, a, b in json.load(open(E + 'ks/words.json'))]
TOTAL = WD[-1][2] + 1.0; TOK = [norm(w[0]) for w in WD]
def K(ph):
    if isinstance(ph, (int, float)): return float(ph)
    p = [norm(x) for x in ph.split()]; h = [k for k in range(len(TOK) - len(p) + 1) if TOK[k:k + len(p)] == p]
    assert len(h) == 1, (ph, len(h)); return WD[h[0]][1] - 0.15
I, V = 'img', 'vid'
SH = [(0, V, 'w5', 214.0), ('Er wartete auf einen einzigen', I, 31), ('44,8 Tonnen schwer', I, 14), ('die einen T-34 auf praktisch', V, 'w4', 1440.0),
      ('Doch schon beim Abladen', I, 3), ('Am 5. Juli 1943 begann', V, 'w3', 1276.0), ('Rund 200 Panther griffen', V, 'c15', 74.0),
      ('Schon am ersten Tag blieben', V, 'w3', 1096.0), ('Zwei Tage später rollten', V, 'c15', 140.0), ('Ein Panther nach dem anderen', V, 'w4', 1364.0),
      ('die meisten von der Seite', I, 25), ('Nach fünf Tagen waren', V, 'w3', 1312.0), ('Lange hieß es', I, 6),
      ('Doch ein Richtschütze', I, 24), ('Das eigentliche Problem war', V, 'w2', 613.0)]
vv.PAN.update({31: (.16, .52), 25: (.17, .80), 14: (.16, .84), 3: (.45, .84), 6: (.32, .62), 24: (.28, .55)})
vv.IMGCX.update({34: .45, 14: .42, 25: .45, 3: .7, 31: .32, 6: .45, 24: .35})
vv.CX.update({('w5', 214.0): .5, ('w4', 1440.0): .5, ('c15', 186.0): .45, ('c15', 157.0): .55, ('w3', 1276.0): .5, ('c15', 74.0): .6, ('w3', 1096.0): .45, ('c15', 140.0): .5,
              ('w4', 1364.0): .55, ('w3', 1312.0): .5, ('w2', 613.0): .45})
LAB = [('den Panther', 'PANTHER', 'Panzerkampfwagen V'), ('Am 5. Juli 1943 begann', 'KURSK', '5. Juli 1943'),
       ('Nach fünf Tagen waren', '200 → 10', 'einsatzbereite Panther')]
def starts():
    st = [K(s[0]) for s in SH]; st[0] = 0.0
    for a, b, s in zip(st, st[1:], SH[1:]): assert b > a + 2.0, (s, round(b - a, 2))
    return st
def sound(out):
    if os.path.exists(out): return
    fl = (f"[0]aformat=sample_rates=48000:channel_layouts=stereo,apad=whole_dur={TOTAL:.3f}[v];[1]atrim=0:{TOTAL:.3f},afade=t=out:st={TOTAL - 5:.3f}:d=5,aformat=sample_rates=48000:channel_layouts=stereo,volume=0.12[m];"
          "[v]asplit[v1][v2];[m][v2]sidechaincompress=threshold=0.03:ratio=5:attack=30:release=900[md];[v1][md]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    run(['ffmpeg', '-v', 'error', '-y', '-i', E + 'ks/vcut.wav', '-i', '/home/user/Brnkry/chronik/musik/documentary_show.mp3', '-filter_complex', fl, '-map', '[a]', '-t', f'{TOTAL:.3f}', '-c:a', 'aac', '-b:a', '192k', out])
if __name__ == '__main__':
    st = starts(); print('TOTAL', round(TOTAL, 1), flush=True)
    if 'check' in sys.argv:
        for s, a in zip(SH, st): print(round(a, 1), s)
        sys.exit()
    c = vv.shots(SH, st, TOTAL, OD); vv.xfade(c, OD + 'cut.mp4', TOTAL, OD); print('cut ok', flush=True)
    sound(OD + 'mix.m4a'); print('sound ok', flush=True)
    vv.finish(OD + 'cut.mp4', OD + 'mix.m4a', WD, [], vv.lab_times(LAB, st, K), TOTAL, OD, E + 'Panther_Shorts_DE.mp4'); print('KS_DONE', flush=True)
