"""Stuka (CDM 9:16): cut list on Boran's voice (v_de.mp3), four source clips without their text bands and logos,
16:9 sharp band over a blurred fill (lighter than before: sigma 30, -0.07), light film look,
clip sound under the voice (no added music), the music clip as a voiceless hard ending.
Run: build.py SRC_DIR WORK_DIR   (SRC_DIR: cdm.mp4 rare.mp4 fb.mp4 muzik.mp4; WORK_DIR: v_de.mp3)"""
import subprocess, sys, os, json
from multiprocessing import Pool
SRC, W = sys.argv[1], sys.argv[2]; CORES = os.cpu_count()
# 16:9 crops inside each clip's picture band (text, logos and marks outside)
CROP = {'cdm': 'crop=720:405:0:470', 'rare': 'crop=586:330:67:330', 'fb': 'crop=720:405:0:418', 'muzik': 'crop=1387:780:26:890'}
# (out start, out end, clip, in start, in end) on the voice clock; out lengths sum to the timeline
CUTS = [
 (0.00, 4.40, 'rare', 0.60, 4.67),    # Dieses Geräusch ... Absicht (siren, formation, dive, sight)
 (4.40, 12.28, 'cdm', 0.30, 8.18),    # Die Junkers Ju 87 ... Fahrwerk ... Fahrtwind
 (12.28, 13.24, 'rare', 4.67, 5.63),  # Je steiler
 (13.24, 15.17, 'cdm', 21.77, 23.70), # und schneller sie stürzte
 (15.17, 16.52, 'rare', 15.40, 16.40),# desto lauter heulten sie
 (16.52, 20.08, 'rare', 10.60, 13.00),# Jericho-Trompete
 (20.08, 22.88, 'rare', 9.03, 10.60), # Wer es am Boden hörte
 (22.88, 23.58, 'rare', 13.00, 13.70),# dass der Angriff kommt
 (23.58, 24.40, 'cdm', 23.70, 24.52), # noch bevor
 (24.40, 26.10, 'rare', 13.73, 15.40),# die erste Bombe fiel
 (26.10, 29.60, 'fb', 2.00, 5.50),    # fast senkrecht auf ihr Ziel
 (29.60, 33.40, 'rare', 5.83, 8.70),  # Luftbremsen
 (33.40, 36.20, 'fb', 7.40, 10.20),   # In rund 450 Metern
 (36.20, 37.80, 'fb', 15.50, 17.10),  # löste sich die Bombe
 (37.80, 39.88, 'cdm', 24.70, 26.27), # Automatik fing ab
 (39.88, 43.58, 'cdm', 17.00, 20.70), # Fliehkraft
 (43.58, 45.66, 'cdm', 9.00, 11.08),  # Doch die Stuka war langsam
 (45.66, 51.34, 'fb', 35.07, 40.75),  # Über England 1940
 (51.34, 54.44, 'fb', 41.93, 45.00),  # Ab 1943
 (54.44, 57.74, 'fb', 0.00, 2.00),    # Ju 87 G
 (57.74, 62.36, 'fb', 24.73, 29.35),  # Kanonen, Jagd auf Panzer
 (62.36, 65.96, 'fb', 29.53, 33.13),  # Sirenen abgebaut
 (65.96, 68.70, 'fb', 45.00, 47.74),  # kosteten Geschwindigkeit
 (68.70, 71.20, 'fb', 48.43, 50.93),  # an den Ton gewöhnt
 (71.20, 87.72, 'muzik', 1.43, 17.95),# Hype-Ende ab der Panzerexplosion, nur Musik
]
SFXVOL = {'rare': 0.32, 'cdm': 0.14, 'fb': 0.15}
XF = 0.7                     # dissolve into the music clip (no zoom, no shake), whoosh into it, low boom on the explosion
FILM = ("eq=contrast=1.06:saturation=0.92:brightness='0.01*sin(2*PI*t*6.1)':eval=frame,noise=alls=7:allf=t,vignette=angle=PI/5")

def seg(i):
    a, b, clip, s, e = CUTS[i]; dur = b - a; sp = (e - s) / dur
    v = (f"[0:v]trim={s}:{e},setpts=(PTS-STARTPTS)/{sp:.5f},fps=30,{CROP[clip]},setsar=1,split[x][y];"
         f"[y]scale=-2:1920,crop=1080:1920,gblur=sigma=30,eq=brightness=-0.07:saturation=0.95[bg];"
         f"[x]scale=1080:608:flags=lanczos,unsharp=5:5:0.5[fg];[bg][fg]overlay=0:656,{FILM},trim=0:{dur:.3f},format=yuv420p[v]")
    at = []; r = sp
    while r < 0.5: at.append('atempo=0.5'); r /= 0.5
    at.append(f'atempo={r:.5f}')
    au = f"[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS,{','.join(at)},aresample=48000,apad,atrim=0:{dur:.3f},afade=t=in:d=0.04,afade=t=out:st={dur-0.06:.3f}:d=0.06[a]"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{SRC}/{clip}.mp4', '-filter_complex', v + ';' + au,
                    '-map', '[v]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-threads', '1', '-r', '30', f'{W}/seg{i:02}.mp4',
                    '-map', '[a]', '-ac', '2', f'{W}/seg{i:02}.wav'], check=True)
    return i

if __name__ == '__main__':
    only = os.environ.get('ONLY')          # e.g. ONLY=rare re-renders just that clip's pieces
    todo = [i for i, c in enumerate(CUTS) if not only or c[2] in only.split(',')]
    with Pool(CORES) as p:
        for i in p.imap_unordered(seg, todo): print('seg', i, flush=True)
    n = len(CUTS) - 1                               # pieces under the voice; the last one is the music clip
    open(f'{W}/list.txt', 'w').write(''.join(f"file 'seg{i:02}.mp4'\n" for i in range(n)))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{W}/list.txt', '-c', 'copy', f'{W}/video_a.mp4'], check=True)
    A = CUTS[n - 1][1]; OFF = A - XF; MB = CUTS[-1][1] - CUTS[-1][0]; END = OFF + MB
    # voice part: clip sound per piece, strongly ducked under a compressed, lifted voice
    parts, ins = [], []
    for i, (a, b, clip, s0, e0) in enumerate(CUTS[:n]):
        ins += ['-i', f'{W}/seg{i:02}.wav']; parts.append(f"[{i}:a]volume={SFXVOL[clip]},adelay={int(a*1000)}:all=1[s{i}]")
    fc = ';'.join(parts) + ';' + ''.join(f'[s{i}]' for i in range(n)) + f"amix=inputs={n}:normalize=0,apad=whole_dur={A},atrim=0:{A}[fx];"
    fc += (f"[{n}:a]aresample=48000,highpass=f=80,acompressor=threshold=-22dB:ratio=3:attack=8:release=120:makeup=2,volume=1.4,"
           f"apad=whole_dur={A},atrim=0:{A},asplit=2[vo][sc];"
           f"[fx][sc]sidechaincompress=threshold=0.012:ratio=10:attack=15:release=300[fxd];"
           f"[vo][fxd]amix=inputs=2:normalize=0,afade=t=out:st={OFF}:d={XF}[pa];"
           # music clip from the dissolve on, a whoosh rising into it and a low boom on the explosion
           f"[{n+1}:a]volume=0.85,afade=t=in:d=0.25,adelay={int(OFF*1000)}:all=1[mu];"
           f"anoisesrc=d=1.1:c=pink:a=0.5,bandpass=f=900:w=1400,afade=t=in:d=1.0:curve=exp,afade=t=out:st=1.0:d=0.1,volume=0.5,adelay={int((OFF-0.85)*1000)}:all=1[wh];"
           f"anoisesrc=d=1.6:c=brown:a=0.9,lowpass=f=160,afade=t=out:d=1.6:curve=exp,volume=1.6,adelay={int((OFF+0.1)*1000)}:all=1[bo];"
           f"sine=f=46:d=1.2,afade=t=out:d=1.2:curve=exp,volume=0.6,adelay={int((OFF+0.1)*1000)}:all=1[sb];"
           f"[pa][mu][wh][bo][sb]amix=inputs=5:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,apad=whole_dur={END},atrim=0:{END}[a]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-i', f'{W}/v_de.mp3', '-i', f'{W}/seg{n:02}.wav', '-filter_complex', fc,
                    '-map', '[a]', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', f'{W}/audio_de.m4a'], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{W}/video_a.mp4', '-i', f'{W}/seg{n:02}.mp4', '-i', f'{W}/audio_de.m4a',
                    '-filter_complex', f"[0:v][1:v]xfade=transition=fade:duration={XF}:offset={OFF:.3f},format=yuv420p[v]",
                    '-map', '[v]', '-map', '2:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-maxrate', '16M', '-bufsize', '32M',
                    '-threads', str(CORES), '-c:a', 'copy', '-movflags', '+faststart', f'{W}/Stuka_DE.mp4'], check=True)
    print('done', END)
