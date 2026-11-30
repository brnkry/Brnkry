# 9:16 cover (Shorts, Instagram, Facebook) in the style of the D covers: horse 1936 on top, portrait 1944 below, arrows from the text to each photo
import sys
sys.path.insert(0, '/tmp/claude-0/-home-user-Brnkry/20fcd4ae-a45e-586b-9e5a-d5e860e017bc/scratchpad/oppeln/kod')
import thumbs_split as T
import blur
import numpy as np
from PIL import Image, ImageDraw
W, H = 1080, 1920
def make(name, port, pfx, l1, l2, chin):
    c = Image.new('RGBA', (W, H), (10, 10, 12, 255))
    top = T.tone(T.cover(blur.load(0), W, 960, .05, .5)).convert('RGBA'); bot = T.tone(T.cover(blur.load(port), W, 980, pfx, 0.0)).convert('RGBA')
    c.paste(top, (0, 0)); m = np.clip((np.arange(980)[:, None] - 0) / 90, 0, 1).repeat(W, 1); c.paste(bot, (0, 940), Image.fromarray((m * 255).astype(np.uint8)))
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); yy = np.arange(H)[:, None]
    a = (np.clip(1 - np.abs(yy - 930) / 230, 0, 1) * 200 + np.clip((yy - 1600) / 200, 0, 1) * 235).repeat(W, 1)
    g.putalpha(Image.fromarray(a.clip(0, 255).astype(np.uint8))); c.alpha_composite(g)
    (y1, t1), (y2, t2) = l1, l2
    f = T.anton(96)
    while max(f.getlength(t1), f.getlength(t2)) > 780: f = T.anton(f.size - 2)
    s1 = T.st(c, (60, 880), y1, T.anton(64), T.YEL, 'ld'); T.st(c, (60, 990), t1, f, T.WHITE, 'ld')
    s2 = T.st(c, (60, 1770), y2, T.anton(64), T.YEL, 'ld'); T.st(c, (60, 1880), t2, f, T.WHITE, 'ld')
    T.arrow(c, (s1[2] + 18, s1[1] + 10), (s1[2] + 300, s1[1] - 10), (720, 600))           # up to the rider on Gimpel
    T.arrow(c, (s2[2] + 18, s2[1] + 30), (chin[0] + 10, s2[1] + 30), chin)          # to his chin
    d = ImageDraw.Draw(c); fl = T.anton(70); x0, y0 = W / 2 - 100, 70   # logo centred like the other 9:16 covers
    d.rounded_rectangle((x0 - 18, y0 - 12, x0 + 200, y0 + 92), 10, fill=(8, 9, 11, 200)); d.text((x0, y0 + 40), 'C', font=fl, fill=T.WHITE, anchor='lm')
    bb = d.textbbox((x0 + 52, y0 + 40), 'DM', font=fl, anchor='lm'); d.rectangle((bb[0] - 6, bb[1] - 6, bb[2] + 6, bb[3] + 6), fill=T.YEL); d.text((x0 + 52, y0 + 40), 'DM', font=fl, fill=T.DARK, anchor='lm')
    c.convert('RGB').save('/home/user/Brnkry/chronicle/oppc/thumbs/' + name, quality=94); print(name)
make('DE_Oppeln_Short_D1.jpg', 24, .55, ('1936', 'OLYMPIA-GOLD'), ('1944', 'PANZER AM D-DAY'), (600, 1600))
make('DE_Oppeln_Short_D2.jpg', 18, .5, ('ERST', 'OLYMPIASIEGER'), ('DANN', 'PANZERKOMMANDEUR'), (590, 1585))
