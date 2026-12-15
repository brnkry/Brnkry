# English subtitles for "Eine Minute vor ... Folge 2: 20. Juli 1944", one cue per German sentence, timed with juli20.py's timeline.
# python3 srt_en_juli20.py ARCH AUDDIR OUT_SRT
import sys
ARCH, AUDD, OUTS = sys.argv[1:4]
sys.argv = ['x', ARCH, AUDD, 'a', 'b', 'c', 'd', '/tmp/x', 'o']
exec(open(__file__.replace('srt_en_juli20.py', 'juli20.py')).read().split('# ---------- Einstellungen')[0])
EN = ["Wolf's Lair, East Prussia, July 20, 1944, 12:41 p.m.", "One minute left.",
 "In a wooden hut, 24 men stand around a heavy map table, Adolf Hitler in their midst.",
 "A general is reporting on the situation on the Eastern Front.",
 "Under the table stands a briefcase.",
 "Inside it is about one kilogram of explosives, and the time fuse is running.",
 "The briefcase belongs to Colonel Claus Schenk Graf von Stauffenberg.",
 "He left the room a minute ago, supposedly to make a phone call.",
 "Two explosive charges had been planned.",
 "But the meeting was moved forward by half an hour, because Mussolini is expected in the afternoon.",
 "Stauffenberg was interrupted while preparing and could arm only one charge.",
 "Between the briefcase and Hitler stands a massive table support.",
 "Ten seconds left.", "Stauffenberg is already about 200 metres away.",
 "Then an explosion tears the hut apart.", "Stauffenberg is convinced that Hitler is dead.",
 "But Hitler survives with minor injuries.", "Four men die of their wounds.",
 "That same night, Stauffenberg is shot in Berlin, in the courtyard of the Bendlerblock."]
s, cur = [], []
for w in WS:
    cur.append(w)
    if w['text'].endswith(('.', '?')) and not w['text'][:-1].isdigit(): s.append(cur); cur = []
assert len(s) == len(EN), (len(s), [' '.join(x['text'] for x in c) for c in s])
def ts(t): h = int(t // 3600); m = int(t % 3600 // 60); x = t % 60; return ('%02d:%02d:%06.3f' % (h, m, x)).replace('.', ',')
out = []
for k, (c, en) in enumerate(zip(s, EN)):
    a = max(0.2, V(c[0]['start'])); b = V(c[-1]['end']) + 0.3
    if k + 1 < len(s): b = min(b, V(s[k + 1][0]['start']) - 0.04)
    out.append('%d\n%s --> %s\n%s\n' % (k + 1, ts(a), ts(b), en))
open(OUTS, 'w').write('\n'.join(out)); print(len(out), 'cues')
