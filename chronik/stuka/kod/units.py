"""Split each voice into the script's sentences (15 units) at real pauses, never inside a word.
Unit starts come from whisper words (first word of each script sentence, searched in order), the cut points are
moved to the middle of the nearest silence (silencedetect -38 dB, 0.12 s). Writes units.json:
{lang: [[cut_in, cut_out, speech_start, speech_end, text], ...]}. Run in the work dir with the script dir as argument."""
import json, re, subprocess, sys, unicodedata
SD = sys.argv[1]; LANGS = ['de', 'en', 'es', 'pt']
norm = lambda s: re.sub(r'[^a-z0-9äöüßáéíóúñãõçâêô]', '', unicodedata.normalize('NFC', s.lower()))
out = {}
for l in LANGS:
    sents = re.split(r'(?<=[.!?])\s+', open(f'{SD}/script_{l}.txt').read().strip())
    W = json.load(open(f'words_{l}.json'))
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'v_{l}.mp3'], capture_output=True, text=True).stdout)
    log = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'v_{l}.mp3', '-af', 'silencedetect=n=-38dB:d=0.12', '-f', 'null', '-'], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: ([0-9.]+)', log)]; en = [float(x) for x in re.findall(r'silence_end: ([0-9.]+)', log)]
    sil = list(zip(st, en + [dur] * (len(st) - len(en))))
    starts, k = [], 0
    for s in sents:
        sp = norm(s)[:7]
        def ok(k):
            wp = norm(''.join(w[0] for w in W[k:k+5]))[:7]
            n = next((i for i, (a, b) in enumerate(zip(sp, wp)) if a != b), min(len(sp), len(wp)))
            # a mismatch is only allowed where whisper wrote a number the script spells out
            if n < min(len(sp), len(wp)) and not (wp[n].isdigit() and n >= 2): return False
            return k == 0 or W[k-1][0][-1] in '.!?' or W[k][1] - W[k-1][2] >= .3
        while k < len(W) and not ok(k): k += 1
        assert k < len(W), (l, s[:30]); starts.append(k); k += 1
    units = []
    for u, i in enumerate(starts):
        j = (starts[u + 1] - 1) if u + 1 < len(starts) else len(W) - 1
        units.append([W[i][1], W[j][2], ' '.join(w[0] for w in W[i:j + 1])])
    # cut points: middle of the silence between units (the silence must lie between the two words)
    cuts = [0.0]
    for u in range(1, len(units)):
        pe, ns = units[u-1][1], units[u][0]
        cand = [(a, b) for a, b in sil if b > pe - .15 and a < ns + .15]
        if cand: a, b = max(cand, key=lambda x: x[1] - x[0]); c = (max(a, pe - .05) + min(b, ns + .05)) / 2
        else: c = (pe + ns) / 2; print('no silence', l, u, pe, ns)
        cuts.append(round(c, 3))
    cuts.append(dur)
    out[l] = [[cuts[u], cuts[u+1], units[u][0], units[u][1], units[u][2]] for u in range(len(units))]
    print(l, len(units), 'units')
json.dump(out, open('units.json', 'w'), ensure_ascii=False, indent=0)
for u in range(15): print(u+1, ' | '.join(f"{out[l][u][1]-out[l][u][0]:5.2f}" for l in LANGS), '|', out['en'][u][4][:60])
