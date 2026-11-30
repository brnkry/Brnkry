# 9:16 cover (Shorts, Instagram, Facebook) in the style of the D covers: horse 1936 on top, portrait 1944 below, arrows from the text to each photo
import sys
sys.path.insert(0, '/tmp/claude-0/-home-user-Brnkry/20fcd4ae-a45e-586b-9e5a-d5e860e017bc/scratchpad/oppeln/kod')
import thumbs_split as T
import blur
import numpy as np
from PIL import Image, ImageDraw
W, H = 1080, 1920
X0, MAXW = 140, 700          # Shorts safe zone: text between x 140 and 930, between y 300 and 1560
def make(name, port, pfx, l1, l2, chinf, FW=740, FX=320):
    c = Image.new('RGBA', (W, H), (10, 10, 12, 255))
    top = T.tone(T.cover(blur.load(0), W, 980, .05, .45)).convert('RGBA')
    from PIL import ImageFilter, ImageEnhance
    P = blur.load(port); bot = ImageEnhance.Brightness(T.cover(P, W, 960, .5, .2).filter(ImageFilter.GaussianBlur(30))).enhance(0.45)
    fg = P.resize((FW, int(P.height * FW / P.width)), Image.LANCZOS).crop((0, 0, FW, 960)); fm = np.clip(np.minimum(np.arange(FW) / 120, (FW - np.arange(FW)) / 120), 0, 1)[None, :].repeat(960, 0)
    bot.paste(fg, (FX, 0), Image.fromarray((fm * 255).astype(np.uint8))); bot = T.tone(bot).convert('RGBA')
    chin = (FX + chinf[0] * FW, 960 + chinf[1] * P.height * FW / P.width)
    c.paste(top, (0, 0)); m = np.clip(np.arange(960)[:, None] / 90, 0, 1).repeat(W, 1); c.paste(bot, (0, 960), Image.fromarray((m * 255).astype(np.uint8)))
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); yy = np.arange(H)[:, None]
    a = (np.clip(1 - np.abs(yy - 850) / 200, 0, 1) * 210 + np.clip(1 - np.abs(yy - 1500) / 170, 0, 1) * 215 + np.clip((yy - 1600) / 200, 0, 1) * 150).repeat(W, 1)
    g.putalpha(Image.fromarray(a.clip(0, 255).astype(np.uint8))); c.alpha_composite(g)
    (y1, t1), (y2, t2) = l1, l2
    f = T.anton(92)
    while max(f.getlength(t1), f.getlength(t2)) > MAXW: f = T.anton(f.size - 2)
    s1 = T.st(c, (X0, 800), y1, T.anton(62), T.YEL, 'ld'); T.st(c, (X0, 910), t1, f, T.WHITE, 'ld')
    s2 = T.st(c, (X0, 1450), y2, T.anton(62), T.YEL, 'ld'); T.st(c, (X0, 1560), t2, f, T.WHITE, 'ld')
    T.arrow(c, (s1[2] + 18, s1[1] + 10), (s1[2] + 260, s1[1] - 10), (700, 560))       # up to the rider on Gimpel
    T.arrow(c, (s2[2] + 18, s2[1] + 10), (chin[0] + 10, s2[1] + 10), chin)            # up to his chin
    d = ImageDraw.Draw(c); fl = T.anton(70); x0, y0 = W / 2 - 100, 300
    d.rounded_rectangle((x0 - 18, y0 - 12, x0 + 200, y0 + 92), 10, fill=(8, 9, 11, 200)); d.text((x0, y0 + 40), 'C', font=fl, fill=T.WHITE, anchor='lm')
    bb = d.textbbox((x0 + 52, y0 + 40), 'DM', font=fl, anchor='lm'); d.rectangle((bb[0] - 6, bb[1] - 6, bb[2] + 6, bb[3] + 6), fill=T.YEL); d.text((x0 + 52, y0 + 40), 'DM', font=fl, fill=T.DARK, anchor='lm')
    can = c.convert('RGB'); can.save('/home/user/Brnkry/chronicle/oppc/thumbs/' + name, quality=94)
    chk = can.copy(); dd = ImageDraw.Draw(chk); dd.rectangle((930, 680, 1080, 1580), outline=(0, 255, 255), width=4); dd.rectangle((0, 1580, 1080, 1920), outline=(0, 255, 255), width=4)
    chk.save('/tmp/claude-0/-home-user-Brnkry/20fcd4ae-a45e-586b-9e5a-d5e860e017bc/scratchpad/oppeln/chk_' + name); print(name)
make('DE_Oppeln_Short_D1.jpg', 24, .55, ('1936', 'OLYMPIA-GOLD'), ('1944', 'PANZER AM D-DAY'), (.61, .63), 760, 280)
make('DE_Oppeln_Short_D2.jpg', 18, .5, ('ERST', 'OLYMPIASIEGER'), ('DANN', 'PANZERKOMMANDEUR'), (.46, .42), 640, 340)
