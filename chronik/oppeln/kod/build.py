# Oppeln-Bronikowski long 16:9: shot list on the narration timeline + assembly (picture, sound); finish runs in fin_par.py
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ob import *
I, V = 'img', 'vid'
def t(m): a, b = m.split(':'); return int(a) * 60 + float(b)
SH = [
 (0, V, '722', t('7:32')), ('Es war der einzige', V, '719', t('14:34')), ('Die Panzer dieses Angriffs', V, '719', t('11:56')), ('Nicht im Panzer, sondern', I, 0),
 ('Sein Name war', I, 18), ('Wochen vor der Landung', I, 4), ('Oppeln-Bronikowski antwortete mit', I, 22), ('Und dieses Wort sollte', V, '719', t('4:14')),
 ('Er wurde am 2.', I, 13), ('Mit 13 Jahren kam', I, 9), ('Nach dem Krieg blieb', I, 7), ('Seine große Leidenschaft waren', I, 6),
 ('August 1936, das Maifeld', I, 16), ('29 Reiter aus elf', I, 25), ('Heinz Pollay auf Kronos', I, 26), ('Friedrich Gerhard auf Absinth', I, 27),
 ('Gimpel war ein Trakehner', I, 10), ('Am Ende stand die', V, 'bav', t('7:28')), ('Im Einzel wurde', I, 11), ('Doch die Zeit der', V, '718', t('1:34')),
 ('Die Kavallerie wurde zu', V, '725', t('3:30')), ('Im Oktober 1941 saß', V, '642', t('4:00')), ('Im Herbst 1942 übernahm', V, '640', t('17:20')),
 ('Im November schlossen', V, '642', t('3:24')), ('Seine Panzer stellten sich', V, '642', t('6:44')), ('Am 1. Januar 1943', I, 24), ('Im Sommer kämpfte er', V, '672', t('18:14')),
 ('Ende 1943 kam er', V, '725', t('11:20')), ('Er bekam ihr Panzerregiment', V, '719', t('12:04')), ('Nur nicht, wann und', V, '719', t('3:46')),
 ('Im Mai 1944 besuchte', I, 3), ('Er fragte Oppeln-Bronikowski, was', I, 5), ('Seine Antwort soll nur', V, '719', t('4:44')), ('In der Nacht zum 6.', V, '719', t('3:52')),
 ('Die 21. Panzer-Division lag', V, '722', t('10:24')), ('Sie war die einzige', V, '725', t('11:28')), ('Doch ihr Kommandeur war', V, '722', t('4:02')),
 ('Und ohne Befehl durften', V, '722', t('4:30')), ('Erst am Vormittag kam', V, '725', t('11:40')), ('Die Panzer mussten durch', V, '725', t('10:44')),
 ('Erst am späten Nachmittag', V, '722', t('11:17')), ('General Marcks soll', V, '722', t('11:38')), ('Die Panzer rollten nach', V, '719', t('14:08')),
 ('Dort warteten britische', V, '719', t('13:20')), ('Innerhalb weniger Minuten brannten', V, '719', t('14:40')), ('Doch weiter westlich fanden', V, '725', t('11:48')),
 ('Am Abend erreichten sie', V, '719', t('4:54')), ('Dann, kurz nach neun', I, 17), ('um weitere Truppen zu landen', I, 15), ('Die Deutschen fürchteten', V, '719', t('8:31')),
 ('Die Chance war vorbei', I, 1), ('Die 21. Panzer-Division verlor', V, '722', t('8:38')), ('Wochenlang kämpfte', I, 19), ('Im Juli 1944 erhielt', I, 18),
 ('Im November übernahm', V, '752', t('6:40')), ('Im April kämpfte', V, '752', t('9:28')), ('Am 17. April 1945', I, 24), ('Nach der Kapitulation führte', I, 20),
 ('Im Juli 1947 kam', I, 22), ('Und dann kehrte er', V, '718', t('1:12')), ('und trainierte die kanadische', V, '718', t('1:40')),
 ('Der amerikanische Autor', V, '722', t('7:56')), ('Am 19. September 1966', I, 14), ('Ein Olympiasieger auf einem', I, 0), ('Ein Panzerkommandeur, dessen', V, '719', t('12:14')),
 ('Und ein Mann, der', I, 5)]
LAB = [('Sein Name war', 'HERMANN VON OPPELN-BRONIKOWSKI', 'Olympiasieger und Panzerkommandeur'), ('Er wurde am 2.', 'BERLIN', '2. Januar 1899'),
       ('August 1936, das Maifeld', 'OLYMPIA 1936', 'Dressurreiten · Maifeld, Berlin'), ('Gimpel war ein Trakehner', 'GIMPEL', 'Trakehner aus Ostpreußen'),
       ('Im Oktober 1941 saß', 'OSTFRONT', 'Oktober 1941 · vor Tula'), ('Im November schlossen', 'STALINGRAD', 'November 1942'),
       ('Am 1. Januar 1943', 'RITTERKREUZ', '1. Januar 1943'), ('Im Sommer kämpfte er', 'KURSK', 'Sommer 1943'), ('Ende 1943 kam er', '21. PANZER-DIVISION', 'Normandie · Ende 1943'),
       ('In der Nacht zum 6.', 'D-DAY', '6. Juni 1944'), ('Die Panzer mussten durch', 'CAEN', '6. Juni 1944'), ('Dann, kurz nach neun', 'LASTENSEGLER', '6. Juni 1944 · kurz nach 21 Uhr'),
       ('Im November übernahm', '20. PANZER-DIVISION', 'Ostfront · 1945'), ('Am 17. April 1945', 'SCHWERTER', '17. April 1945'), ('Am 19. September 1966', 'GAISSACH', '19. September 1966')]
def _one(args):
    i, s, d, out = args
    if not os.path.exists(out):
        if s[1] == I: img_shot(s[2], d, out, i % 2 == 0)
        else: vid_shot(s[2], s[3], d, out)
    return i
def starts():
    st = [K(s[0]) for s in SH]; st[0] = 0.0
    for a, b, s in zip(st, st[1:], SH[1:]): assert b > a + 2.0, (s, round(b - a, 2))
    return st
def shots():
    from multiprocessing import Pool
    st = starts(); jobs = []
    for i, s in enumerate(SH):
        t1 = st[i + 1] if i + 1 < len(SH) else TOTAL; d = t1 - st[i] + XF; jobs.append((i, s, d, OUT + 'shots/%03d.mp4' % i))
    with Pool(os.cpu_count()) as pool:
        for i in pool.imap_unordered(_one, jobs): print('shot', i, flush=True)
    return [(j[3], j[2]) for j in jobs]
def xfade(clips, out):
    if os.path.exists(out): return
    G = 16; parts = []; PR = []
    for g in range(0, len(clips), G):
        sub = clips[g:g + G]; po = OUT + 'cut_%02d.mp4' % (g // G); dur = sum(d for _, d in sub) - XF * (len(sub) - 1)
        if not os.path.exists(po):
            inp, fl, prev, acc = [], [], '[0:v]', sub[0][1] - XF
            for c, _ in sub: inp += ['-i', c]
            for i in range(1, len(sub)):
                o = f'[x{i}]'; fl.append(f'{prev}[{i}:v]xfade=transition=fade:duration={XF}:offset={acc:.3f}{o}'); prev = o; acc += sub[i][1] - XF
            PR.append((subprocess.Popen(['ffmpeg', '-v', 'error', '-y', *inp, '-filter_complex', ';'.join(fl), '-map', prev, '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', po + '.part.mp4']), po))
        parts.append((po, dur))
    for pr, po in PR: pr.wait(); os.replace(po + '.part.mp4', po)
    inp, fl, prev, acc = [], [], '[0:v]', parts[0][1] - XF
    for c, _ in parts: inp += ['-i', c]
    for i in range(1, len(parts)):
        o = f'[y{i}]'; fl.append(f'{prev}[{i}:v]xfade=transition=fade:duration={XF}:offset={acc:.3f}{o}'); prev = o; acc += parts[i][1] - XF
    run(['ffmpeg', '-v', 'error', '-y', *inp, '-filter_complex', ';'.join(fl), '-map', prev, '-t', f'{TOTAL:.3f}', '-c:v', 'libx264', '-crf', '15', '-preset', 'veryfast', out + '.part.mp4'])
    os.replace(out + '.part.mp4', out)
def sound(out):
    if os.path.exists(out): return
    v = OUT + 'voice.wav'
    run(['ffmpeg', '-v', 'error', '-y', '-i', E + 'p1/vcut.wav', '-af', f'aformat=sample_rates=48000:channel_layouts=stereo,adelay={int(T1 * 1000)}:all=1', '-t', f'{TOTAL:.3f}', '-c:a', 'pcm_s16le', v])
    run(['ffmpeg', '-v', 'error', '-y', '-i', v, '-ss', '20', '-i', U + 't1/musik.mp3', '-filter_complex',
         f'[1]atrim=0:{TOTAL:.3f},afade=t=in:d=3,afade=t=out:st={TOTAL - 6:.3f}:d=6,aformat=sample_rates=48000:channel_layouts=stereo,volume=0.14[mm];'
         '[0]asplit[v1][v2];[mm][v2]sidechaincompress=threshold=0.03:ratio=5:attack=30:release=900[md];'
         '[v1][md]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[a]', '-map', '[a]', '-t', f'{TOTAL:.3f}', '-c:a', 'aac', '-b:a', '192k', out])
if __name__ == '__main__':
    print('TOTAL', round(TOTAL, 1), flush=True)
    if 'check' in sys.argv:
        st = starts(); print(len(SH), 'shots', 'min', round(min(b - a for a, b in zip(st, st[1:])), 2), 'max', round(max(b - a for a, b in zip(st, st[1:])), 2))
        for s, a, b in zip(SH, st, st[1:] + [TOTAL]): print(round(a, 1), round(b - a, 1), s[0], s[2:])
        sys.exit()
    c = shots(); xfade(c, OUT + 'cut.mp4'); print('cut ok', flush=True)
    sound(OUT + 'mix.m4a'); print('sound ok', flush=True)
