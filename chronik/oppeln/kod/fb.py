# Facebook: the long version in 9:16 (same shot list, timeline and sound as the 16:9 film)
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vv, build
from ob import E, TOTAL, WD, K
OD = E + 'build_fb/'; os.makedirs(OD, exist_ok=True)
if __name__ == '__main__':
    st = build.starts()
    c = vv.shots(build.SH, st, TOTAL, OD); vv.xfade(c, OD + 'cut.mp4', TOTAL, OD); print('cut ok', flush=True)
    vv.finish(OD + 'cut.mp4', build.OUT + 'mix.m4a', WD, [], [(K(p) + 0.4, b, s) for p, b, s in build.LAB], TOTAL, OD, E + 'Oppeln_lang_9x16.mp4'); print('FB_DONE', flush=True)
