"""B-17 Seitenschuetze: picture (reference footage from 0.67 s without its text bands, blurred fill above and below,
plus graded colour Memphis Belle outtakes from the National Archives), voice clean-up, music bed, four mixes, SRTs.
Run: build.py WORKDIR [nopic]   (needs ref.mp4, v_*.mp3, music.mp3, timeline.json in WORKDIR)"""
import json, subprocess, sys, os, textwrap, numpy as np
from concurrent.futures import ThreadPoolExecutor
W = sys.argv[1]; K = '/home/user/Brnkry/chronik/b17_seitenschuetze/kod'; R = '/home/user/Brnkry/chronik/b17_seitenschuetze'
TL = json.load(open(f'{W}/timeline.json')); T, END, SEG = TL['T'], TL['END'], TL['SEG']
REF = f'{W}/ref.mp4'; MB = 'https://archive.org/download/yt_IT4CjcSM8z8/IT4CjcSM8z8.mp4'   # Memphis Belle outtakes reel 27, NARA 65930
CORES = os.cpu_count()
# (source, start, end, crop filter, grade)
SKY = 'colorchannelmixer=rr=1.05:gg=0.55:gb=0.5:bb=1,eq=contrast=1.1:brightness=0.07:saturation=1.15:gamma=1.03'   # faded blue sky to the teal of the reference
GND = 'eq=contrast=1.15:brightness=0.03:saturation=1.45:gamma=1.05,colorbalance=bs=-0.06:bm=-0.04:rs=0.03'
REFC = 'crop=1080:1050:0:498'                         # picture area of the reference, clear of its caption and "WW2"
MBC = 'crop=740:720:270:0,scale=1080:1050:flags=lanczos,unsharp=5:5:0.7'
ref_len = 61.30 - 0.67
extra = END - ref_len
CL = [(REF, 0.67, 61.30, REFC, 'null'),
      (MB, 663.0, 667.0, MBC, GND),        # crew in flight jackets walking out to the bombers
      (MB, 670.0, 671.5, MBC, GND),        # climbing aboard the truck
      (MB, 717.0, 722.0, MBC, SKY),        # single B-17 overhead
      (MB, 791.2, 796.9, MBC, SKY)]        # formation beside black flak smoke
used = sum(b - a for _, a, b, _, _ in CL); CL.append((MB, 757.2, 757.2 + END - used + 0.05, MBC, SKY))   # close formation, last shot
def clip(i):
    src, a, b, crop, grade = CL[i]; out = f'{W}/c{i:02d}.mp4'
    fc = (f"[0:v]{crop},{grade},fps=30,setsar=1,split[a][b];[a]scale=-2:1920,crop=1080:1920,gblur=sigma=42,"
          f"eq=brightness=-0.13:saturation=0.85[bg];[bg][b]overlay=0:(H-h)/2,format=yuv420p[v]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-i', src, '-t', f'{b - a:.3f}', '-filter_complex', fc,
                    '-map', '[v]', '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-threads', '2', out], check=True)
    return out
if 'nopic' not in sys.argv:
    with ThreadPoolExecutor(CORES) as ex: files = list(ex.map(clip, range(len(CL))))
    open(f'{W}/list.txt', 'w').write(''.join(f"file '{f}'\n" for f in files))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{W}/list.txt', '-t', str(END),
                    '-c', 'copy', f'{W}/video.mp4'], check=True)
VDUR = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{W}/video.mp4'],
                            capture_output=True, text=True).stdout)

# voice clean-up: audible in-breaths between words are lowered by 12 dB, nothing inside a word is touched
BREATH = {'en': [(40.96, 41.35)], 'es': [(7.84, 7.99), (52.90, 53.41)], 'pt': [(10.58, 10.72), (50.74, 51.17)], 'de': []}
def clean(l):
    expr = '+'.join(f"between(t,{a-0.04:.2f},{b+0.04:.2f})" for a, b in BREATH[l]) or '0'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{W}/v_{l}.mp3', '-af',
                    f"volume='if({expr},0.25,1)':eval=frame,aresample=48000", '-ar', '48000', f'{W}/vc_{l}.wav'], check=True)
# music: 3 beats (3.0 s at 60 BPM) taken out mid-piece with a crossfade so its final hit lands after the last sentence
def music():
    sr = 22050; a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{W}/music.mp3', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                                                 capture_output=True).stdout, np.float32)
    def feat(t):
        x = a[int(t * sr):int(t * sr) + 43 * 2048]; S = np.abs(np.fft.rfft(x.reshape(-1, 2048) * np.hanning(2048), axis=1)).mean(0)
        S = np.log(S[:600] + 1e-6); return (S - S.mean()) / S.std()
    D, XF = 3.0, 2.0
    X = max((float(np.dot(feat(x), feat(x + D)) / 600), x) for x in np.arange(30, 70, 0.25))[1]
    fc = (f"[0:a]atrim=0:{X + XF},asetpts=PTS-STARTPTS[a];[0:a]atrim=start={X + D},asetpts=PTS-STARTPTS[b];"
          f"[a][b]acrossfade=d={XF}:c1=qsin:c2=qsin,atrim=0:{VDUR},afade=t=out:st={VDUR - 1.5}:d=1.5")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{W}/music.mp3', '-filter_complex', fc, '-ar', '48000', f'{W}/music_bed.wav'], check=True)
    print('music crossfade at', X)
def mix(l):
    seg = SEG[l]; parts = []
    for i, (a, b) in enumerate(seg):
        parts.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={b-a-0.06:.3f}:d=0.06,"
                     f"adelay={int(T[i]*1000)}:all=1[s{i}]")
    fc = ';'.join(parts) + ';' + ''.join(f'[s{i}]' for i in range(len(seg))) + \
         f"amix=inputs={len(seg)}:normalize=0,apad=whole_dur={VDUR},atrim=0:{VDUR},asplit[v][sc];" \
         f"[1:a]loudnorm=I=-14,volume=0.13,apad=whole_dur={VDUR},atrim=0:{VDUR}[m];" \
         f"[m][sc]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=400[md];" \
         f"[v][md]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,apad=whole_dur={VDUR},atrim=0:{VDUR}[a]"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{W}/vc_{l}.wav', '-i', f'{W}/music_bed.wav', '-filter_complex', fc,
                    '-map', '[a]', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', f'{W}/B17_audio_{l}.m4a'], check=True)
    TXT = [x.strip() for x in open(f'{K}/text_{l}.txt') if x.strip()]
    ts = lambda s: f"{int(s//3600):02}:{int(s//60%60):02}:{int(s%60):02},{int(round(s%1*1000))%1000:03}"
    out = []
    for i, (a, b) in enumerate(seg):
        out.append(f"{i+1}\n{ts(T[i])} --> {ts(T[i] + b - a)}\n" + '\n'.join(textwrap.wrap(TXT[i], 42)) + '\n')
    loc = {'de': 'de_DE', 'en': 'en_US', 'es': 'es_LA', 'pt': 'pt_BR'}[l]
    os.makedirs(f'{R}/untertitel', exist_ok=True); open(f'{R}/untertitel/B17.{loc}.srt', 'w').write('\n'.join(out))
for l in BREATH: clean(l)
music()
with ThreadPoolExecutor(4) as ex: list(ex.map(mix, ('de', 'en', 'es', 'pt')))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{W}/video.mp4', '-i', f'{W}/B17_audio_de.m4a', '-map', '0:v', '-map', '1:a',
                '-c', 'copy', f'{W}/B17_DE.mp4'], check=True)
print('done', END, VDUR)
