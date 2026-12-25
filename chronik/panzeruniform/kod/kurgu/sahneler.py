"""Siyah Panzer üniforması: (cümledeki başlangıç ifadesi, görüntü, yazılar, geçiş, parlayan parçalar). Başlık ve bölüm kartı yok."""
import sys, os
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + '/../../../stahlhelm/kod/kurgu')
import motor as mo
from motor import *
mo.SRC.update({'F6Z': '../f3/k/F6_zeitlupe.mp4', 'F1': '../f3/k/F1_Panzerspaehwagen.mp4', 'F2': '../f3/k/F2_Panzer_III_mit_Infanterie.mp4', 'F3': '../f3/k/F3_Blick_vom_Turm.mp4', 'F4': '../f3/k/F4_Turm_nah.mp4', 'F5': '../f3/k/F5_Panzerverband.mp4', 'F6': '../f3/k/F6_Zwei_Panzer.mp4', 'F7': '../f3/k/F7_Halt_im_Gelaende.mp4'})
KU = (20, 100, 1400, 787)
from ozel import *
def V(k, t0, hiz=1., dy=0, z=(1., 1.07), br=1., son=1e9): return Film(k, t0, hiz, box=KU, z=z, dy=dy, br=br, son=son)
P = lambda a, b, par=(50, 0), dz=.08, **k: Foto('p08.jpg', a, b, par=par, dz=dz, sat=.72, **k)
F = lambda n, a, b, par=(70, 0), dz=.09, sat=.55, **k: Foto(n, a, b, par=par, dz=dz, sat=sat, **k)
def R(n, a, b, par=(80, 0), dz=.10, sat=.42, rel=True, **k): f = Foto(n, a, b, par=par, dz=dz, sat=sat, **k); f.rel = rel; return f
B, M = Belge, Miger
REK = ('C', 'REKONSTRUKTION'); W2 = 'W'
S = [
# Hook
('Dieser Mann trägt', P((.50, .30, .345), (.50, .40, .355), dz=.10), [], 'c'),
('und am Kragen zwei', P((.46, .62, .30), (.46, .636, .235)), [], 'g', [('kopf', 'zwei Totenköpfe')]),
('und trotzdem gehört', P((.60, .62, .22), (.725, .632, .115), dz=.06), [('W', 'NICHT DIE SS', 'nicht zur')], 'g', [('kopf', 0)]),
('Im Krieg sollen', V('F5', 1.6, .75, z=(1., 1.12)), [], 's'),
('in solchen Jacken', V('F3', 9.4, .7, z=(1., 1.12)), [], 'd'),
('weil man sie für', P((.50, .37, .36), (.50, .345, .30), br=.80), [], 'q', [('kopf', -1)]),
('Am Ende dieses Videos', P((.50, .72, .36), (.50, .745, .36)), [], 'g', [('kopf', 'den Unterschied'), ('adler', 'drei Stellen'), ('rosa', 'auf diesem')]),
('Die Verfügung, mit', F('f09.jpg', (.55, .42, .84), (.55, .36, .58), dz=.12), [('W', '1934', None), ('W3', 'GEHEIM', 'war geheim,')], 'l'),
('und den Grund für', R('r_kopf.jpg', (.80, .74, .42), (.70, .70, .30)), [('W', 'WARUM SCHWARZ?', 'das Schwarz')], 'p'),
# Öl
('Die Antwort liegt', Oel('fall', (.50, .50, .98), (.50, .52, .86)), [], 'b'),
('Auf feldgrauem Tuch', Oel('feld', (.36, .53, .62), (.36, .54, .68)), [('W', 'FELDGRAU', None)], 'g'),
('Auf Schwarz verschwindet', Oel('schwarz', (.70, .55, .52), (.67, .55, .62)), [('W', 'SCHWARZ', None)], 'g'),
('Und ein Panzer ist', V('F1', 3.45, .8), [], 's'),
('Fett sitzt an', R('r_rad.jpg', (.34, .50, .86), (.42, .52, .62)), [REK], 'k'),
('Kraftstoff an den', R('r_rad.jpg', (.56, .56, .48), (.59, .52, .38)), [], 'g'),
('Ruß am Verschluss', R('r_innen2.jpg', (.62, .32, .42), (.70, .30, .32), br=1.7), [REK], 'q'),
('Den Grund für die', F('f03.jpg', (.45, .245, .30), (.45, .21, .345)), [], 'd'),
('Der Stoff sei schwarz', B('b45.jpg', (.66, .235, .34), (.67, .235, .24), aci=(-2, 1), vur=[(.812, .194, .85, .208, .2), (.495, .2095, .838, .2235, .5)], net=[(.47, .16, .87, .24)], tr=[('(Schwarz gefärbt, um Schmutz\nund Fettflecken zu verbergen.)', .672, .268, .37, 1.0)], sat=.12), [('C', 'US-HANDBUCH TM-E 30-451, MÄRZ 1945')], 'p'),
('Die Briten hatten', F('f12.jpg', (.40, .42, .86), (.36, .45, .66)), [('W', '1924', '1924')], 's'),
('und ihrem Panzerkorps', F('f12.jpg', (.52, .55, .66), (.62, .50, .60), par=(-70, 0)), [('C', 'BRITISCHER PANZER IN DEUTSCHER HAND, 1918')], 'g'),
# Blatt 7
('Berlin, 17. November', B('b34t.jpg', (.50, .228, .27), (.50, .224, .20), aci=(-3, -1.5), vur=[(.335, .211, .665, .237, .7)], sat=.12, bula=False), [('W', '17. NOVEMBER 1934', None)], 'b'),
('Das Reichswehrministerium verschickt', B('b34t.jpg', (.5, .20, .44), (.48, .17, .46), aci=(-1, -1), sat=.12, bula=False), [], 'g'),
('Oben steht:', B('b34t.jpg', (.36, .11, .32), (.35, .095, .25), aci=(0, 1), vur=[(.065, .062, .50, .093, 'Nur für den')], sat=.12, bula=False), [], 'g'),
('Auf Seite 23', B('b34.jpg', (.36, .66, .42), (.33, .70, .28), aci=(2, 0), vur=[(.07, .682, .48, .716, 'Nummer 85')], sat=.12, bula=False), [], 'w'),
('Sie ist für Besatzungen', V('F7', 10.42, .6, z=(1., 1.06), son=13.12), [], 'd'),
('denn der Versailler', F('f09.jpg', (.52, .30, .50), (.55, .42, .74), par=(-70, 0), dz=.12), [('W', 'PANZER VERBOTEN', 'verbietet')], 'f'),
('Das Blatt spricht', B('b34.jpg', (.70, .225, .34), (.72, .222, .22), aci=(-2, 1), vur=[(.545, .2, .95, .239, .5)], net=[(.52, .19, .96, .245)], sat=.12), [('W', '„NACHBILDUNGEN“', 'von Nachbildungen')], 'p'),
('Die Liste ist', P((.50, .56, .36), (.50, .52, .36)), [], 'q', []),
('Eine Schutzmütze', R('r_muetze.jpg', (.31, .46, .60), (.29, .44, .48)), [REK, ('W', 'SCHUTZMÜTZE', None)], 'k'),
('Eine Feldjacke.', P((.50, .68, .36), (.50, .70, .36)), [('W', 'FELDJACKE', None)], 'w', [('jacke', -1)]),
('Eine Feldhose aus', F('f05.jpg', (.45, .60, .46), (.455, .63, .34), dz=.12), [('W', 'FELDHOSE', None)], 'w'),
('Ein dunkelgraues Hemd', P((.47, .60, .26), (.47, .595, .23)), [('W', 'HEMD', None)], 'w', [('hemd', -1)]),
('Ein schwarzer Schlips', P((.47, .60, .25), (.48, .62, .20)), [('W', 'SCHLIPS', None)], 'g', [('schlips', 0)]),
('Kosten für einen', B('b34.jpg', (.70, .82, .32), (.72, .835, .20), aci=(1, -1), vur=[(.53, .829, .88, .846, .5)], sat=.12, bula=False), [], 'p'),
('Warum der Stoff', B('b34.jpg', (.60, .56, .66), (.5, .5, 1.00), aci=(-1, -2), sat=.10, bula=False), [], 'g'),
# Enge
('Auch der Schnitt', V('F4', 4.0, .9, dy=20), [], 'b'),
('Im Inneren ist', R('r_innen2.jpg', (.40, .54, .57), (.37, .60, .48), br=1.6), [], 'k'),
('Fünf Männer sitzen', F('f03.jpg', (.52, .235, .285), (.51, .215, .25)), [('W', 'FÜNF MANN', None)], 'd'),
('dicht an Hebeln', R('r_innen2.jpg', (.36, .68, .42), (.34, .70, .30), br=1.4), [REK], 'q'),
('Darum ist die Jacke', P((.50, .66, .36), (.50, .70, .36)), [('W', 'KURZ UND ENG', 'kurz und')], 'p', [('jacke', -1)]),
('Außen hat sie', P((.50, .70, .36), (.54, .73, .30)), [('W', 'KEINE TASCHEN', None)], 'g', [('jacke', 0)]),
('Die unteren Knöpfe', P((.55, .85, .28), (.60, .87, .22)), [('T', 'VERDECKTE KNOPFLEISTE', .655, .905, 210, -150, 'verschwinden unter')], 'g', [('jacke', 0)]),
('Die Vorderseite liegt', P((.48, .73, .30), (.52, .74, .24)), [('W', 'DOPPELT GELEGT', 'doppelt übereinander')], 'g', [('jacke', 0)]),
('Die gepolsterte Mütze', R('r_muetze.jpg', (.29, .42, .52), (.33, .40, .44)), [REK], 'd'),
('doch zu den Kopfhörern', V('F6Z', .04, .28, z=(1., 1.06), son=1.30), [('W', 'KOPFHÖRER', None)], 'q'),
('Im März 1940', P((.48, .20, .34), (.48, .195, .26)), [('W', 'MÄRZ 1940', None)], 'l', [('muetze', 'flache schwarze')]),
('Auf fast allen', F('f04.jpg', (.555, .40, .50), (.555, .36, .34)), [], 'd'),
# Begehrt
('Die neue Uniform', F('f05.jpg', (.50, .55, .84), (.47, .60, .52), dz=.12), [], 'b'),
('Schon im Sommer', B('b35.jpg', (.30, .30, .36), (.28, .305, .25), aci=(-2, 1), vur=[(.06, .267, .485, .288, .3), (.05, .307, .48, .321, 'Infanterietruppenteile und')], sat=.12, bula=False), [], 'p'),
('Der Oberbefehlshaber des', V('F2', .3, .78, son=4.66), [], 'd'),
('Es sind nur', B('b35.jpg', (.29, .355, .30), (.27, .362, .22), aci=(1, -1), vur=[(.05, .343, .48, .381, .4)], net=[(.03, .29, .50, .385)], sat=.12), [], 'q'),
# Totenkopf
('Am Kragen sitzt', R('r_kopf.jpg', (.50, .46, .86), (.49, .52, .52), par=(120, 0), dz=.14), [REK], 'b'),
('Woher er kommt', R('r_kopf.jpg', (.49, .50, .50), (.50, .48, .36), par=(-90, 0), dz=.12), [], 'g'),
('Eine Spur führt', F('f10.jpg', (.47, .20, .40), (.48, .26, .47), sat=.5), [('W', 'LEIBHUSAREN', 'preußischen Leibhusaren'), ('C', 'GENERAL VON MACKENSEN IN HUSARENUNIFORM')], 's'),
('die ihn schon', F('f16.jpg', (.52, .20, .42), (.66, .155, .27), par=(0, 0), dz=0., sat=.30), [('C', 'ZEICHNUNG: RICHARD KNÖTEL, 1899')], 'd'),
('Die andere führt', F('f12.jpg', (.50, .42, .72), (.42, .40, .56), dz=.12), [], 'l'),
('Ein Abzeichen für', Stapel(F('f11.jpg', (.33, .42, .74), (.27, .38, .52), dz=.12), 'c_kopf.png', 960, 380, 430, 'ein Totenkopf'), [('W', '1921', 'gestiftet 1921,')], 's'),
('Eine Verfügung, die', B('b40m.jpg', (.30, .24, .34), (.68, .66, .30), aci=(-2, 1.5), sat=.12, bula=False), [('W', 'KEIN BELEG', 'nicht gefunden')], 'p'),
('Sicher ist, wie', R('r_kopf.jpg', (.52, .48, .42), (.50, .50, .56), par=(90, 0)), [], 'k'),
('Die Besatzungen der', F('f06.jpg', (.62, .62, .80), (.67, .69, .46), dz=.12), [('W', 'STURMGESCHÜTZ', 'der Sturmgeschütze'), ('W3', 'FELDGRAU', 'in Feldgrau,')], 'd'),
('und im Januar 1943', B('b43.jpg', (.70, .12, .34), (.72, .145, .23), aci=(-2, 1), vur=[(.545, .055, .895, .091, .4), (.505, .169, .935, .195, 'ausdrücklich verbieten')], sat=.12, bula=False), [], 'p'),
# Verwechslung
('Denselben Schädel trug', M([('c_kopf.png', 960, 460, 900)], z=(1., 1.16), don=(-50, 50), sat=.35), [('W', '1923', None)], 'b'),
('und seit 1932', R('r_kopf.jpg', (.86, .30, .46), (.80, .66, .40), par=(60, 0)), [('W', '1932', None)], 'q'),
('Im Krieg kämpfte', V('F2', 5.45, .74), [], 's'),
('Ihre Panzerbesatzungen aber', V('F6Z', 1.98, .54, son=4.42), [('W', 'SCHWARZE JACKE', 'die schwarze')], 'd'),
('So trugen zwei', M([('c_heer.png', 540, 450, 780), ('c_runen.png', 1390, 450, 860)], z=(1., 1.06), sat=.9, gir=(-1, .4), br=1.6), [('Y', 'HEER', 'WAFFEN-SS')], 'k'),
('Es gibt Berichte', Kareler('of', .85), [('C', 'GEFANGENE DEUTSCHE OFFIZIERE, SEPTEMBER 1944')], 'd'),
('Wie oft das', V('F3', 10.2, .6, z=(1.10, 1.0), son=12.15), [('W', 'NICHT BELEGT', 'nicht belegt')], 'q'),
('Und die Uniform sagt', P((.50, .78, .34), (.50, .72, .36), br=.9), [], 'd', [('jacke', -1)]),
('An Verbrechen waren', Kareler('war', 1., 3, e=70), [('C', 'WARSCHAU, 1939')], 's'),
# Belgorod
('Dieses Foto ist', F('f01.jpg', (.52, .48, .82), (.48, .46, .74), dz=.10, sat=.72), [('C', 'ORIGINALES FARBFOTO')], 'b'),
('Franz Grasser nahm', F('f01.jpg', (.47, .46, .62), (.42, .43, .46), par=(-70, 0), dz=.10, sat=.72), [('W', 'BELGOROD, 1943', 'im Raum')], 'g'),
('Vor dem hellen', F('f02.jpg', (.44, .42, .74), (.42, .38, .46), dz=.10, sat=.72), [], 'd'),
('Was im Panzer', F('f15.jpg', (.62, .48, .70), (.605, .45, .44), dz=.10), [], 'k'),
('Im Mai 1941', V('F1', .1, .56), [('W', 'MAI 1941', None)], 'l'),
('einen Anzug aus', B('b41.jpg', (.72, .16, .34), (.73, .175, .22), aci=(-2, 1), vur=[(.525, .171, .945, .184, .3)], sat=.12, bula=False), [], 'p'),
('Er wurde über', V('F3', .6, .85), [], 'd'),
('und die Verfügung nennt', B('b41.jpg', (.72, .11, .30), (.73, .115, .22), aci=(1, -1), vur=[(.525, .106, .945, .133, 'den Zweck:')], sat=.12, bula=False), [], 'q'),
('Später trugen ihn', V('F7', .3, .85), [], 'd'),
('Die Uniform, die', R('r_kopf.jpg', (.84, .62, .44), (.76, .72, .34), par=(70, 0)), [], 'k'),
('musste nun selbst', F('f07.jpg', (.55, .48, .80), (.53, .45, .56), dz=.12), [], 's'),
# Foto lesen
('Zurück zu dem Mann', P((.50, .36, .32), (.50, .40, .36), dz=.10), [], 'b'),
('Erstens der Kragen.', P((.46, .62, .30), (.46, .634, .235)), [('N', 1, 'KRAGEN')], 'g', [('kopf', 'Kragen. Auf')]),
('Bei der Waffen-SS standen', M([('c_runen.png', 540, 450, 860), ('c_rang.png', 1390, 450, 860)], z=(1., 1.05), sat=.9, gir=(-1, 'und Dienstgrad,'), br=1.6), [('Y', 'RUNEN', 'DIENSTGRAD'), ('C', 'KRAGENSPIEGEL DER WAFFEN-SS, SCHEMA')], 'q'),
('nur die Division', M([('c_tk.png', 960, 420, 1080)], z=(1., 1.12), don=(-40, 40), sat=.9, br=1.6), [('W', 'DIVISION TOTENKOPF', None)], 'd'),
('Zweitens der Adler.', P((.34, .86, .28), (.20, .915, .17), dz=.05), [('N', 2, 'ADLER')], 'k', [('adler', 'Adler. Er')]),
('bei der Waffen-SS saß', P((.60, .74, .36), (.55, .74, .36)), [('T', 'WAFFEN-SS: LINKER ÄRMEL', .945, .775, -230, 130, 'am linken')], 'g', []),
('Drittens die farbige', P((.46, .62, .30), (.64, .635, .20)), [('N', 3, 'FARBIGE KANTE')], 'g', [('rosa', 'farbige Kante')]),
('Bei den meisten', P((.72, .63, .18), (.70, .632, .145), dz=.05), [('W', 'ROSA', None)], 'g', [('rosa', 0)]),
('und ab 1942', P((.70, .632, .145), (.60, .63, .22), dz=.05), [('W', 'AB 1942 OHNE KANTE', None)], 'g', [('rosa', 0)]),
('Das Foto stammt', P((.50, .50, .36), (.50, .44, .36)), [('W', 'SPÄTSOMMER 1941', 'Spätsommer 1941,')], 'g', []),
('Drei Blicke, und', P((.50, .72, .36), (.50, .74, .36)), [('W3', 'HEER', 'zum Heer.')], 'g', [('kopf', -1), ('adler', -1), ('rosa', -1)]),
('Was er in', P((.50, .36, .34), (.49, .335, .26), dz=.10), [], 'g', []),
('Sie verrät nur', V('F7', 5.2, .85), [], 'd'),
('in dem jeder', Oel('ende', (.30, .54, .60), (.50, .52, .98)), [], 's'),
]
S = [s if len(s) > 4 else (*s, None) for s in S]
