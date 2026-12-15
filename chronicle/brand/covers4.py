# Four 9:16 covers in the fixed layout of the Yamamoto cover Boran picked (yama/code/thumbs.py, cover A):
# full-bleed portrait, logo centred at y 340 on a soft dark backing, big Oswald lines at y 1110 / 1250, yellow plate at y 1400 with a red rule.
# Positions never change; only the photo, the words and the sizes do. Swastikas: each project's own lib9.src (blur on the German channel).
import sys, os, importlib
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import numpy as np
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
VW, VH = 1080, 1920; MAXW = 780            # 780: keeps clear of the right-hand buttons (x > 930)
LOGO_Y, L1, L2, PL = 340, 1110, 1250, 1400  # fixed positions
def project(code):
    sys.path.insert(0, S + code); sys.modules.pop('lib9', None); L = importlib.import_module('lib9'); sys.path.pop(0); return L
def curve(can, a, c, b, col, w=9, head=30):
    """curved arrow a -> b through control point c, dark edge so it reads on the photo"""
    pts = [((1 - v) ** 2 * a[0] + 2 * (1 - v) * v * c[0] + v * v * b[0], (1 - v) ** 2 * a[1] + 2 * (1 - v) * v * c[1] + v * v * b[1]) for v in np.linspace(0, 1, 40)]
    L = Image.new('RGBA', can.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); e, q = pts[-1], pts[-4]; import math; ang = math.atan2(e[1] - q[1], e[0] - q[0])
    tri = [(e[0] + 8 * math.cos(ang), e[1] + 8 * math.sin(ang)), (e[0] - head * math.cos(ang - .5), e[1] - head * math.sin(ang - .5)), (e[0] - head * math.cos(ang + .5), e[1] - head * math.sin(ang + .5))]
    for wd, cl in ((w + 7, (0, 0, 0, 170)), (w, col + (255,))):
        d.line(pts[:-3], fill=cl, width=wd, joint='curve')
        d.polygon(tri, fill=cl) if wd == w else d.polygon([(x + 2, y + 2) for x, y in tri], fill=cl)
    can.alpha_composite(L)
def shared_arrows(can, fs, lines, pf, pl, py_, pb, col):
    """Wainwright: one arrow from the last word of line 1 (TO / VOR) and one from the first word of the plate's 2nd line (IT / ES) into the shared JAPAN"""
    f1, f2 = fs; s1, s2 = lines[0][0], lines[1][0]; w1 = s1.split(' ')[-1]
    x1 = VW / 2 - f1.getlength(s1) / 2; to_x = x1 + f1.getlength(s1[:-len(w1)]) + f1.getlength(w1) / 2; to_y = L1 + f1.size * 0.62   # starts clearly under TO
    jl, jr = VW / 2 - f2.getlength(s2) / 2, VW / 2 + f2.getlength(s2) / 2
    curve(can, (to_x, to_y), (to_x + 10, L2 - 10), (jr + 14, L2 - 8), col)
    k = len(pl) - 1; lh = (pb[3] - pb[1] - 24) / len(pl); iy = pb[1] + 12 + lh * (k + 0.5)
    it_x = VW / 2 - pf.getlength(pl[k]) / 2
    curve(can, (it_x - 14, iy), (pb[0] - 150, iy + 10), (jl - 16, L2 + 6), col)   # from right beside IT, over the plate, swinging out left and up
def build(code, img, crop, mark, lines, sub, sub_size, out, arrows=False):
    L = project(code); oswald = L.oswald; YEL, RED, WHITE, DARK = L.YEL, L.RED, L.WHITE, L.DARK
    def fitf(s, size, maxw=MAXW):
        f = oswald(size)
        while f.getlength(s) > maxw and size > 20: size -= 4; f = oswald(size)
        return f
    def T(can, y, s, size, col):
        f = fitf(s, size); La = Image.new('RGBA', can.size, (0, 0, 0, 0)); ImageDraw.Draw(La).text((VW / 2, y), s, font=f, fill=col + (255,), anchor='mm')
        sh = Image.new('RGBA', can.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 230), (0, 0), La.getchannel('A')); can.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)), (5, 9)); can.alpha_composite(La)
        return f
    def plate(can, y, s, size):
        """yellow plate; a long line goes onto two lines so the words stay big"""
        f = fitf(s, size, MAXW - 56)
        if '\n' in s:   # split given by the caller
            f = oswald(int(size * 0.9))
            while max(f.getlength(x) for x in s.split('\n')) > MAXW - 56: f = oswald(f.size - 4)
            y += 42
        elif f.size < size * 0.85 and ' ' in s:
            w_ = s.split(' '); k = min(range(1, len(w_)), key=lambda i: abs(len(' '.join(w_[:i])) - len(' '.join(w_[i:])))); s = ' '.join(w_[:k]) + '\n' + ' '.join(w_[k:])
            f = oswald(int(size * 0.9))
            while max(f.getlength(x) for x in s.split('\n')) > MAXW - 56: f = oswald(f.size - 4)
            y += 42   # two lines: centre a little lower, the plate stays between the big line and the bottom overlay
        d = ImageDraw.Draw(can); b = d.multiline_textbbox((VW / 2, y), s, font=f, anchor='mm', align='center', spacing=2); px, py = 28, 12
        s_ = Image.new('RGBA', can.size, (0, 0, 0, 0)); ImageDraw.Draw(s_).rectangle((b[0] - px + 8, b[1] - py + 10, b[2] + px + 8, b[3] + py + 10), fill=(0, 0, 0, 190)); can.alpha_composite(s_.filter(ImageFilter.GaussianBlur(14)))
        d = ImageDraw.Draw(can); d.rectangle((b[0] - px, b[1] - py, b[2] + px, b[3] + py), fill=YEL); d.multiline_text((VW / 2, y), s, font=f, fill=DARK, anchor='mm', align='center', spacing=2)
        d.rectangle((b[0] - px, b[3] + py + 14, b[0] - px + 150, b[3] + py + 24), fill=RED)
        return f, s.split('\n'), y, (b[0] - px, b[1] - py, b[2] + px, b[3] + py)
    def logo(can, a, bpart, h=80):
        """channel logo centred on the screen: white a, bpart on a yellow plate, red rule; soft dark backing like the Yamamoto cover"""
        f = oswald(int(h * 0.86)); d = ImageDraw.Draw(can); wa = d.textlength(a, font=f); wb = d.textlength(bpart, font=f); gap, pad = h * 0.06, h * 0.08
        x = VW / 2 - (wa + gap + 2 * pad + wb) / 2; y = LOGO_Y; cy = y + h * 0.48; xd = x + wa + gap + pad; b = d.textbbox((xd, cy), bpart, font=f, anchor='lm')
        s_ = Image.new('RGBA', can.size, (0, 0, 0, 0)); ImageDraw.Draw(s_).rounded_rectangle((x - h * 0.22, y - h * 0.16, b[2] + pad + h * 0.22, y + h * 1.12), h * 0.12, fill=(8, 9, 11, 170))
        can.alpha_composite(s_.filter(ImageFilter.GaussianBlur(6))); d = ImageDraw.Draw(can)
        d.text((x, cy), a, font=f, fill=WHITE, anchor='lm'); d.rectangle((b[0] - pad, b[1] - h * 0.08, b[2] + pad, b[3] + h * 0.07), fill=YEL)
        d.text((xd, cy), bpart, font=f, fill=DARK, anchor='lm'); d.rectangle((b[0] - pad, b[3] + h * 0.13, b[0] + h * 0.36, b[3] + h * 0.17), fill=RED)
    im = L.src(img) if hasattr(L, 'src') else Image.open(L.B + 'img/' + img + '.jpg').convert('RGB')
    cx, cy, z = crop; cw = min(im.width, im.height * VW / VH) / z; ch = cw * VH / VW
    x0 = min(max(im.width * cx - cw / 2, 0), im.width - cw); y0 = min(max(im.height * cy - ch / 2, 0), im.height - ch)
    can = im.resize((VW, VH), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch)).convert('RGB')
    can = ImageEnhance.Contrast(Image.blend(ImageEnhance.Color(can).enhance(0.85), Image.new('RGB', can.size, (92, 70, 40)), 0.10)).enhance(1.1).convert('RGBA')
    g = np.clip(np.minimum((np.arange(VH) - 1050 + 160) / 160, (1400 + 160 - np.arange(VH)) / 160), 0, 1) * 215   # dark band behind the text block
    B_ = Image.new('RGBA', can.size, (6, 7, 9, 0)); B_.putalpha(Image.fromarray(np.repeat(g.astype(np.uint8)[:, None], VW, 1))); can.alpha_composite(B_)
    logo(can, *mark)
    fs = [T(can, y, s, size, {'w': WHITE, 'y': YEL}[col]) for y, (s, size, col) in zip((L1, L2), lines)]
    pf, pl, py_, pb = plate(can, PL, sub, sub_size)
    if arrows: shared_arrows(can, fs, lines, pf, pl, py_, pb, WHITE)
    os.makedirs(os.path.dirname(out), exist_ok=True); can.convert('RGB').save(out, quality=93); return out
JOBS = {
 'yamamoto': ('yama/code', 's3-5', (0.5, 0.36, 1.12), ('C', 'P'), [('HE KNEW JAPAN', 130, 'w'), ('WOULD LOSE', 130, 'y')], 'THEN HE PLANNED PEARL HARBOR', 88, S + 'yama/thumbs/EN_A_He_Knew.jpg'),
 'rommel': ('en/code', 'r12', (0.48, 0.44, 1.12), ('C', 'P'), [('THE DESERT FOX', 130, 'w'), ('WHY HE TOOK POISON', 130, 'y')], 'HITLER GAVE HIM A CHOICE', 88, S + 'en/thumbs/EN_Desert_Fox_Poison.jpg'),
 'wainwright': ('wain/code', 'w08', (0.506, 0.56, 1.12), ('C', 'P'), [('1942: SURRENDERED TO', 130, 'w'), ('JAPAN', 158, 'y')], '1945: WATCHED IT SURRENDER', 88, S + 'wain/thumbs/EN_Wainwright_Arrows.jpg', True),
 'wainwright_de': ('wain/code', 'w08', (0.506, 0.56, 1.12), ('C', 'DM'), [('1942: KAPITULIERTE VOR', 130, 'w'), ('JAPAN', 158, 'y')], '1945: SAH ER\nES KAPITULIEREN', 88, S + 'wain/thumbs/DE_Wainwright_Kapitulation.jpg', True),
 'bader': ('bader/code', 'd11', (0.49, 0.5, 1.0), ('C', 'P'), [('THE RAF DROPPED', 130, 'w'), ('HIM A NEW LEG', 130, 'y')], 'IN THE MIDDLE OF A BOMBING RAID', 88, S + 'bader/thumbs/EN_Bader_New_Leg.jpg'),
 'bader_de': ('bader_de/code', 'd08', (0.55, 0.42, 1.2), ('C', 'DM'), [('DIE RAF WARF IHM', 130, 'w'), ('EIN NEUES BEIN AB', 130, 'y')], 'MITTEN IM BOMBENANGRIFF', 88, S + 'bader_de/thumbs/DE_Bader_Neues_Bein.jpg'),
 'udet_de': ('ju87/code', 'cov', (0.5, 0.5, 1.0), ('C', 'DM'), [('ER GAB DER STUKA', 130, 'w'), ('IHRE SIRENE', 150, 'y')], 'SEIN TOD WURDE VERTUSCHT', 88, S + 'ju87/thumbs/DE_Udet_Sirene.jpg'),
 'udet': ('ju87en/code', 'cov_en', (0.5, 0.5, 1.0), ('C', 'P'), [('HE GAVE THE STUKA', 130, 'w'), ('ITS SIREN', 150, 'y')], 'HIS DEATH WAS COVERED UP', 88, S + 'ju87en/thumbs/EN_Udet_Siren.jpg'),
 'laconia': ('lac/code', 'cov', (0.53, 0.30, 1.25), ('C', 'DM'), [('ER RETTETE', 140, 'w'), ('SEINE OPFER', 150, 'y')], 'DANN KAMEN DIE BOMBEN', 84, S + 'lac/thumbs/DE_Laconia.jpg'),
 'kretschmer': ('kret/code', 'cov', (0.5, 0.42, 1.05), ('C', 'DM'), [('OTTO KRETSCHMER', 120, 'w'), ('47 SCHIFFE', 170, 'y')], 'DANN 6 JAHRE GEFANGEN', 84, S + 'kret/thumbs/DE_Kretschmer.jpg'),
 'greif': ('greif/code', 'cov', (0.52, 0.56, 1.05), ('C', 'DM'), [('UNTERNEHMEN', 120, 'w'), ('GREIF', 200, 'y')], 'DEUTSCHE IN US-UNIFORM', 84, S + 'greif/thumbs/DE_Unternehmen_Greif.jpg'),
 'rommel_short': ('romS/code', 'cov', (0.5, 0.5, 1.0), ('C', 'DM'), [('ERWIN ROMMEL', 160, 'y'), ('DER WÜSTENFUCHS', 130, 'w')], 'GETÖTET VOM EIGENEN REGIME', 72, S + 'romS/thumbs/DE_Rommel_Short.jpg'),
 'tiger131': ('t131/code', 'cov', (0.5, 0.5, 1.0), ('C', 'DM'), [('TIGER I', 190, 'y'), ('FÄHRT BIS HEUTE', 112, 'w')], 'DER EINZIGE DER WELT', 84, S + 't131/thumbs/DE_Tiger131.jpg'),
 'knispel': ('knis/code', 'cov', (0.5, 0.5, 1.0), ('C', 'DM'), [('KURT KNISPEL', 130, 'w'), ('168 ABSCHÜSSE?', 140, 'y')], 'BIS HEUTE NICHT BELEGT', 88, S + 'knis/thumbs/DE_Knispel_168.jpg'),
 'doenitz': ('doen/code', 'cov', (0.5, 0.5, 1.0), ('C', 'DM'), [('HITLERS NACHFOLGER', 130, 'w'), ('VOR DER SCHULKLASSE', 124, 'y')], 'OHNE EIN WORT DER REUE', 88, S + 'doen/thumbs/DE_Doenitz_Schulklasse.jpg'),
 'egon': ('egon/code', '98', (0.5, 0.5, 1.0), ('C', 'DM'), [('EGON MAYER', 140, 'w'), ('VON VORNE', 160, 'y')], 'GEGEN DIE BOMBERFORMATIONEN', 80, S + 'egon/thumbs/DE_Egon_Mayer.jpg'),
 'bismarck': ('bism/code', 'covl', (0.5, 0.5, 1.0), ('C', 'DM'), [('BISMARCK', 170, 'w'), ('EIN TORPEDO', 150, 'y')], 'UND ALLES WAR VORBEI', 84, S + 'bism/thumbs/DE_Bismarck.jpg'),
 'jungen1945': ('jungen/code', 'cov', (0.5, 0.5, 1.0), ('C', 'DM'), [('KEIN SOLDAT', 150, 'w'), ('EIN JUNGE', 170, 'y')], 'FRÜHJAHR 1945', 88, S + 'jungen/thumbs/DE_Jungen_1945.jpg'),
 'prien': ('prien/code', 'cov', (0.5, 0.45, 1.0), ('C', 'DM'), [('GÜNTHER PRIEN', 130, 'w'), ('SPURLOS', 170, 'y')], 'VERSCHWUNDEN IM ATLANTIK', 84, S + 'prien/thumbs/DE_Prien.jpg'),
 'schnaufer': ('schn/code', 'cov', (0.5, 0.40, 1.0), ('C', 'DM'), [('HEINZ-WOLFGANG', 104, 'w'), ('SCHNAUFER', 150, 'y')], 'DAS GESPENST VON ST. TROND', 80, S + 'schn/thumbs/DE_Schnaufer.jpg'),
 'wick': ('wick/code', '101I-404-0532-18A', (0.44, 0.5, 1.0), ('C', 'DM'), [('HELMUT WICK', 140, 'w'), ('NIE GEFUNDEN', 150, 'y')], 'NACH SEINEM 56. LUFTSIEG', 84, S + 'wick/thumbs/DE_Wick.jpg'),
 'kittel': ('kittel/code', 'p_portrait', (0.5, 0.36, 1.0), ('C', 'DM'), [('OTTO KITTEL', 140, 'w'), ('267 LUFTSIEGE', 140, 'y')], 'GETROFFEN VON EINER IL-2', 80, S + 'kittel/thumbs/DE_Kittel.jpg'),
 'teil3': ('t3cov/code', 'wagen', (0.62, 0.5, 1.0), ('C', 'DM'), [('FRANKREICH', 140, 'w'), ('IN 6 WOCHEN', 150, 'y')], 'DEUTSCHLAND IM 2. WELTKRIEG · TEIL 3', 64, S + 't3cov/thumbs/DE_Teil3_Short.jpg'),
 'allerberger': ('allb2/code', 'a07', (0.5, 0.30, 1.0), ('C', 'DM'), [('SEPP ALLERBERGER', 140, 'w'), ('257 ABSCHÜSSE', 150, 'y')], 'ERST MG-SCHÜTZE, DANN SCHARFSCHÜTZE', 64, S + 'allb2/thumbs/DE_Allerberger.jpg'),
 'sakai': ('sak/code', 's03', (0.5, 0.0, 1.0), ('C', 'DM'), [('SABURŌ SAKAI', 140, 'w'), ('KOPFSCHUSS', 150, 'y')], 'UND FLOG 4 STUNDEN ZURÜCK', 80, S + 'sak/thumbs/DE_Sakai.jpg'),
 'boelter': ('bolt/code', 'p03', (0.5, 0.05, 1.0), ('C', 'DM'), [('JOHANNES BÖLTER', 130, 'w'), ('139 PANZER', 150, 'y')], 'SIEBENMAL VERWUNDET', 80, S + 'bolt/thumbs/DE_Boelter.jpg'),
 'berlin': ('bln/code', 'reichstag', (0.42, 0.5, 1.0), ('C', 'DM'), [('BERLIN 1945', 150, 'w'), ('IN 17 TAGEN', 150, 'y')], 'WIE DIE SOWJETS BERLIN NAHMEN', 80, S + 'bln/thumbs/DE_Berlin1945.jpg'),
 'tobruk': ('tobc/code', 'rommel', (0.45, 0.3, 1.18), ('C', 'DM'), [('TOBRUK 1942', 150, 'w'), ('33.000 IN 1 TAG', 150, 'y')], 'ROMMELS GRÖSSTER SIEG', 88, S + 'tobc/thumbs/DE_Tobruk1942.jpg'),
 'balck': ('balck/code', 'b16', (0.5, 0.40, 1.0), ('C', 'DM'), [('HERMANN', 150, 'w'), ('BALCK', 158, 'y')], 'LEHRER ODER TÄTER?', 90, S + 'balck/thumbs/DE_Balck_Lehrer_oder_Taeter.jpg'),
 'lueth': ('luec/code', 'cov', (0.5, 0.40, 1.0), ('C', 'DM'), [('WOLFGANG LÜTH', 130, 'w'), ('ERSCHOSSEN', 160, 'y')], 'VOM EIGENEN POSTEN', 88, S + 'luec/thumbs/DE_Lueth.jpg'),
 'tiger_short': ('tigs/code', 'cov', (0.56, 0.5, 1.0), ('C', 'DM'), [('TIGER I', 140, 'w'), ('GEFÜRCHTET', 140, 'y')], 'UND TROTZDEM ZU WENIG', 84, S + 'tigs/thumbs/DE_Tiger_Short.jpg'),
 'wunderlich': ('wund/code', 'cov', (0.5, 0.0, 1.0), ('C', 'DM'), [('73 JAHRE', 150, 'w'), ('IM WRACK', 160, 'y')], 'DER PILOT, DEN EIN SCHÜLER FAND', 76, S + 'wund/thumbs/DE_Wunderlich.jpg'),
 'ehrler': ('ehrc/code', 'cov', (0.5, 0.25, 1.0), ('C', 'DM'), [('„WIR SEHEN UNS', 130, 'w'), ('IN WALHALLA!“', 140, 'y')], 'HEINRICH EHRLERS LETZTE WORTE', 76, S + 'ehrc/thumbs/DE_Ehrler_Short.jpg'),
 'baeke': ('baekc/code', 'cov', (0.5, 0.22, 1.0), ('C', 'DM'), [('ER WAR ZAHNARZT', 120, 'w'), ('DANN PANZERGENERAL', 120, 'y')], 'DR. FRANZ BÄKE', 84, S + 'baekc/thumbs/DE_Baeke_Short.jpg'),
 'juutilainen': ('juuc/code', 'cov', (0.56, 0.5, 1.0), ('C', 'DM'), [('ILMARI JUUTILAINEN', 120, 'w'), ('437 FEINDFLÜGE', 140, 'y')], 'KEIN JÄGER TRAF IHN JE', 84, S + 'juuc/thumbs/DE_Juutilainen.jpg'),
 'panzerfunker': ('pfunk/code', 'cov', (0.56, 0.5, 1.0), ('C', 'DM'), [('PANZERFUNKER', 150, 'w'), ('AUSBILDUNG', 150, 'y')], 'FUNKEN BEI VOLLER FAHRT', 84, S + 'pfunk/thumbs/DE_Panzerfunker.jpg'),
 'stuka': ('stukc/code', 'cov2', (0.5, 0.5, 1.0), ('C', 'DM'), [('DAS HEULEN', 150, 'w'), ('KAM ZUERST', 150, 'y')], 'DANN FIEL DIE BOMBE', 84, S + 'stukc/thumbs/DE_Stuka_Jericho.jpg'),
 'hindenburg': ('hind/code', 'cov', (0.38, 0.5, 1.0), ('C', 'DM'), [('EINE MINUTE VOR', 120, 'w'), ('HINDENBURG', 170, 'y')], 'LAKEHURST, 6. MAI 1937', 84, S + 'hind/thumbs/DE_Hindenburg.jpg'),
 'juli20': ('j20/code', 'cov', (0.42, 0.5, 1.0), ('C', 'DM'), [('EINE MINUTE VOR', 120, 'w'), ('20. JULI 1944', 150, 'y')], 'WOLFSSCHANZE, 12:41', 84, S + 'j20/thumbs/DE_20Juli.jpg'),
 'huebner': ('efoto/code', 'cov', (0.70, 0.5, 1.0), ('C', 'DM'), [('EIN FOTO', 120, 'w'), ('16 JAHRE ALT', 150, 'y')], 'LAUBAN, MÄRZ 1945', 84, S + 'efoto/thumbs/DE_EinFoto_Huebner.jpg'),
 'oppeln': ('oppc/code', 'cov', (0.5, 0.0, 1.0), ('C', 'DM'), [('SEIN WORT AN ROMMEL', 100, 'w'), ('„KATASTROPHE.“', 140, 'y')], 'HERMANN VON OPPELN-BRONIKOWSKI', 72, S + 'oppc/thumbs/DE_Oppeln_Short.jpg'),
}
if __name__ == '__main__':
    outs = [build(*JOBS[k]) for k in (sys.argv[1:] or JOBS)]
    P = Image.new('RGB', (len(outs) * 400, 711))
    for i, o in enumerate(outs):
        im = Image.open(o).resize((400, 711)); d = ImageDraw.Draw(im); s = 400 / VW
        d.rectangle((930 * s, 680 * s, 400, 1580 * s), outline=(0, 255, 255)); d.rectangle((0, 1580 * s, 400, 711), outline=(0, 255, 255)); P.paste(im, (i * 400, 0))
    P.save(S + 'thumb/covers4.jpg', quality=88); print('ok')
