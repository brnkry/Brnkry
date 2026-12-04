# English subtitle track for the German Juutilainen short, timed to the German words (words.json): one cue per German sentence
import json, os
K = os.path.dirname(os.path.abspath(__file__)) + '/'; W_ = json.load(open(K + 'words.json'))
CUES = [
 ("437 Feindflüge.", "437 combat missions."),
 ("94 Abschüsse.", "94 victories."),
 ("Und in all diesen Jahren traf ihn kein einziger feindlicher Jäger.", "And in all those years, not a single enemy fighter ever hit him."),
 ("Finnlands erfolgreichster Jagdflieger: Ilmari Juutilainen.", "Finland's most successful fighter pilot: Ilmari Juutilainen."),
 ("Der junge Mann aus Lieksa im Osten Finnlands tritt 1932 in die Streitkräfte ein und wird Pilot, so gut, dass man ihn bald zum Fluglehrer macht.", "The young man from Lieksa in eastern Finland joins the armed forces in 1932 and becomes a pilot, so good that he is soon made a flight instructor."),
 ("Eine Beförderung zum Offizier lehnt er ab.", "He turns down a promotion to officer."),
 ("Er fürchtet, dann nicht mehr fliegen zu dürfen.", "He fears he would no longer be allowed to fly."),
 ("Im Winter 1939 greift die Sowjetunion Finnland an.", "In the winter of 1939 the Soviet Union attacks Finland."),
 ("Am 19. Dezember schießt Juutilainen mit seiner veralteten Fokker seinen ersten Bomber ab.", "On 19 December, flying his outdated Fokker, Juutilainen shoots down his first bomber."),
 ("Nach dreieinhalb Monaten ist der Krieg vorbei, und Finnland muss Gebiete abtreten.", "After three and a half months the war is over, and Finland has to give up territory."),
 ("1941 kämpft Finnland erneut gegen die Sowjetunion, diesmal an der Seite Deutschlands.", "In 1941 Finland fights the Soviet Union again, this time alongside Germany."),
 ("Juutilainen fliegt jetzt eine Brewster, ein amerikanisches Jagdflugzeug, das anderswo als Fehlschlag gilt.", "Juutilainen now flies a Brewster, an American fighter considered a failure elsewhere."),
 ("Bei den Finnen funktioniert es überraschend gut.", "With the Finns it works surprisingly well."),
 ("Mit seiner Maschine BW-364 erzielt er 28 Abschüsse und erhält das Mannerheim-Kreuz.", "In his aircraft BW-364 he scores 28 victories and receives the Mannerheim Cross."),
 ("Im Sommer 1944 beginnt die große sowjetische Offensive auf der Karelischen Landenge, mit über tausend Flugzeugen.", "In the summer of 1944 the great Soviet offensive begins on the Karelian Isthmus, with more than a thousand aircraft."),
 ("Juutilainen fliegt inzwischen eine Messerschmitt Bf 109.", "By now Juutilainen flies a Messerschmitt Bf 109."),
 ("Am 30. Juni schießt er an einem einzigen Tag sechs Flugzeuge ab.", "On 30 June he shoots down six aircraft in a single day."),
 ("Zwei Tage zuvor hat er als einer von nur vier Männern das Mannerheim-Kreuz zum zweiten Mal erhalten.", "Two days earlier he had become one of only four men to receive the Mannerheim Cross a second time."),
 ("Unverwundbar ist er trotzdem nicht.", "Still, he is not invulnerable."),
 ("Mehrmals trifft ihn die Flak, einmal muss er notlanden.", "Anti-aircraft fire hits him several times, and once he has to make an emergency landing."),
 ("Am 3. September 1944 erzielt er seinen letzten Luftsieg.", "On 3 September 1944 he scores his last aerial victory."),
 ("Am nächsten Tag tritt der Waffenstillstand in Kraft, und Finnland muss erneut Gebiete abtreten.", "The next day the ceasefire takes effect, and Finland once again has to give up territory."),
 ("Nach dem Krieg fliegt Juutilainen Touristen in einem kleinen Flugzeug über Finnland.", "After the war Juutilainen flies tourists over Finland in a small plane."),
 ("Der Mann, der lieber Unteroffizier blieb, nur um weiter fliegen zu dürfen, starb 1999 an seinem 85. Geburtstag.", "The man who chose to stay a non-commissioned officer just so he could keep flying died in 1999, on his 85th birthday."),
]
def ts(t): h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60; return ('%02d:%02d:%06.3f' % (h, m, s)).replace('.', ',')
i = 0; out = []
for k, (de, en) in enumerate(CUES):
    n = len(de.split()); ws = W_[i:i + n]; assert [w[0] for w in ws] == de.split(), (de, [w[0] for w in ws]); i += n
    a = ws[0][1]; b = ws[-1][2] + 0.2
    if i < len(W_): b = min(b, W_[i][1] - 0.02)
    out.append('%d\n%s --> %s\n%s\n' % (k + 1, ts(a), ts(b), en))
assert i == len(W_)
open(K + '../untertitel/captions.en_US.srt', 'w').write('\n'.join(out)); print(len(out), 'cues')
