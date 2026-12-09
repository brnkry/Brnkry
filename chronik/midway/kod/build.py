"""Midway 1942 (CDM Shorts): one 1080x1920 picture cut to the shared timeline (timeline.json from dub.py),
then one mix, video, audio track and SRT per language. Usage: build.py WORKDIR [nopic]"""
import subprocess, sys, os, json, textwrap
from concurrent.futures import ThreadPoolExecutor
W = sys.argv[1]; K = '/home/user/Brnkry/chronik/midway/kod'; os.makedirs(f'{W}/clips', exist_ok=True)
FORD = 'https://archive.org/download/gov.archives.arc.65422.b/gov.archives.arc.65422.b.mkv'
TL = json.load(open(f'{W}/timeline.json')); T, END = TL['T'], TL['END']
# per sentence: shots (source start, last clean source second, x 0..1), all from John Ford's color film
S = [
 [(586.0, 589.5, .5), (590.0, 594.4, .55)],                         # 1 Fünf Minuten
 [(41.0, 45.9, .5), (163.5, 168.4, .5)],                            # 2 Japan, Falle (Karte, Abendmeer)
 [(74.5, 81.4, .5)],                                                # 3 Midway Atoll
 [(62.2, 66.3, .6), (58.5, 61.9, .5)],                              # 4 Codeknacker (PBY Besatzung)
 [(146.0, 149.3, .5), (149.6, 152.8, .5)],                          # 5 Wassermangel (Albatrosse)
 [(562.2, 565.4, .5), (566.3, 571.0, .5), (574.3, 578.8, .5)],      # 6 Nimitz, Yorktown
 [(356.0, 358.2, .4), (358.5, 362.1, .5)],                          # 7 Angriff auf Midway
 [(423.0, 424.35, .5), (425.0, 429.7, .6)],                         # 8 John Ford
 [(604.7, 607.85, .5), (615.0, 617.6, .5), (645.1, 647.3, .5)],     # 9 Torpedoflugzeuge
 [(601.5, 604.55, .5), (621.0, 623.1, .5)],                         # 10 Decks
 [(579.0, 582.6, .5), (696.0, 698.25, .5)],                         # 11 Sturzkampfbomber
 [(648.5, 650.35, .5), (684.3, 686.45, .5)],                        # 12 Akagi, Kaga, Soryu
 [(515.0, 519.4, .5), (553.0, 558.7, .5)],                          # 13 Fackeln
 [(630.6, 634.9, .5), (627.8, 630.05, .5)],                         # 14 Hiryu schlägt zurück
 [(706.2, 708.65, .45)],                                            # 15 Hiryu getroffen
 [(687.95, 691.25, .5), (1027.5, 1031.9, .5)],                      # 16 Yorktown sinkt
 [(960.4, 962.75, .5), (963.0, 964.7, .5), (976.0, 979.7, .5)],     # 17 Verluste
 [(1020.5, 1027.2, .55), (1002.0, 1011.9, .5)],                     # 18 nie mehr ersetzen
]
SHOTS = []
for i, shots in enumerate(S):
    span = (T[i + 1] if i + 1 < len(T) else END) - T[i]
    avail = sum(b - a for a, b, x in shots)
    use = [(a, b, x) for a, b, x in shots]
    sp = min(1.0, avail / span)                 # source seconds per video second
    if sp < 0.78: print(f'warn: sentence {i+1} slowed to {sp:.2f}')
    t = T[i] if i else 0.0
    if i == 0: span += T[0]
    need = span * sp; scale = need / avail
    for a, b, x in use:
        d = (b - a) * scale / sp; SHOTS.append((round(t, 3), a, x, sp, d)); t += d
def clip(k):
    t, ss, xp, sp, d = SHOTS[k]
    d = (SHOTS[k + 1][0] if k + 1 < len(SHOTS) else END) - t
    vf = (f"crop=1480:1072:220:4,crop=ih*9/16:ih:(iw-ih*9/16)*{xp}:0,scale=1080:1920:flags=lanczos,"
          f"scale=w='1080*(1+0.05*t/{d*sp:.3f})':h=-2:eval=frame:flags=bicubic,crop=1080:1920,"
          f"unsharp=5:5:0.6,setpts=PTS/{sp},fps=30,setsar=1,format=yuv420p")
    out = f'{W}/clips/s{k:02d}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-i', FORD, '-t', f'{d*sp+0.05:.3f}', '-an', '-vf', vf,
                    '-t', f'{d:.3f}', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', out], check=True)
    return out
if 'nopic' not in sys.argv:
    with ThreadPoolExecutor(os.cpu_count()) as ex: files = list(ex.map(clip, range(len(SHOTS))))
    open(f'{W}/clips/list.txt', 'w').write(''.join(f"file '{f}'\n" for f in files))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{W}/clips/list.txt', '-c', 'copy', f'{W}/video.mp4'], check=True)
    json.dump(SHOTS, open(f'{W}/shots.json', 'w'))
# audio per language: sentences placed at T, music under it with sidechain ducking
MUS = f'{W}/music_ext.wav'  # looped with crossfade to exactly END, never silent
VDUR = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{W}/video.mp4'],
                            capture_output=True, text=True).stdout)   # audio is padded to the exact picture length
def mix(l):
    seg = TL['SEG'][l]; ins = ['-i', f'{W}/v_{l}.mp3', '-i', MUS]; parts = []
    for i, (a, b) in enumerate(seg):
        parts.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b-a-0.04:.3f}:d=0.04,"
                     f"adelay={int(T[i]*1000)}:all=1[s{i}]")
    fc = ';'.join(parts) + ';' + ''.join(f'[s{i}]' for i in range(len(seg))) + \
         f"amix=inputs={len(seg)}:normalize=0,apad=whole_dur={END},atrim=0:{END},asplit[v][sc];" \
         f"[1:a]loudnorm=I=-14,volume=0.14,apad=whole_dur={END},atrim=0:{END}[m];" \
         f"[m][sc]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=400[md];" \
         f"[v][md]amix=inputs=2:normalize=0,afade=t=out:st={END-2.5}:d=2.5,loudnorm=I=-14:TP=-1.5:LRA=11,apad=whole_dur={VDUR},atrim=0:{VDUR}[a]"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', fc, '-map', '[a]', '-ar', '48000',
                    '-c:a', 'aac', '-b:a', '192k', f'{W}/Midway_audio_{l}.m4a'], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{W}/video.mp4', '-i', f'{W}/Midway_audio_{l}.m4a', '-map', '0:v', '-map', '1:a',
                    '-c', 'copy', f'{W}/Midway_{l.upper()}.mp4'], check=True)
    # SRT
    TXT = [x.strip() for x in open(f'{K}/text_{l}.txt') if x.strip()]
    ts = lambda s: f"{int(s//3600):02}:{int(s//60%60):02}:{int(s%60):02},{int(round(s%1*1000))%1000:03}"
    out = []
    for i, ((a, b), txt) in enumerate(zip(seg, TXT)):
        s = T[i]; e = min(s + (b - a) + 0.4, (T[i + 1] if i + 1 < len(T) else END) - 0.05)
        out.append(f"{i+1}\n{ts(s)} --> {ts(e)}\n" + "\n".join(textwrap.wrap(txt, 42)) + "\n")
    loc = {'de': 'de_DE', 'en': 'en_US', 'es': 'es_LA', 'pt': 'pt_BR'}[l]
    open(f'{W}/Midway.{loc}.srt', 'w').write("\n".join(out))
with ThreadPoolExecutor(4) as ex: list(ex.map(mix, ('de', 'en', 'es', 'pt')))
print('done', END)
