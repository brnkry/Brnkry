# Panther long 16:9: shot list on the narration timeline + assembly (picture, sound); finish runs in fin_par.py
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pt import *
I, V, N = 'img', 'vid', 'ani'
CMF = {}                                     # Commons photos: key -> file in cm/ (filled when downloaded)
def C(k): return CMF.get(k, k)
SH = [
 # Hook
 (0, V, 'bsk', 0.5), ('Er wartete auf einen einzigen', I, 34), ('Als dieser endlich an der Front', I, 3),
 ('Fünf Tage nach Beginn der Schlacht', N, 'cnt200', 'w2', 943.0, ['nur noch 10']),
 ('Sein Name war Panther', I, 30), ('Doch ein Historiker fand', V, 'w4', 1360.0),
 # 1941, T-34
 ('Herbst 1941, Ostfront', V, 'w2', 1086.0), ('den sowjetischen T-34', V, 'w4', 1440.0), ('Dazu kommt der schwere KW-1', V, 'w4', 1456.0),
 ('Die Granaten der deutschen Panzer III', V, 'w2', 976.0), ('Generaloberst Heinz Guderian verlangt', V, 'w3', 1164.0),
 ('Im November 1941 reist', V, 'w2', 1052.0), ('Deutschland braucht schnell', V, 'c15', 270.0), ('Eigentlich arbeitete man schon', V, 'w3', 1024.0),
 ('Doch dieser Panzer sollte nur', N, 'tons', 'c15', 418.0, ['nur etwa 20 Tonnen', 'Die neue Vorgabe lautet', 'Am Ende werden es']),
 # DB vs MAN
 ('Zwei Firmen liefern', I, 39), ('Die MAN in Nürnberg', I, 23), ('Doch im Mai 1942 entscheidet', I, 51),
 ('Hitler stimmt zu', V, 'c15', 422.0), ('Der Panther ist also kein Nachbau', V, 'c15', 464.0),
 # Technik
 ('Auf dem Papier ist der neue', N, 'card', 'c15', 532.0, ['44,8 Tonnen', 'fünf Mann Besatzung', 'ein Motor mit 700', 'Offiziell ist er']),
 ('Doch er wiegt so viel', V, 'gd', 178.0), ('Die Frontpanzerung ist 80', N, 'slope', 'gd', 132.0, ['Dadurch wirkt sie']),
 ('Das Herz des Panthers', I, 16), ('und ihre Granate verlässt', V, 'c15', 157.0),
 ('Auf 1000 Meter durchschlägt', N, 'pen', 'w2', 920.0, ['Auf 1000 Meter', 'Der T-34 hat an der Front']),
 ('Der Panther kann ihn also', V, 'c15', 116.0), ('Umgekehrt hat der T-34', V, 'w3', 1415.0),
 ('Doch der Panther hat eine Schwachstelle', N, 'side', 'c15', 553.0, ['seine Seiten']),
 ('Und dazu kommen Probleme', I, 17), ('Die Laufrollen sind überlappend', I, 9), ('Um eine innere Rolle', V, 'c15', 398.0),
 ('Im Winter frieren Schlamm', V, 'c15', 647.0), ('Die Seitenvorgelege, die die Kraft', I, 4), ('Sie gehen ständig kaputt', I, 6),
 ('Und undichte Kraftstoffpumpen', I, 7), ('Der Raum ist schlecht belüftet', I, 44), ('Trotzdem soll der Panther', V, 'c15', 736.0),
 # Produktion, Zitadelle wird verschoben
 ('250 Stück bis Mai', V, 'c15', 299.0), ('Im Januar 1943 beginnt', I, 35), ('und am 9. Januar erhält', V, 'gd', 42.0),
 ('Doch die ersten Fahrzeuge sind', V, 'gd', 120.0), ('Die ersten 250 haben sogar', V, 'c15', 186.0),
 ('Im Frühjahr müssen alle Panther', V, 'w4', 1227.0), ('Gleichzeitig plant die Wehrmacht', V, 'w2', 613.0),
 ('Der Angriff war für Anfang Mai', N, 'cal', 'w2', 630.0, ['Der Angriff war für', 'auf Juni', 'dann auf Juli']),
 ('Am 10. Mai 1943 sitzt', V, 'w2', 1164.0), ('Nach seinen eigenen Erinnerungen', V, 'w4', 1187.0), ('Und Hitler soll geantwortet', V, 'w2', 806.0),
 ('Ende Juni wird der Termin', V, 'w3', 956.0), ('Die letzten Teile des Panther-Regiments', V, 'w3', 962.0), ('Der Stab der Brigade', V, 'w3', 948.0),
 ('Die Besatzungen haben ihre neuen', I, 18), ('Und zwei Panther brennen schon', V, 'w4', 1494.0),
 # Kursk
 ('Juli 1943. Unternehmen Zitadelle beginnt', V, 'w2', 593.0), ('Auf deutscher Seite stehen', V, 'w2', 813.0), ('Die Panther sind weniger als', V, 'gd', 21.0),
 ('Im Süden greifen rund 200', N, 'map', 'w3', 1050.0, ['Im Süden greifen', 'eingeteilt in die', 'gemeinsam mit der Division']),
 ('184 von ihnen sind', V, 'c15', 74.0), ('Schon am ersten Tag', V, 'w2', 858.0), ('Vor den Panthern liegt eine schlammige', V, 'w3', 1096.0),
 ('Panzer bleiben stecken', V, 'w2', 1235.0), ('Sowjetische Artillerie schießt', V, 'w4', 1304.0), ('Am Abend des ersten Tages', V, 'bsk', 80.0),
 ('Zwei Tage später, am 7. Juli', V, 'w3', 1276.0), ('Walter Rahn, Offizier', I, 19), ('Jahrzehnte später beschreibt er', V, 'c15', 180.0),
 ('Die Panther rollen auf eine Anhöhe', V, 'c15', 140.0), ('Dann eröffnen T-34 das Feuer', V, 'w4', 1342.0),
 ('Die Richtschützen sehen nur', V, 'bsk', 46.0), ('Ein Panther nach dem anderen', V, 'w4', 1364.0), ('Auch bei Rahns Kommandeurpanzer', V, 'w3', 1312.0),
 ('Am Abend des 7. Juli sind', N, 'days', 'w2', 1282.0, ['Am Abend des 7. Juli', 'nur noch 20', 'nur noch 9']),
 ('Im Kriegstagebuch steht', N, 'kdl', 'w4', 1416.0, ['Die eigenen Verluste']),
 ('Am 10. Juli besucht Guderian', V, 'w2', 1199.0),
 ('10 Panther einsatzbereit', N, 'gud', 'w4', 1428.0, ['10 Panther einsatzbereit', '25 Totalverluste', '100 müssen repariert', '56 davon wegen', '44 wegen technischer']),
 ('Die Werkstätten arbeiten Tag', V, 'w4', 1206.0), ('Am 20. Juli sind wieder 41', V, 'gd', 274.0), ('Doch 56 sind ausgebrannt', V, 'w3', 1438.0),
 ('Die Besatzungen melden 267', V, 'w3', 1399.0), ('Im Oberkommando des Heeres', V, 'w3', 1153.0), ('Und eine bekannte Geschichte', V, 'bsk', 112.0),
 # Töppel
 ('Für viele war die Sache', V, 'c15', 196.0), ('Doch der Historiker Roman Töppel', N, 'toeppel', 'w3', 1372.0, []),
 ('Im Gespräch erklärte ihm Rahn', V, 'w2', 1269.0), ('Die Brigadeführung stritt sich', I, 29), ('Oberst Graf Strachwitz, gerieten', V, 'c15', 84.0),
 ('Der Kommandeur der Panzerabteilung 52 lag', V, 'w2', 676.0), ('Graf Strachwitz, der die Panzer nun', V, 'c15', 147.0),
 ('Damals hatte das funktioniert', V, 'w2', 1126.0), ('Die meisten Panther wurden von der Seite', I, 31),
 ('Und auch die Panzer des Regiments', N, 'gd', 'w3', 1284.0, ['nur noch 32 von']),
 ('Alle 15 Tiger der Division', V, 'w4', 1291.0), ('Der Panther versagte bei Kursk', V, 'bsk', 136.0),
 # Verbesserungen
 ('Nach Kursk wird der Panther verbessert', I, 52), ('Die Reihenfolge der Buchstaben', I, 8), ('Ein Drehzahlbegrenzer soll', V, 'c15', 751.0),
 ('Im Februar 1944 befiehlt Hitler', I, 26), ('Der Panzer heißt nun nur', I, 13), ('Im September 1944 verschwindet', I, 27),
 ('Das Gerücht war falsch', V, 'c15', 506.0), ('Eine französische Untersuchung nach', I, 5),
 # Fabriken
 ('Im Kampf ist der Panther nun', V, 'c15', 233.0), ('Doch das eigentliche Problem liegt', I, 22), ('MAN in Nürnberg, Daimler-Benz in Berlin', I, 11),
 ('Geplant sind 600 Panther', N, 'plan', 'c15', 757.0, ['Geplant sind 600', 'Erreicht werden höchstens']),
 ('Bis Kriegsende werden knapp', N, 'prod', 'gd', 220.0, ['Bis Kriegsende werden', 'Die Sowjetunion baut', 'Die USA bauen', 'Auf jeden Panther kommen']),
 ('Und jeder Panther kostet', I, 33), ('Am 1. September 1944 hat', N, 'peak', 'gd', 252.0, ['2304']),
 # Westen
 ('1944 steht der Panther auch im Westen', I, 10), ('In der Normandie stellen', I, 57), ('Fritz Bayerlein, Kommandeur', I, 12),
 ('Aber in den engen Heckenlandschaften', I, 56), ('Die 75 Millimeter Kanone des Sherman', I, 47), ('Doch die Alliierten haben die Luftherrschaft', I, 41),
 ('Nach dem Krieg entsteht der Mythos', N, 'myth', 'kb', 94.0, ['In den Akten findet']),
 ('Im September 1944 zeigt sich', I, 48), ('Bei Dompaire in Lothringen', I, 45), ('Wenige Tage später, bei Arracourt', V, 'c15', 12.0),
 ('Viele Besatzungen hatten nur', I, 36), ('Dichter Nebel nimmt ihnen', V, 'w2', 1352.0), ('Die Amerikaner fügen ihnen', I, 46),
 ('Im Dezember 1944 beginnt die Ardennenoffensive', I, 59), ('Mitte Dezember stehen im Westen', N, 'ard', 'c15', 607.0, ['Mitte Dezember stehen', 'Einen Monat später']),
 # Osten
 ('Und im Osten zeigt sich', V, 'c15', 699.0), ('Ein Panzerregiment in der Ukraine', N, 'cnt60', 'c15', 723.0, ['37 davon sprengen']),
 ('Festgefahren, liegengeblieben', V, 'c15', 656.0), ('Nur etwa sieben werden', I, 54), ('Wer das Schlachtfeld nicht halten', I, 32),
 ('Es gibt auch Panther, die für', I, 1), ('Und im August 1944 erbeuten', I, 62), ('Einen nennen sie Magda', I, 60), ('348 jüdische Häftlinge', I, 61),
 # Köln
 ('März 1945. Köln', V, 'kd', 0.0), ('Vor dem Dom steht ein Panther', I, 37), ('Ein amerikanischer Kameramann filmt', V, 'kb', 66.0),
 ('Drei Treffer', V, 'kd', 20.0), ('Die Aufnahmen gehören bis heute', I, 38),
 # Nach dem Krieg
 ('Nach dem Krieg verschwindet der Panther', I, 40), ('Die französische Armee setzt erbeutete', I, 21), ('Bulgarien gräbt Panther', I, 42),
 ('Schweden testet einen', V, 'c15', 280.0), ('In Hannover lassen die Briten', I, 53), ('Einer davon steht heute im Tank Museum', I, 24), ('Der Panther im Deutschen Panzermuseum', I, 'mun2.jpg'),
 ('Etwa 28 Panther sind', N, 'left', 'c15', 342.0, ['Einer tauchte noch']), ('Die französische Armee nutzte die Kanone', I, 'mun3.jpg'),
 ('Und 2022 stellt Rheinmetall', V, 'kf', 20.0),
 # Schluss
 ('Der Panther war vielleicht einer', V, 'bsk', 56.0), ('Aber er kam zu spät', I, 58), ('Bei Kursk wartete Hitler', V, 'w4', 1354.0),
 ('Doch kein einzelner Panzer konnte', I, 0)]
LAB = [('Sein Name war Panther', 'PANTHER', 'Panzerkampfwagen V'), ('Herbst 1941, Ostfront', 'OSTFRONT', 'Herbst 1941'),
       ('Zwei Firmen liefern', 'VK 30.02', 'Entwürfe von MAN und Daimler-Benz'),
       ('Auf deutscher Seite stehen', 'KURSK', '5. Juli 1943'), ('Walter Rahn, Offizier', 'WALTER RAHN', 'Richtschütze · Panzerabteilung 52'),
       ('Bei der berühmten Panzerschlacht', 'PROCHOROWKA', '12. Juli 1943'),
       ('In der Normandie stellen', 'NORMANDIE', 'Juli 1944'), 
       ('Bei Dompaire in Lothringen', 'LOTHRINGEN', 'Herbst 1944'), ('Im Dezember 1944 beginnt die Ardennenoffensive', 'ARDENNEN', 'Dezember 1944'),
       ('Und im August 1944 erbeuten', 'WARSCHAU', 'August 1944'), ('Vor dem Dom steht ein Panther', 'KÖLN', '6. März 1945'),
       
       ('Der Panther im Deutschen Panzermuseum', 'MUNSTER', 'Deutsches Panzermuseum'), ('Panther, KF51', 'PANTHER KF51', 'Rheinmetall · 2022')]
def starts():
    st = [K(s[0]) for s in SH]; st[0] = 0.0
    for a, b, s in zip(st, st[1:], SH[1:]): assert b > a + 2.0, (s[0], round(b - a, 2))
    return st
def _one(args):
    i, s, d, out, t0 = args
    if s[1] == I and isinstance(C(s[2]), str) and not os.path.exists(CM + C(s[2])): return i
    if not os.path.exists(out):
        if s[1] == I: img_shot(C(s[2]), d, out, i % 2 == 0)
        elif s[1] == V: vid_shot(s[2], s[3], d, out)
        else: anim_shot(s[2], s[3], s[4], d, out, [K(p) + 0.15 - t0 for p in s[5]])
    return i
def jobs():
    st = starts(); J = []
    for i, s in enumerate(SH):
        t1 = st[i + 1] if i + 1 < len(SH) else TOTAL; d = t1 - st[i] + XF; h = __import__('hashlib').md5(repr((s, round(d, 3), round(st[i], 3))).encode()).hexdigest()[:10]
        J.append((i, s, d, OUT + 'shots/%03d_%s.mp4' % (i, h), st[i]))
    return J
def shots():
    from multiprocessing import Pool
    J = jobs()
    with Pool(os.cpu_count()) as pool:
        for i in pool.imap_unordered(_one, sorted(J, key=lambda j: -j[2] * (4 if j[1][1] == N else 1))): print('shot', i, flush=True)
    return [(j[3], j[2]) for j in J]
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
            if fl: PR.append((subprocess.Popen(['ffmpeg', '-v', 'error', '-y', *inp, '-filter_complex', ';'.join(fl), '-map', prev, '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', po + '.part.mp4']), po))
            else: run(['ffmpeg', '-v', 'error', '-y', '-i', sub[0][0], '-c', 'copy', po])
        parts.append((po, dur))
        if len(PR) >= os.cpu_count():
            for pr, p_ in PR: pr.wait(); os.replace(p_ + '.part.mp4', p_)
            PR = []
    for pr, po in PR: pr.wait(); os.replace(po + '.part.mp4', po)
    inp, fl, prev, acc = [], [], '[0:v]', parts[0][1] - XF
    for c, _ in parts: inp += ['-i', c]
    for i in range(1, len(parts)):
        o = f'[y{i}]'; fl.append(f'{prev}[{i}:v]xfade=transition=fade:duration={XF}:offset={acc:.3f}{o}'); prev = o; acc += parts[i][1] - XF
    run(['ffmpeg', '-v', 'error', '-y', *inp, '-filter_complex', ';'.join(fl), '-map', prev, '-t', f'{TOTAL:.3f}', '-c:v', 'libx264', '-crf', '15', '-preset', 'veryfast', out + '.part.mp4'])
    os.replace(out + '.part.mp4', out)
def sound(out):
    """voice parts on the timeline; music runs to the end (looped once with a crossfade), 5 s fade-out, no silence at the end"""
    if os.path.exists(out): return
    v = OUT + 'voice.wav'; ins, fl = [], []
    for k, (p, o) in enumerate(zip(PARTS, OFFS)):
        ins += ['-i', E + p + '/vcut.wav']; fl.append(f'[{k}]aformat=sample_rates=48000:channel_layouts=stereo,adelay={int(o * 1000)}:all=1[v{k}]')
    fl.append('[v0][v1][v2]amix=inputs=3:normalize=0,apad=whole_dur=%.3f[a]' % TOTAL)
    run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fl), '-map', '[a]', '-t', f'{TOTAL:.3f}', '-c:a', 'pcm_s16le', v])
    mu = U + 't1/musik.mp3'
    run(['ffmpeg', '-v', 'error', '-y', '-i', v, '-ss', '20', '-i', mu, '-ss', '20', '-i', mu, '-filter_complex',
         '[1][2]acrossfade=d=6:c1=tri:c2=tri[mm0];'
         f'[mm0]atrim=0:{TOTAL:.3f},afade=t=in:d=3,afade=t=out:st={TOTAL - 5:.3f}:d=5,aformat=sample_rates=48000:channel_layouts=stereo,volume=0.14[mm];'
         '[0]asplit[v1][v2];[mm][v2]sidechaincompress=threshold=0.03:ratio=5:attack=30:release=900[md];'
         '[v1][md]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[a]', '-map', '[a]', '-t', f'{TOTAL:.3f}', '-c:a', 'aac', '-b:a', '192k', out])
if __name__ == '__main__':
    print('TOTAL', round(TOTAL, 1), flush=True)
    if 'check' in sys.argv:
        st = starts(); print(len(SH), 'shots', 'min', round(min(b - a for a, b in zip(st, st[1:])), 2), 'max', round(max(b - a for a, b in zip(st, st[1:])), 2))
        for s, a, b in zip(SH, st, st[1:] + [TOTAL]): print(round(a, 1), round(b - a, 1), s[1], s[2:5] if s[1] != 'img' else C(s[2]), '|', s[0])
        for p, b, s in LAB: K(p)
        sys.exit()
    c = shots()
    if 'shots' in sys.argv: sys.exit()
    xfade(c, OUT + 'cut.mp4'); print('cut ok', flush=True)
    sound(OUT + 'mix.m4a'); print('sound ok', flush=True)

# ---------- English labels (same cues, timed on the English narration) ----------
LAB_EN = {'PANTHER': ('PANTHER', 'Panzerkampfwagen V'), 'OSTFRONT': ('EASTERN FRONT', 'Autumn 1941'), 'VK 30.02': ('VK 30.02', 'designs by MAN and Daimler-Benz'),
          'KURSK': ('KURSK', '5 July 1943'), 'WALTER RAHN': ('WALTER RAHN', 'Gunner · Panzer Battalion 52'), 'PROCHOROWKA': ('PROKHOROVKA', '12 July 1943'),
          'NORMANDIE': ('NORMANDY', 'July 1944'), 'LOTHRINGEN': ('LORRAINE', 'Autumn 1944'), 'ARDENNEN': ('ARDENNES', 'December 1944'),
          'WARSCHAU': ('WARSAW', 'August 1944'), 'KÖLN': ('COLOGNE', '6 March 1945'), 'MUNSTER': ('MUNSTER', 'German Tank Museum'),
          'PANTHER KF51': ('PANTHER KF51', 'Rheinmetall · 2022')}
if LANG == 'en': LAB = [(p,) + LAB_EN[b] for p, b, s in LAB]
