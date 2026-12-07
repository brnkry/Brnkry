"""Deen: place narration sentences on scenes, mix with the original bed, write audio tracks + SRTs.
Run from the scratch folder that holds clean.mp4 and vo_<lang>.mp3."""
import subprocess, textwrap, os
OUT = '/home/user/Brnkry/chronik/deen'
TARGET = [0.8, 3.8, 7.4, 13.2, 15.8, 22.2, 27.9, 34.0, 38.5, 45.8, 49.0, 62.6, 65.6]
SEG = {
 'de': [(0.08,2.8),(3.12,6.28),(6.56,12.08),(12.4,14.48),(14.72,17.36),(17.68,21.36),(21.84,24.16),(24.64,26.88),(27.36,28.0),(28.4,29.76),(30.0,34.76),(35.04,37.12),(37.36,38.72)],
 'en': [(0.24,2.6),(2.88,6.04),(6.32,11.84),(11.92,14.84),(14.88,17.23),(17.25,21.08),(21.12,23.24),(23.28,25.39),(25.41,26.36),(26.4,27.88),(27.92,33.08),(33.12,35.36),(35.44,36.56)],
 'es': [(0.225,3.24),(3.6,6.64),(6.88,12.08),(12.4,15.52),(15.6,18.16),(18.24,21.84),(21.96,23.76),(23.8,26.72),(26.8,28.0),(28.08,29.6),(29.64,34.72),(34.8,37.04),(37.12,38.4)],
 'pt': [(0.225,3.4),(3.68,7.24),(7.52,12.64),(12.68,15.6),(15.68,18.24),(18.28,21.92),(22.04,23.92),(23.96,26.64),(26.72,27.84),(27.92,29.44),(29.6,34.56),(34.64,36.96),(37.04,38.56)],
}
TXT = {
 'de': ["5. November 1944.","Ein Torpedobomber kehrt zur USS Essex zurück.","Hinten im Geschützturm sitzt Loyce Edward Deen, 23 Jahre alt, Bordschütze.","Über Manila hat ihn die Flak getroffen.","Seine Kameraden decken ihn mit einer Decke zu.","Die Maschine ist so schwer beschädigt, dass sie nie wieder fliegen wird.","Man beschließt, ihn darin zu lassen.","Die Besatzung versammelt sich auf dem Flugdeck.","Ein Gebet.","Ein Hornist bläst.","Dann schieben Matrosen das Flugzeug über das Heck ins Meer, mit Deen an Bord.","Zwei Avenger fliegen über die Stelle.","Ein letzter Gruß."],
 'en': ["November 5, 1944.","A torpedo bomber returns to the USS Essex.","In the rear turret sits Loyce Edward Deen, 23 years old, an aerial gunner.","Over Manila, anti-aircraft fire hit him.","His shipmates cover him with a blanket.","The aircraft is so badly damaged it will never fly again.","They decide to leave him inside.","The crew gathers on the flight deck.","A prayer.","A bugler plays.","Then sailors push the plane over the stern into the sea, with Deen still aboard.","Two Avengers fly over the spot.","A final salute."],
 'es': ["5 de noviembre de 1944.","Un avión torpedero regresa al USS Essex.","En la torreta trasera va Loyce Edward Deen, 23 años, artillero.","Sobre Manila, el fuego antiaéreo lo alcanzó.","Sus compañeros lo cubren con una manta.","El avión está tan dañado que nunca volverá a volar.","Deciden dejarlo dentro.","La tripulación se reúne en la cubierta de vuelo.","Una oración.","Suena una corneta.","Luego, los marineros empujan el avión por la popa al mar, con Deen a bordo.","Dos Avenger sobrevuelan el lugar.","Un último saludo."],
 'pt': ["5 de novembro de 1944.","Um bombardeiro torpedeiro volta ao USS Essex.","Na torre traseira está Loyce Edward Deen, 23 anos, artilheiro.","Sobre Manila, o fogo antiaéreo o atingiu.","Seus companheiros o cobrem com um cobertor.","O avião está tão danificado que nunca mais vai voar.","Decidem deixá-lo lá dentro.","A tripulação se reúne no convés de voo.","Uma oração.","Um corneteiro toca.","Então os marinheiros empurram o avião pela popa para o mar, com Deen a bordo.","Dois Avengers sobrevoam o local.","Uma última saudação."],
}
def place(lang):
    at, prev = [], 0
    for (a, b), t in zip(SEG[lang], TARGET):
        s = max(t, prev + 0.25); at.append(s); prev = s + (b - a)
    return at
def ts(s):
    ms = int(round(s * 1000)); return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"
def srt(lang, timing, path):
    out = []
    for i, ((a, b), s, txt) in enumerate(zip(SEG[timing], place(timing), TXT[lang])):
        e = s + (b - a) + 0.4
        nxt = place(timing)[i + 1] if i + 1 < len(TARGET) else 69.6
        e = min(e, nxt - 0.03)
        out.append(f"{i+1}\n{ts(s)} --> {ts(e)}\n" + "\n".join(textwrap.wrap(txt, 42)) + "\n")
    open(path, 'w').write("\n".join(out))
def mix(lang, out):
    at = place(lang); fc = []; labs = []
    for i, ((a, b), s) in enumerate(zip(SEG[lang], at)):
        d = int(s * 1000)
        fc.append(f"[1:a]atrim={max(0,a-0.04)}:{b+0.06},asetpts=PTS-STARTPTS,afade=in:d=0.03,afade=out:st={b-a+0.03}:d=0.07,adelay={d}|{d}[s{i}]"); labs.append(f"[s{i}]")
    fc.append("".join(labs) + f"amix=inputs={len(labs)}:normalize=0,loudnorm=I=-15:TP=-2,aresample=48000,aformat=channel_layouts=stereo,apad,asplit[vo][sc]")
    fc.append("[0:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-19:TP=-3,apad=whole_dur=69.7[bed0]")
    fc.append("[bed0][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[bed]")
    fc.append("[bed][vo]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95,atrim=0:69.7[a]")
    subprocess.run(['ffmpeg','-v','error','-y','-i','clean.mp4','-i',f'vo_{lang}.mp3','-filter_complex',';'.join(fc),'-map','[a]','-c:a','aac','-b:a','256k',out], check=True)
    print(lang, 'last sentence ends', round(at[-1] + SEG[lang][-1][1] - SEG[lang][-1][0], 2), 'shifts', [round(x - t, 2) for x, t in zip(at, TARGET) if x - t > 0.01])
os.makedirs(f'{OUT}/social/dub', exist_ok=True); os.makedirs(f'{OUT}/untertitel', exist_ok=True)
for l in ('de', 'en', 'es', 'pt'):
    mix(l, f'{OUT}/social/dub/Deen_audio_{l}.m4a')
for l in ('de', 'en', 'es', 'pt'):
    srt(l, 'de', f'{OUT}/untertitel/Deen_YT.{l}.srt')       # timed to the German voice (YouTube video)
    srt(l, l, f'{OUT}/social/dub/Deen_FB.{l}.srt')          # timed to each language's own voice
