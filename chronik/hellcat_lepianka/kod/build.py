"""Hellcat Lepianka: picture (Boran's clip without its text bands and "WW2" mark, blurred fill, light old-film look,
approach and touchdown slowed to 0.6x so the narration meets the landing), voice clean-up, the clip's own sound
plus Documentary Show under the voice, four mixes, SRTs.
Run: build.py WORKDIR   (needs land.mp4, v_*.mp3, timeline.json in WORKDIR)"""
import json, subprocess, sys, os, textwrap
from concurrent.futures import ThreadPoolExecutor
W = sys.argv[1]; K = '/home/user/Brnkry/chronik/hellcat_lepianka/kod'; R = '/home/user/Brnkry/chronik/hellcat_lepianka'
MUS = '/home/user/Brnkry/chronik/musik/documentary_show.mp3'
TL = json.load(open(f'{W}/timeline.json')); T, SEG = TL['T'], TL['SEG']
SRC = f'{W}/land.mp4'; CORES = os.cpu_count()
SLOW_END, SPEED = 6.5, 0.6          # source 0 to 6.5 s (approach, touchdown, slide) runs at 0.6x
PIC = 'delogo=x=20:y=328:w=118:h=50,crop=720:440:0:321'
FILM = ("eq=contrast=1.08:saturation=0.85:gamma=0.97:brightness='0.012*sin(2*PI*t*7.3)+0.008*sin(2*PI*t*2.1)':eval=frame,"
        "colorbalance=rs=0.04:gs=0.01:bs=-0.05:rm=0.03:bm=-0.03,noise=alls=9:allf=t,vignette=angle=PI/4.5")

# picture
fc = (f"[0:v]{PIC},split[x][y];"
      f"[x]trim=0:{SLOW_END},setpts=(PTS-STARTPTS)/{SPEED},minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1[s];"
      f"[y]trim=start={SLOW_END},setpts=PTS-STARTPTS,fps=30[r];[s][r]concat=n=2:v=1[c];"
      f"[c]split[a][b];[b]scale=-2:1920,crop=1080:1920,gblur=sigma=42,eq=brightness=-0.12:saturation=0.9[bg];"
      f"[a]scale=1080:-2:flags=lanczos,unsharp=5:5:0.6[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,{FILM},format=yuv420p[v];"
      f"[0:a]atrim=0:{SLOW_END},asetpts=PTS-STARTPTS,atempo={SPEED}[sa];[0:a]atrim=start={SLOW_END},asetpts=PTS-STARTPTS[ra];"
      f"[sa][ra]concat=n=2:v=0:a=1,aresample=48000[au]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SRC, '-filter_complex', fc, '-map', '[v]', '-c:v', 'libx264', '-preset', 'slow',
                '-crf', '16', '-threads', str(CORES), f'{W}/video.mp4', '-map', '[au]', f'{W}/clip_sfx.wav'], check=True)
VDUR = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{W}/video.mp4'],
                            capture_output=True, text=True).stdout)

# voice clean-up: in-breaths between words lowered by 12 dB
BREATH = {'de': [], 'en': [(2.49, 2.60)], 'es': [(2.86, 3.10)], 'pt': [(3.16, 3.40)]}   # measured on the signal: only the decay after a word, never its last syllable
def clean(l):
    expr = '+'.join(f"between(t,{a-0.04:.2f},{b+0.04:.2f})" for a, b in BREATH[l]) or '0'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{W}/v_{l}.mp3', '-af',
                    f"volume='if({expr},0.25,1)':eval=frame,aresample=48000", '-ar', '48000', f'{W}/vc_{l}.wav'], check=True)
def mix(l):
    seg = SEG[l]; parts = []
    for i, (a, b) in enumerate(seg):
        parts.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={b-a-0.06:.3f}:d=0.06,"
                     f"adelay={int(T[i]*1000)}:all=1[s{i}]")
    fc = ';'.join(parts) + ';' + ''.join(f'[s{i}]' for i in range(len(seg))) + \
         f"amix=inputs={len(seg)}:normalize=0,apad=whole_dur={VDUR},atrim=0:{VDUR},asplit=3[v][sc1][sc2];" \
         f"[1:a]loudnorm=I=-14,volume=0.12,atrim=0:{VDUR},afade=t=out:st={VDUR-1.5}:d=1.5[m];" \
         f"[2:a]loudnorm=I=-16,volume=0.20,apad=whole_dur={VDUR},atrim=0:{VDUR}[x];" \
         f"[m][sc1]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=400[md];" \
         f"[x][sc2]sidechaincompress=threshold=0.02:ratio=6:attack=20:release=400[xd];" \
         f"[v][md][xd]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,apad=whole_dur={VDUR},atrim=0:{VDUR}[a]"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{W}/vc_{l}.wav', '-i', MUS, '-i', f'{W}/clip_sfx.wav', '-filter_complex', fc,
                    '-map', '[a]', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', f'{W}/Hellcat_audio_{l}.m4a'], check=True)
    TXT = [x.strip() for x in open(f'{K}/text_{l}.txt') if x.strip()]
    ts = lambda s: f"{int(s//3600):02}:{int(s//60%60):02}:{int(s%60):02},{int(round(s%1*1000))%1000:03}"
    out = [f"{i+1}\n{ts(T[i])} --> {ts(T[i] + b - a)}\n" + '\n'.join(textwrap.wrap(TXT[i], 42)) + '\n' for i, (a, b) in enumerate(seg)]
    loc = {'de': 'de_DE', 'en': 'en_US', 'es': 'es_LA', 'pt': 'pt_BR'}[l]
    os.makedirs(f'{R}/untertitel', exist_ok=True); open(f'{R}/untertitel/Hellcat.{loc}.srt', 'w').write('\n'.join(out))
for l in BREATH: clean(l)
with ThreadPoolExecutor(4) as ex: list(ex.map(mix, ('de', 'en', 'es', 'pt')))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{W}/video.mp4', '-i', f'{W}/Hellcat_audio_de.m4a', '-map', '0:v', '-map', '1:a',
                '-c', 'copy', f'{W}/Hellcat_DE.mp4'], check=True)
print('done', VDUR, 'last sentence ends', max(T[-1] + SEG[l][-1][1] - SEG[l][-1][0] for l in SEG))
