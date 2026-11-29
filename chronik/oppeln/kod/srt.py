# German and English SRT for the Oppeln-Bronikowski long film and the Shorts, timed by the word alignment (one cue per sentence, long ones split in two)
import sys, re, json
E = '/tmp/claude-0/-home-user-Brnkry/20fcd4ae-a45e-586b-9e5a-d5e860e017bc/scratchpad/oppeln/'
U = '/home/user/Brnkry/chronik/oppeln/untertitel/'
def words(d, off): return [(w, a + off, b + off) for w, a, b in json.load(open(E + d + '/words.json'))]
def sents(WD):
    out, cur = [], []
    for i, w in enumerate(WD):
        cur.append(w); prev = WD[i - 1][0].lower() if i else ''
        ordinal = re.fullmatch(r'([0-9]+|[IVX]+)\.', w[0]) and prev not in ('panzer-regiment', 'typ')
        if w[0][-1] in '.:?!' and not ordinal: out.append(cur); cur = []
    if cur: out.append(cur)
    return out
def ts(t): t = max(t, 0); ms = int(round(t * 1000)); return '%02d:%02d:%02d,%03d' % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)
def split2(s):
    if len(s) <= 84: return [s]
    w = s.split(); k = min(range(1, len(w)), key=lambda k: abs(len(' '.join(w[:k])) - len(s) / 2)); return [' '.join(w[:k]), ' '.join(w[k:])]
def build(WD, TX, out):
    S = sents(WD); assert len(S) == len(TX), (out, len(S), len(TX)); assert not any(re.search('[—–]', t) for t in TX); cues = []
    for i, (s, e) in enumerate(zip(S, TX)):
        a, b = s[0][1], s[-1][2]; nxt = S[i + 1][0][1] if i + 1 < len(S) else b + 1.5; b2 = min(b + 0.6, nxt - 0.05); p = split2(e)
        if len(p) == 1: cues.append((a, b2, e))
        else: m = a + (b - a) * len(p[0]) / len(e); cues += [(a, m, p[0]), (m, b2, p[1])]
    open(out, 'w').write('\n'.join(f'{k}\n{ts(a)} --> {ts(b)}\n{t}\n' for k, (a, b, t) in enumerate(cues, 1))); print(out, len(cues))
EN = [
"On the evening of 6 June 1944, German soldiers stood on the coast of Normandy near Lion-sur-Mer.",
"It was the only German counterattack that day to reach the sea.",
"The tanks of this attack were led by a man who had won Olympic gold in Berlin eight years earlier.",
"Not in a tank, but on a horse named Gimpel.",
"His name was Hermann von Oppeln-Bronikowski.",
"Weeks before the landing, Field Marshal Rommel had asked him a question.",
"Oppeln-Bronikowski answered with a single word.",
"And that word would prove right.",
"He was born in Berlin on 2 January 1899, the son of a Prussian general.",
"At 13 he entered cadet school, at 18 he went to the First World War with an uhlan regiment and received both classes of the Iron Cross.",
"After the war he remained a cavalry officer.",
"His great passion was horses, and he became one of Germany's best dressage riders.",
"August 1936, the Maifeld next to the Olympic Stadium in Berlin.",
"29 riders from eleven countries, two days of competition.",
"Riding for Germany:",
"Heinz Pollay on Kronos, Friedrich Gerhard on Absinth and Captain von Oppeln-Bronikowski on Gimpel.",
"Gimpel was a Trakehner, a warmblood from East Prussia, like Kronos and Absinth.",
"In the end the German team came out on top, ahead of France and Sweden.",
"Gold medal.",
"In the individual event Oppeln-Bronikowski and Gimpel finished tenth.",
"But the age of the horse was coming to an end.",
"The cavalry was turned into armoured troops, and the Olympic champion had to go with it.",
"In October 1941 he was in a tank himself, on the Eastern Front outside Tula.",
"In autumn 1942 he took over a panzer regiment on the Don.",
"In November Soviet armies encircled the 6th Army at Stalingrad.",
"His tanks stood against them, but they were far too weak.",
"On 1 January 1943 he received the Knight's Cross.",
"In the summer he fought at Kursk.",
"At the end of 1943 he came to France, to the 21st Panzer Division in Normandy.",
"He was given its panzer regiment, with more than a hundred Panzer IVs.",
"Everyone knew the invasion would come.",
"Only not when and where.",
"In May 1944 Rommel visited the regiment.",
"He asked Oppeln-Bronikowski what would happen if the invasion began before the reinforcements were in place.",
"His answer is said to have been just one word:",
"Catastrophe.",
"On the night of 6 June 1944 the Allies landed.",
"The 21st Panzer Division lay south of Caen, only a few kilometres from the coast.",
"It was the only panzer division that could have attacked at once.",
"But its commander was in Paris, Rommel in Germany.",
"And without orders the tanks were not allowed to move.",
"Hours passed.",
"The order only came in the morning, then it was changed.",
"The tanks had to pass through Caen, under air attack.",
"Only in the late afternoon could Oppeln-Bronikowski attack.",
"General Marcks is said to have told him:",
"If you don't throw the English into the sea, we have lost the war.",
"The tanks rolled north, towards the ridge at Périers.",
"British anti-tank guns and Shermans were waiting there.",
"Within minutes the first German tanks were burning.",
"The attack stalled.",
"But further west, panzer grenadiers found a gap between two landing beaches.",
"In the evening they reached the coast at Lion-sur-Mer.",
"For a moment, anything seemed possible.",
"Then, shortly after nine in the evening, hundreds of British gliders flew over them to land more troops.",
"The Germans feared being cut off and pulled back.",
"The chance was gone.",
"The 21st Panzer Division lost dozens of tanks that day.",
"For weeks afterwards Oppeln-Bronikowski fought for Caen.",
"In July 1944 he received the Oak Leaves to the Knight's Cross.",
"In November he took over the 20th Panzer Division on the Eastern Front, and in January 1945 he became a major general.",
"In April his division fought at Bautzen, in one of the last German counteroffensives of the war.",
"On 17 April 1945 he received the Swords to the Knight's Cross.",
"After the surrender he led his men west in small groups and was taken prisoner.",
"He was released in July 1947.",
"And then he went back to horses.",
"He advised on the founding of the Bundeswehr and trained the Canadian dressage team for the 1964 Olympic Games in Tokyo.",
"The American author Cornelius Ryan interviewed him for his book about D-Day, The Longest Day.",
"Hermann von Oppeln-Bronikowski died on 19 September 1966 in Gaißach in Upper Bavaria.",
"He was 67 years old.",
"An Olympic champion on a horse named Gimpel.",
"A panzer commander whose attack was the only one to reach the sea on D-Day.",
"And a man who, weeks before, had said in one word how that day would end."]
EN_S = [
"On the evening of 6 June 1944, German soldiers stood by the sea in Normandy.",
"It was the only German counterattack that day to get that far.",
"The tanks were led by an Olympic dressage champion.",
"His name was Hermann von Oppeln-Bronikowski.",
"In 1936 in Berlin, riding his horse Gimpel, a Trakehner from East Prussia, he won gold with the German team.",
"Then the rider became a panzer officer.",
"He fought before Stalingrad and at Kursk, and in 1944 he led the panzer regiment of the 21st Panzer Division in Normandy.",
"In May Rommel asked him what would happen if the invasion came too early.",
"His answer is said to have been just one word:",
"Catastrophe.",
"On D-Day his tanks were not allowed to move for hours.",
"Only in the afternoon could they attack.",
"In the evening panzer grenadiers reached the coast.",
"Then hundreds of British gliders flew over them, and the Germans pulled back.",
"The chance was gone.",
"After the war Oppeln-Bronikowski returned to horses and in 1964 trained the Canadian dressage team for the Olympics."]
if __name__ == '__main__':
    L, S = words('p1', 0.6), words('ks', 0.0)
    de = lambda WD: [' '.join(w[0] for w in s) for s in sents(WD)]
    build(L, de(L), U + 'captions.de.srt'); build(L, EN, U + 'captions.en_US.srt')
    build(S, de(S), U + 'short.de.srt'); build(S, EN_S, U + 'short.en_US.srt')
