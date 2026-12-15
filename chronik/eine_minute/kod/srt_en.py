# English subtitles for "Eine Minute vor ... Folge 1: Hindenburg", one cue per German sentence, timed with hindenburg.py's timeline.
# python3 srt_en.py ARCH_MP4 AUDDIR OUT_SRT
import sys
ARCH, AUDD, OUTS = sys.argv[1:4]
sys.argv = ['x', ARCH, AUDD, 'a', 'b', 'c', 'd', '/tmp/x', 'o']
exec(open(__file__.replace('srt_en.py', 'hindenburg.py')).read().split('# ---------- Einstellungen')[0])
EN = ["Lakehurst, New Jersey, May 6, 1937, 7:24 p.m.", "One minute left.",
 "Above the landing field floats the largest airship in the world, the Hindenburg, 245 metres long, almost as long as the Titanic.",
 "She is more than twelve hours late, held up by headwinds and thunderstorms.",
 "There are 97 people on board, 36 passengers and 61 crew.",
 "Many stand at the windows and wave to their families down on the field.",
 "The ship is not filled with helium but with hydrogen, because the USA does not export helium.",
 "The mooring lines drop onto the wet ground, the ground crew grabs them.",
 "A radio reporter, Herbert Morrison, is recording the landing for his station.",
 "Ten seconds left.", "At the stern, just ahead of the upper fin, a light flickers.",
 "Then the stern is in flames.", "In about half a minute the Hindenburg burns out and sinks to the ground.",
 "35 people on board die, and one man of the ground crew.", "62 survive, many jump from the windows.",
 "Morrison's recording captures the line: Oh, the humanity.",
 "That evening ends the era of the great passenger airships."]
s, cur = [], []
for w in WS:
    cur.append(w)
    if w['text'].endswith(('.', '?')) and not w['text'][:-1].isdigit(): s.append(cur); cur = []
assert len(s) == len(EN), len(s)
def ts(t): h = int(t // 3600); m = int(t % 3600 // 60); x = t % 60; return ('%02d:%02d:%06.3f' % (h, m, x)).replace('.', ',')
out = []
for k, (c, en) in enumerate(zip(s, EN)):
    a = max(0.2, V(c[0]['start'])); b = V(c[-1]['end']) + 0.3
    if k + 1 < len(s): b = min(b, V(s[k + 1][0]['start']) - 0.04)
    out.append('%d\n%s --> %s\n%s\n' % (k + 1, ts(a), ts(b), en))
open(OUTS, 'w').write('\n'.join(out)); print(len(out), 'cues')
