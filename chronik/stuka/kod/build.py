"""Stuka (CDM 9:16), v3: one picture for four voices (de, en, es, pt).
- The voices are cut into the script's 15 sentences at real pauses (units.py -> units.json). Each sentence starts at the
  same time in every language; its slot is as long as the longest language needs.
- Where the clip sound is loud (siren dive, the howl, the explosion) the voice stops and the clip plays on its own (BREAKS).
- Clip sound under the voice as in v1 (audible, ducked by the voice).
- End: the music clip's sound starts 1.43 s before the cut (its plane sound under the last shot), the picture cuts hard
  into the tank explosion (music clip 1.43 s). No transition effect.
- Picture: 16:9 sharp band over a blurred fill (sigma 30, -0.07), light film look.
Run: build.py SRC_DIR WORK_DIR [video]   (WORK_DIR: v_de/en/es/pt.mp3, units.json)  'video' re-renders the picture."""
import json, os, re, subprocess, sys, textwrap
from multiprocessing import Pool
SRC, W = sys.argv[1], sys.argv[2]; CORES = os.cpu_count(); R = '/home/user/Brnkry/chronik/stuka'
LANGS = ['de', 'en', 'es', 'pt']; U = json.load(open(f'{W}/units.json'))
CROP = {'cdm': 'crop=720:405:0:470', 'rare': 'crop=586:330:67:330', 'fb': 'crop=720:405:0:418', 'muzik': 'crop=1387:780:26:890'}
FILM = "eq=contrast=1.06:saturation=0.92:brightness='0.01*sin(2*PI*t*6.1)':eval=frame,noise=alls=7:allf=t,vignette=angle=PI/5"
# shots per sentence: (clip, in, last usable second); a slot shorter than the shots trims them, a longer one slows them
SHOTS = [
 [('rare', 0.60, 2.67)],                                              # 1 Dieses Geräusch war keine Nebenwirkung.
 [('rare', 2.67, 4.67)],                                              # 2 Es war Absicht.
 [('cdm', 0.30, 9.00)],                                               # 3 Die Junkers Ju 87 ... Fahrtwind.
 [('cdm', 21.77, 23.70), ('rare', 15.40, 16.40)],                     # 4 Je steiler ... heulten sie.
 [('rare', 10.60, 13.00)],                                            # 5 Jericho-Trompete.
 [('rare', 9.03, 10.60), ('rare', 13.00, 13.70), ('cdm', 23.70, 24.52)], # 6 Wer es am Boden hörte ... Bombe fiel.
 [('fb', 2.00, 6.00)],                                                # 7 fast senkrecht
 [('cdm', 11.08, 16.80)],                                             # 8 Luftbremsen
 [('fb', 7.40, 10.80), ('fb', 15.50, 17.80), ('cdm', 24.70, 26.27)],  # 9 450 Meter, Bombe, Automatik
 [('cdm', 17.00, 20.90)],                                             # 10 Fliehkraft
 [('cdm', 9.00, 11.08)],                                              # 11 Doch die Stuka war langsam.
 [('fb', 35.07, 41.70)],                                              # 12 Über England 1940
 [('fb', 41.93, 45.00), ('fb', 0.00, 2.00), ('fb', 24.73, 29.40)],    # 13 Ju 87 G, Kanonen, Panzer
 [('fb', 29.53, 33.73)],                                              # 14 Sirenen abgebaut
 [('fb', 45.00, 47.77), ('fb', 48.43, 52.17)],                        # 15 an den Ton gewöhnt (+ tail with the music clip's plane)
]
# voice pauses after a sentence: the loud clip sound plays alone (clip, in, out, length)
BREAKS = {2: ('rare', 4.67, 5.63, 1.25), 5: ('rare', 5.83, 8.40, 2.60), 6: ('rare', 13.73, 15.40, 1.75)}
PRE = 1.43                      # music clip sound starts this long before the cut; the picture cuts to it at 1.43 s
MUSIC = ('muzik', PRE, 17.95)
SFX_UNDER = {'rare': 0.10, 'cdm': 0.26, 'fb': 0.24}; SFX_BREAK = 0.32; PAD = 0.15
MAXF = 1.10                     # en/es/pt sentences may be sped up to 10 % (pitch kept) so German waits less; German never

# ---- timeline ----
slot = [max(U[l][u][1] - U[l][u][0] if l == 'de' else (U[l][u][1] - U[l][u][0]) / MAXF for l in LANGS) + PAD for u in range(15)]
F = {l: [1.0 if l == 'de' else max(1.0, (U[l][u][1] - U[l][u][0]) / (slot[u] - PAD)) for u in range(15)] for l in LANGS}
slot[-1] += PRE + 0.25                                   # last shot runs on under the music clip's plane sound
T, pieces, t = [], [], 0.0                               # pieces: (start, length, clip, in, out, kind)
for u in range(15):
    T.append(t); L = slot[u]; sh = SHOTS[u]; nat = sum(b - a for _, a, b in sh)
    for c, a, b in sh:
        d = L * (b - a) / nat; out = a + d if nat >= L else b    # trim at speed 1, or slow down to fill
        pieces.append((t, d, c, a, out, 'v')); t += d
    if u + 1 in BREAKS:
        c, a, b, d = BREAKS[u + 1]; pieces.append((t, d, c, a, b, 'b')); t += d
CUT = t; c, a, b = MUSIC; pieces.append((t, b - a, c, a, b, 'm')); END = t + (b - a)

def seg(i):
    st, dur, clip, s, e, kind = pieces[i]; sp = (e - s) / dur
    v = (f"[0:v]trim={s}:{e},setpts=(PTS-STARTPTS)/{sp:.5f},fps=30,{CROP[clip]},setsar=1,split[x][y];"
         f"[y]scale=-2:1920,crop=1080:1920,gblur=sigma=30,eq=brightness=-0.07:saturation=0.95[bg];"
         f"[x]scale=1080:608:flags=lanczos,unsharp=5:5:0.5[fg];[bg][fg]overlay=0:656,{FILM},trim=0:{dur:.4f},format=yuv420p[v]")
    at, r = [], sp
    while r < 0.5: at.append('atempo=0.5'); r /= 0.5
    at.append(f'atempo={r:.5f}')
    au = f"[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS,{','.join(at)},aresample=48000,apad,atrim=0:{dur:.4f},afade=t=in:d=0.03,afade=t=out:st={dur-0.05:.4f}:d=0.05[a]"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{SRC}/{clip}.mp4', '-filter_complex', v + ';' + au, '-map', '[v]',
                    '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-threads', '1', '-r', '30', f'{W}/p{i:02}.mp4',
                    '-map', '[a]', '-ac', '2', f'{W}/p{i:02}.wav'], check=True)
    return i

def clipsound():
    """all clip sound on the final clock: under-voice pieces low, breaks loud, the music clip from CUT - PRE"""
    ins, parts = [], []
    for i, (st, d, clip, s, e, kind) in enumerate(pieces[:-1]):
        vol = SFX_BREAK if kind == 'b' else SFX_UNDER[clip]
        if i == len(pieces) - 2: parts.append(f"[{i}:a]volume={vol},afade=t=out:st={d-PRE-0.1:.3f}:d={PRE:.2f},adelay={int(st*1000)}:all=1[s{i}]")
        else: parts.append(f"[{i}:a]volume={vol},adelay={int(st*1000)}:all=1[s{i}]")
        ins += ['-i', f'{W}/p{i:02}.wav']
    n = len(pieces) - 1
    ins += ['-i', f'{SRC}/muzik.mp4']
    parts.append(f"[{n}:a]aresample=48000,atrim=0:{MUSIC[2]},asetpts=PTS-STARTPTS,volume=0.55,adelay={int((CUT-PRE)*1000)}:all=1[s{n}]")
    fc = ';'.join(parts) + ';' + ''.join(f'[s{i}]' for i in range(n + 1)) + f"amix=inputs={n+1}:normalize=0,apad=whole_dur={END},atrim=0:{END}[a]"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', fc, '-map', '[a]', '-ar', '48000', '-ac', '2', f'{W}/fx.wav'], check=True)

def voice(l):
    """the voice's sentences placed on the common clock, ducking the clip sound (the music clip after CUT is not ducked)"""
    parts = [f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,atempo={F[l][u]:.4f},afade=t=in:d=0.015,afade=t=out:st={(b-a)/F[l][u]-0.02:.3f}:d=0.02,"
             f"adelay={int(T[u]*1000)}:all=1[u{u}]" for u, (a, b, *_) in enumerate(U[l])]
    fc = ';'.join(parts) + ';' + ''.join(f'[u{u}]' for u in range(15)) + \
         f"amix=inputs=15:normalize=0,aresample=48000,highpass=f=70,acompressor=threshold=-24dB:ratio=3:attack=8:release=150:makeup=2,apad=whole_dur={END},atrim=0:{END},asplit=2[vo][sc];" \
         f"[1:a]asplit=2[fa][fb];[fa]atrim=0:{CUT},asetpts=PTS-STARTPTS[f1];[fb]atrim={CUT},asetpts=PTS-STARTPTS[f2];" \
         f"[sc]atrim=0:{CUT},asetpts=PTS-STARTPTS[sc1];[f1][sc1]sidechaincompress=threshold=0.015:ratio=8:attack=15:release=350[d1];" \
         f"[d1][f2]concat=n=2:v=0:a=1[fxd];[vo][fxd]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,apad=whole_dur={END},atrim=0:{END}[a]"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{W}/v_{l}.mp3', '-i', f'{W}/fx.wav', '-filter_complex', fc, '-map', '[a]',
                    '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', f'{W}/Stuka_audio_{l}.m4a'], check=True)

# subtitles: the script sentence (numbers as digits), shown while it is spoken; long ones split at a comma
SHOW = {'en': [('Ju eighty-seven', 'Ju 87'), ('four hundred and fifty', '450'), ('nineteen forty-three', '1943'), ('nineteen forty', '1940'),
               ('three point seven centimeter', '3.7 centimeter')],
        'es': [('Yu ochenta y siete', 'Ju 87'), ('cuatrocientos cincuenta', '450'), ('mil novecientos cuarenta y tres', '1943'),
               ('mil novecientos cuarenta', '1940'), ('tres coma siete', '3,7')],
        'pt': [('Iú oitenta e sete', 'Ju 87'), ('quatrocentos e cinquenta', '450'), ('mil novecentos e quarenta e três', '1943'),
               ('mil novecentos e quarenta', '1940'), ('três vírgula sete', '3,7')], 'de': []}
def srt(l):
    txt = open(f'{R}/script_{l}.txt').read().strip()
    for a, b in SHOW[l]: txt = txt.replace(a, b)
    sents = re.split(r'(?<=[.!?])\s+', txt); assert len(sents) == 15
    ts = lambda s: f"{int(s//3600):02}:{int(s//60%60):02}:{int(s%60):02},{int(round(s%1*1000))%1000:03}"
    cues = []
    for u, s in enumerate(sents):
        a, b, s0, s1, _ = U[l][u]; f = F[l][u]; t0, t1 = T[u] + (s0 - a) / f, T[u] + (s1 - a) / f
        chunks = [s]
        while any(len(c) > 84 for c in chunks):
            c = max(chunks, key=len); k = chunks.index(c); cs = [m.end() for m in re.finditer(r', ', c)]
            if not cs: break
            p = min(cs, key=lambda x: abs(x - len(c) / 2)); chunks[k:k+1] = [c[:p].strip(), c[p:].strip()]
        tot = sum(len(c) for c in chunks); x = t0
        for c in chunks:
            y = x + (t1 - t0) * len(c) / tot; cues.append((x, y, c)); x = y
    loc = {'de': 'de_DE', 'en': 'en_US', 'es': 'es_LA', 'pt': 'pt_BR'}[l]
    os.makedirs(f'{R}/untertitel', exist_ok=True)
    open(f'{R}/untertitel/Stuka.{loc}.srt', 'w').write('\n'.join(f"{i+1}\n{ts(x)} --> {ts(y)}\n" + '\n'.join(textwrap.wrap(c, 42)) + '\n'
                                                            for i, (x, y, c) in enumerate(cues)))

if __name__ == '__main__':
    json.dump({'T': T, 'CUT': CUT, 'END': END, 'pieces': pieces}, open(f'{W}/timeline.json', 'w'), indent=0)
    print(f'voice part {CUT:.2f} s, total {END:.2f} s, {len(pieces)} pieces', flush=True)
    for l in LANGS[1:]: print(l, 'tempo', ' '.join(f'{x:.2f}' for x in F[l]), flush=True)
    if 'video' in sys.argv[3:] or not os.path.exists(f'{W}/video.mp4'):
        with Pool(CORES) as p:
            for i in p.imap_unordered(seg, range(len(pieces))): print('piece', i, flush=True)
        open(f'{W}/list.txt', 'w').write(''.join(f"file 'p{i:02}.mp4'\n" for i in range(len(pieces))))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{W}/list.txt', '-c:v', 'libx264', '-preset', 'medium',
                        '-crf', '21', '-maxrate', '16M', '-bufsize', '32M', '-threads', str(CORES), '-pix_fmt', 'yuv420p', f'{W}/video.mp4'], check=True)
    clipsound()
    with Pool(4) as p: p.map(voice, LANGS)
    for l in LANGS: srt(l)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{W}/video.mp4', '-i', f'{W}/Stuka_audio_de.m4a', '-map', '0:v', '-map', '1:a',
                    '-c', 'copy', '-movflags', '+faststart', f'{W}/Stuka_DE.mp4'], check=True)
    print('done', END)
