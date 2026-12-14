# Fehlende Flaggen selbst gezeichnet (Stand 1939)
import sys, math
from PIL import Image, ImageDraw
OUT = sys.argv[1]
def tri(name, cols, w=2400, h=1200, vertical=False):
    im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im)
    n = len(cols)
    for i, c in enumerate(cols):
        if vertical: d.rectangle([i*w/n, 0, (i+1)*w/n, h], fill=c)
        else: d.rectangle([0, i*h/n, w, (i+1)*h/n], fill=c)
    im.save(f'{OUT}/{name}.png'); return im
# Ungarn (Dienst-/Zivilflagge Rot-Weiß-Grün), Jugoslawien (Blau-Weiß-Rot)
tri('Flag_of_Hungary_(1915–1918,_1919–1946)', [(206,41,57), (255,255,255), (71,112,80)], h=1600)
tri('Flag_of_the_Kingdom_of_Yugoslavia', [(0,56,147), (255,255,255), (206,17,38)])
# Spanien 1939: Rot-Gelb-Rot 1:2:1
im = Image.new('RGB', (2400, 1600), (170,21,27)); d = ImageDraw.Draw(im); d.rectangle([0, 400, 2400, 1200], fill=(241,191,0)); im.save(f'{OUT}/Flag_of_Spain_(1938–1945).png')
# Vereinigtes Königreich 1:2
W, H = 2400, 1200; s = W/60
im = Image.new('RGB', (W, H), (1,33,105)); d = ImageDraw.Draw(im)
def band(p0, p1, wdt, col):
    d.line([p0, p1], fill=col, width=int(wdt))
band((0,0),(W,H),6*s,(255,255,255)); band((0,H),(W,0),6*s,(255,255,255))
# rote Diagonalen (versetzt, vereinfacht gegen den Uhrzeigersinn)
o = 1*s
d.line([(0,0+o),(W/2,H/2+o)], fill=(200,16,46), width=int(2*s)); d.line([(W/2,H/2-o),(W,H-o)], fill=(200,16,46), width=int(2*s))
d.line([(0+o*2,H),(W/2+o*2,H/2)], fill=(200,16,46), width=int(2*s)); d.line([(W/2-o*2,H/2),(W-o*2,0)], fill=(200,16,46), width=int(2*s))
d.rectangle([W/2-5*s, 0, W/2+5*s, H], fill=(255,255,255)); d.rectangle([0, H/2-5*s, W, H/2+5*s], fill=(255,255,255))
d.rectangle([W/2-3*s, 0, W/2+3*s, H], fill=(200,16,46)); d.rectangle([0, H/2-3*s, W, H/2+3*s], fill=(200,16,46))
im.save(f'{OUT}/Flag_of_the_United_Kingdom.png')
# Sowjetunion 1936: Rot, goldener Hammer und Sichel, roter Stern mit Goldrand
W, H = 2400, 1200; im = Image.new('RGB', (W, H), (204,0,0)); d = ImageDraw.Draw(im)
G = (255,216,0); u = H/16
def star(cx, cy, R, r, col):
    pts = [(cx+ (R if i%2==0 else r)*math.sin(i*math.pi/5), cy-(R if i%2==0 else r)*math.cos(i*math.pi/5)) for i in range(10)]
    d.polygon(pts, fill=col)
star(5*u, 2.6*u, 1.25*u, 0.5*u, G); star(5*u, 2.6*u, 1.0*u, 0.4*u, (204,0,0))
# Sichel: Bogen von unten links über oben nach rechts
cx, cy = 5.0*u, 6.4*u; R = 2.0*u
d.arc([cx-R, cy-R, cx+R, cy+R], 140, 400, fill=G, width=int(0.62*u))
ex, ey = cx+R*math.cos(math.radians(140)), cy+R*math.sin(math.radians(140))
d.line([(ex+0.1*u, ey-0.1*u), (ex-1.0*u, ey+1.0*u)], fill=G, width=int(0.62*u))
# Hammer: Stiel unten rechts -> Kopf oben links
x0, y0, x1, y1 = cx+1.7*u, cy+2.1*u, cx-1.15*u, cy-1.15*u
d.line([(x0, y0), (x1, y1)], fill=G, width=int(0.5*u))
ax, ay = (x1-x0), (y1-y0); L = math.hypot(ax, ay); ax, ay = ax/L, ay/L; px_, py_ = -ay, ax
hw, hl = 0.38*u, 1.0*u
d.polygon([(x1+px_*hl+ax*hw, y1+py_*hl+ay*hw), (x1-px_*hl+ax*hw, y1-py_*hl+ay*hw), (x1-px_*hl-ax*hw, y1-py_*hl-ay*hw), (x1+px_*hl-ax*hw, y1+py_*hl-ay*hw)], fill=G)
im.save(f'{OUT}/Flag_of_the_Soviet_Union_(1936–1955).png')
print('ok')
