"""Midway 1942 (CDM Shorts): cut archive shots to the German voice, 1080x1920, music + voice.
Usage: build.py WORKDIR [preview]"""
import subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
W = sys.argv[1]; os.makedirs(f'{W}/clips', exist_ok=True)
FORD = 'https://archive.org/download/gov.archives.arc.65422.b/gov.archives.arc.65422.b.mkv'
J = lambda i: f'https://archive.org/download/{i}/{i}.mov'
# (video start, source, source start, x position 0..1 of the 9:16 window inside the picture)
SHOTS = [   # (video start, source, source start, x 0..1, speed: source seconds per video second)
 (0.00, 'F', 586.0, .5, 1), (2.90, 'F', 590.0, .55, 1),                     # 1 Fünf Minuten
 (5.78, J('NPC-4221'), 5.0, .6, 1), (8.60, J('NPC-4221'), 16.0, .5, 1),     # 2 Japan, Falle
 (11.46, 'F', 74.5, .5, 1),                                                 # 3 Midway Atoll
 (15.78, 'F', 62.2, .6, 1), (18.40, 'F', 58.5, .5, 1),                      # 4 Codeknacker
 (21.00, 'F', 146.0, .5, 1), (23.40, 'F', 149.6, .5, 1),                    # 5 Wassermangel
 (25.86, 'F', 562.2, .5, .9), (29.50, 'F', 574.3, .5, 1),                    # 6 Nimitz, Yorktown
 (33.16, 'F', 356.0, .4, 1), (35.36, 'F', 358.5, .5, 1),                    # 7 Angriff auf Midway
 (38.14, 'F', 423.0, .5, 1), (39.54, 'F', 425.0, .6, 1),                    # 8 John Ford
 (43.10, 'F', 604.7, .5, .85), (46.40, 'F', 645.1, .5, .55),                  # 9 Torpedoflugzeuge
 (50.38, J('NPC-4265'), 195.6, .5, 1), (52.88, J('NPC-4265'), 235.6, .5, 1), # 10 japanische Decks
 (55.42, 'F', 579.0, .5, 1), (57.82, 'F', 696.0, .5, 1),                    # 11 Sturzkampfbomber
 (60.00, 'F', 648.5, .5, .9), (62.20, 'F', 684.3, .5, 1),                    # 12 Akagi, Kaga, Soryu
 (64.40, 'F', 515.0, .5, 1), (67.10, 'F', 553.0, .5, 1),                    # 13 Fackeln
 (69.84, J('NPC-4221'), 255.3, .5, .78), (72.04, 'F', 627.8, .5, .85),        # 14 Hiryu schlägt zurück
 (74.80, 'F', 706.2, .45, .85),                                              # 15 Hiryu getroffen
 (77.76, 'F', 687.95, .5, .8),                                              # 16 Yorktown sinkt
 (82.08, 'F', 960.4, .5, .9), (84.68, 'F', 976.0, .5, 1),                   # 17 Verluste
 (87.40, 'F', 1020.5, .55, 1), (90.40, 'F', 1002.0, .5, 1),                 # 18 nie mehr ersetzen
]
END = 93.8
def clip(i):
    t, src, ss, xp, sp = SHOTS[i]; d = (SHOTS[i + 1][0] if i + 1 < len(SHOTS) else END) - t
    if src == 'F':
        url = FORD; box = 'crop=1480:1072:220:4,'          # picture area inside the pillarbox
    else:
        url = src; box = 'crop=iw:ih*0.74:0:0,'   # cut off the burned-in timecode
    # 9:16 window, slow push-in 1.00 -> 1.05
    vf = (f"{box}crop=ih*9/16:ih:(iw-ih*9/16)*{xp}:0,scale=1080:1920:flags=lanczos,"
          f"scale=w='1080*(1+0.05*t/{d*sp:.3f})':h=-2:eval=frame:flags=bicubic,crop=1080:1920,"
          f"unsharp=5:5:0.6,setpts=PTS/{sp},fps=30,setsar=1,format=yuv420p")
    out = f'{W}/clips/c{i:02d}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-i', url, '-t', f'{d*sp+0.05:.3f}', '-an', '-vf', vf,
                    '-t', f'{d:.3f}', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', out], check=True)
    return out
with ThreadPoolExecutor(os.cpu_count()) as ex: files = list(ex.map(clip, range(len(SHOTS))))
open(f'{W}/clips/list.txt', 'w').write(''.join(f"file '{f}'\n" for f in files))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{W}/clips/list.txt', '-c', 'copy', f'{W}/video.mp4'], check=True)
# audio: voice + Documentary Show from 2.27 s at 0.12 with sidechain ducking, fade out last 2.5 s
MUS = '/home/user/Brnkry/chronik/musik/documentary_show.mp3'
fc = (f"[1:a]atrim=start=2.27,asetpts=PTS-STARTPTS,aloop=loop=-1:size=2e9,atrim=0:{END},volume=0.12[m];"
      f"[0:a]apad=whole_dur={END},asplit[v][sc];[m][sc]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=400[md];"
      f"[v][md]amix=inputs=2:normalize=0,afade=t=out:st={END-2.5}:d=2.5,atrim=0:{END},loudnorm=I=-14:TP=-1.5:LRA=11[a]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{W}/vo_de.mp3', '-i', MUS, '-filter_complex', fc, '-map', '[a]',
                '-c:a', 'aac', '-b:a', '192k', f'{W}/mix_de.m4a'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{W}/video.mp4', '-i', f'{W}/mix_de.m4a', '-map', '0:v', '-map', '1:a',
                '-c', 'copy', '-shortest', f'{W}/Midway_DE.mp4'], check=True)
print('done')
