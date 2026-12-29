"""Quellen und Einstellungen (Material) des Balkenkreuz-Films."""
SP = '/tmp/claude-0/s/732440802147/scratchpad/'
BK = SP + 'bk/'
V = BK + 'v'
KLIP = SP + 'bk_mat/up1/'
VT = 'fieldmatch=order=tff:combmatch=full:mode=pcn_ub,decimate,scale=640:480'
QUELLEN = {
    'fb': dict(f=SP + 'pz/hd/fb48.mp4', c=(14, 10, 1262, 712), takt='d5'),
    'npc': dict(f=SP + 'pz/f3/npc10661.mp4', takt='p23', vf='scale=655:480', wh=(655, 480), c=(10, 8, 644, 472)),
    'siw': dict(f=BK + 'roh/gov.archives.arc.44317.9.mpeg', halb=1, wh=(640, 480), c=(16, 30, 626, 450)),
    'pol3': dict(f=BK + 'roh/gov.archives.arc.44381.3.mpeg', vf='scale=640:480', wh=(640, 480), c=(18, 24, 628, 468)),
    'p388': dict(anfang=1, f=BK + 'roh/pol2_388.mpg', vf='scale=640:480', wh=(640, 480), c=(10, 10, 630, 470)),
    'p118': dict(anfang=1, f=BK + 'roh/pol2_118.mpg', vf='scale=640:480', wh=(640, 480), c=(10, 10, 630, 470)),
    'ws': dict(f=BK + 'roh/ws44.mpeg', vf=VT, wh=(640, 480), c=(8, 10, 632, 470)),
    'wpn': dict(f=BK + 'tig/wpn116.mpg', vf=VT, wh=(640, 480), c=(10, 10, 630, 470)),
    'r1': dict(anfang=1, f=BK + 'roh/rus_2320.mpg', vf=VT, wh=(640, 480), c=(10, 12, 630, 470)),
    'r2': dict(anfang=1, f=BK + 'roh/rus_2922.mpg', vf=VT, wh=(640, 480), c=(10, 12, 630, 470)),
    'alb': dict(f=BK + 'roh/alb.mp4', c=(114, 8, 740, 472), farbe=0),
    'gwf': dict(f=SP + 'ana/film/yt_TfVoyq6dRz4.mp4', c=(166, 12, 1124, 706), farbe=0),
    'adc': dict(f=BK + 'roh/111-adc-4218.mp4', takt='p23', vf='scale=655:480', wh=(655, 480), c=(12, 8, 644, 472)),
    'adc3': dict(f=BK + 'roh/111-adc-3853.mp4', takt='p23', vf='scale=655:480', wh=(655, 480), c=(12, 8, 644, 472)),
    'lb': dict(f=BK + 'dvids/b.mp4', c=(0, 0, 1024, 576), farbig=1),
    'lc': dict(f=BK + 'dvids/c.mp4', c=(0, 0, 1024, 576), farbig=1),
}
for k, n in dict(k04='04_Turm_hinten_weisses_Kreuz', k05='05_neues_Kreuz_114', k06='06_neues_Kreuz_625', k07='07_Blick_aus_dem_Panzer', k08='08_Stuka',
                 k09='09_Ostfront_Kreuz_2', k12='12_Sherman_Stern', k14='14_Koenigstiger_300_nah', k15='15_Panther_Turmnummer').items():
    QUELLEN[k] = dict(f=f'{KLIP}{n}_renkli.mp4', c=(0, 0, 1920, 1080), farbig=1, eigen=1)
QUELLEN['k01'] = dict(f='/root/.claude/uploads/20fcd4ae-a45e-586b-9e5a-d5e860e017bc/9b3cf513-download.mp4', c=(0, 0, 1920, 1080), farbig=1, eigen=1)
QUELLEN['k16'] = dict(f=SP + 'balkenkreuz_klipler/16_erbeuteter_Wagen_Kreuz.mp4', takt=None)
# t = Beginn in der Quelle (s); n = benoetigte Filmbilder (25 je Sekunde bei Tempo 1)
# Tabelle: Einstellung -> Quelle, Beginn, Filmzeit von/bis, Tempo (1 = jedes Bild einmal), Zusatz
MAT = {}


def e(sid, q, t, von, bis, tempo=1., nach=.9, vorl=0., **k):
    """nach = Ueberhang fuer den Uebergang (s Filmzeit), vorl = Vorlauf (s Filmzeit)"""
    MAT[sid] = dict(q=q, t=t, von=von, bis=bis, tempo=tempo, vorl=vorl, n=int(round((bis - von + nach + vorl) * 25 * tempo)) + 2, **k)


# --- Polen 1939
e('s01', 'fb', 992.36, 0, 4.10, 1.0, .7)
e('s02', 'p388', 10.1, 4.10, 6.44, sat=.45)
e('s03', 'fb', 176.9, 6.44, 9.52)
e('s04', 'fb', 988.95, 9.52, 11.48)
e('s05', 'fb', 57.95, 11.48, 18.98, .90, .6)      # eine lange Fahrt: Kreuz aus der Naehe, dann die ganze Kolonne
e('s07', 'fb', 78.75, 18.98, 25.80, .74, .6)
e('s10', 'p388', 24.95, 25.80, 31.54, 1.0, .5, sat=.45)
e('s09', 'k07', .55, 31.54, 34.24)
e('s08', 'p388', 20.5, 34.24, 36.12, sat=.45)
e('s11', 'fb', 498.6, 36.12, 38.26, .9, .6)
e('s12', 'k04', 0., 38.26, 44.28, .94, .3)
e('s13', 'fb', 72.75, 44.28, 47.38)
# --- der Befehl
e('s14', 'fb', 24.1, 47.38, 52.56)
e('s15', 'fb', 33.1, 52.56, 57.45, 1., .4)
e('s16', 'fb', 42.1, 57.45, 59.74, 1., .7)
e('s17', 'npc', 558.2, 59.74, 62.30, 1., .2, takt=None)
e('s18', 'npc', 602.1, 62.30, 65.12)
e('s19', 'siw', 158.3, 65.12, 67.90)
e('s20', 'siw', 184.0, 67.90, 69.82)
e('s21', 'fb', 219.1, 69.82, 74.18, 1., .4)
e('s22', 'npc', 304.4, 74.18, 77.88)
e('s23', 'k01', 0., 77.88, 83.02, .70, .5)
e('s24', 'pol3', 460.2, 83.02, 87.96)
# --- 1918
e('s26', 'alb', 408.75, 92.64, 95.50, .58)
e('s27', 'gwf', 1382.9, 95.50, 98.44)
e('s28', 'gwf', 1574.2, 98.44, 101.20, .72, .2)
e('s29', 'gwf', 1830.6, 119.64, 122.20)
# --- Oktober 1939
e('s30', 'npc', 492.0, 131.86, 136.62, .88, .4)
e('s31', 'fb', 144.1, 136.62, 140.38)
e('s32', 'siw', 100.4, 140.38, 144.28, 1., .3)
e('s33', 'siw', 9.7, 144.28, 149.00)
e('s36', 'k06', .2, 149.00, 152.06, 1.25)
e('s35', 'k05', 1.0, 152.06, 155.44)
e('s69', 'siw', 53.9, 155.44, 157.95)
e('s79', 'k16', .3, 157.95, 161.02)
# --- Luft
e('s37', 'npc', 387.5, 161.02, 167.12)
e('s38', 'siw', 116.2, 167.12, 169.70)
e('s39', 'siw', 65.0, 169.70, 175.02, 1., .3)
e('s40', 'siw', 320.35, 175.02, 177.80, .72, .3)
e('s41', 'siw', 326.4, 177.80, 180.58)
e('s42', 'k08', .2, 180.58, 183.10)
e('s43', 'pol3', 477.2, 183.10, 184.80)
e('s44', 'fb', 722.6, 184.80, 186.68)
e('s45', 'siw', 395.2, 186.68, 190.48, .95, .7)
# --- Beute
e('s46', 'siw', 263.45, 190.48, 194.46, .74, .3)
e('s47', 'r1', 12.95, 194.46, 197.00, .72, .2)
e('s48', 'r2', 10.15, 199.94, 204.18, .62, .3)
e('s49', 'npc', 532.2, 207.82, 210.20)
e('s50', 'npc', 547.0, 210.20, 212.00)
e('s51', 'k09', 1.4, 212.00, 214.46)
e('s52', 'adc', 267.0, 214.46, 217.36)
e('s53', 'k12', .1, 217.36, 223.34, 1., .3)
e('s54', 'adc', 428.8, 223.34, 227.00)
e('s55', 'adc', 184.6, 227.00, 230.30)
e('s56', 'adc', 517.3, 230.30, 233.74)
# --- Nummern
e('s57', 'ws', 759.75, 233.74, 236.10, .86, .3)
e('s58', 'k15', 1.0, 236.10, 239.44)
e('s59', 'wpn', 55.6, 239.44, 241.90)
e('s77', 'ws', 791.15, 241.90, 244.30, .78, .3)
e('s78', 'ws', 793.95, 244.30, 246.45, .9, .3)
e('s60', 'ws', 800.45, 246.45, 248.70)
e('s61', 'ws', 785.9, 248.70, 252.14, .46, .2)
e('s62', 'npc', 612.3, 252.14, 255.26, .72, .3)
e('s63', 'k14', .2, 255.26, 260.14, .82, .5)
e('s64', 'wpn', 49.7, 260.14, 264.00)
# --- Bundeswehr, Schluss
e('s65', 'lc', 125.6, 279.08, 283.00, ruhe=6)
e('s66', 'lb', 89.0, 283.00, 287.00)
e('s72', 'ws', 764.6, 287.00, 287.70)
e('s70', 'siw', 196.6, 287.70, 288.38, 1., .4)
e('s68', 'siw', 144.2, 288.38, 289.05, 1., .4)
e('s73', 'siw', 287.85, 291.70, 293.62, .52, .3)
e('s74', 'ws', 816.85, 293.62, 300.0, .33, .1)
# --- Platten fuer Uebergaenge
e('s75', 'npc', 561.0, 0, 1.3, 1., 0.)
e('s76', 'siw', 376.0, 0, 4.0, 1., 0.)
