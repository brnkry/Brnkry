# English subtitles for "Ein Foto, eine Geschichte, Folge 1: Willi Hübner", one cue per German sentence (voice starts at 0 in huebner.py).
# python3 srt_en.py WORDS.json OUT_SRT
import sys, json
WS = [w for w in json.load(open(sys.argv[1]))['words'] if w.get('type', 'word') == 'word' and not w['text'].startswith('[')]
EN = ["A handshake on a market square in Lower Silesia.", "Lauban, March 1945.",
 "In February the Red Army had taken the town, in early March German troops recaptured it.",
 "Shortly afterwards, this man in the leather coat stands here: Joseph Goebbels, Reich Minister of Propaganda.",
 "He congratulates newly decorated fighters, in front of the newsreel cameras.",
 "On the boy's coat hangs a new ribbon, the Iron Cross Second Class.",
 "In the fighting for the town he was a messenger, carrying reports to the command posts.",
 "A few days later the scene is shown in cinemas.", "The message: now the children are fighting too.",
 "His name is Willi Hübner.", "He was 16 years old.", "Two months later the war was over.",
 "Willi Hübner survived it.", "He died in 2010."]
def end(w, nxt):
    t = w['text']
    if not t.endswith(('.', '?')): return False
    if t[:-1].isdigit() and len(t) - 1 != 4: return False      # ordinal numbers, not years
    return True
s, cur = [], []
for i, w in enumerate(WS):
    cur.append(w)
    if end(w, WS[i + 1] if i + 1 < len(WS) else None): s.append(cur); cur = []
if cur: s.append(cur)
assert len(s) == len(EN), (len(s), [' '.join(x['text'] for x in c) for c in s])
def ts(t): h = int(t // 3600); m = int(t % 3600 // 60); x = t % 60; return ('%02d:%02d:%06.3f' % (h, m, x)).replace('.', ',')
out = []
for k, (c, en) in enumerate(zip(s, EN)):
    a = max(0.1, c[0]['start']); b = c[-1]['end'] + 0.3
    if k + 1 < len(s): b = min(b, s[k + 1][0]['start'] - 0.04)
    out.append('%d\n%s --> %s\n%s\n' % (k + 1, ts(a), ts(b), en))
open(sys.argv[2], 'w').write('\n'.join(out)); print(len(out), 'cues')
