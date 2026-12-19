# Serienkennung links unten (frei von Videodauer rechts unten und den Hover-Knöpfen rechts oben):
# kleine Zeile DER ZWEITE WELTKRIEG, darunter rotes Feld WOCHE N. Gleich für alle Wochen.
from PIL import ImageDraw
RED, WHITE, IVORY = (220, 20, 60), (246, 244, 238), (236, 232, 222)
def serie(c, week, qb, tl, put, x=40, bottom=40):
    W, H = c.size
    T = tl(f'WOCHE {week}', qb(40), 4); pad = 10
    y = H - bottom - T.height - 2 * pad
    ImageDraw.Draw(c).rectangle([x, y, x + T.width + 2 * pad, y + T.height + 2 * pad], fill=RED + (255,))
    put(c, T, (x + pad, y + pad), WHITE, shadow=0)
    L = tl('DER ZWEITE WELTKRIEG', qb(28), 4); put(c, L, (x, y - 10 - L.height), IVORY, shadow=240)
