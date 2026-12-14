# Stilbild: Karte Europa September 1939, Fokus Polen (Tag 1)
import json, math, sys
from shapely.geometry import shape, Polygon, MultiPolygon, box, Point
from shapely.ops import unary_union
from PIL import Image, ImageDraw, ImageFilter, ImageFont
DL, OUT = sys.argv[1], sys.argv[2]
F = '/tmp/claude-0/fonts/'
S = 2; W, H = 1920*S, 1080*S
L0, P0 = math.radians(16), math.radians(51)
def proj(lon, lat):
    l, p = math.radians(lon), math.radians(lat)
    k = math.sqrt(2/(1+math.sin(P0)*math.sin(p)+math.cos(P0)*math.cos(p)*math.cos(l-L0)))
    return k*math.cos(p)*math.sin(l-L0), k*(math.cos(P0)*math.sin(p)-math.sin(P0)*math.cos(p)*math.cos(l-L0))
# Kartenausschnitt: Mitte leicht rechts (links Panel)
SC = 5600*S
_fx, _fy = proj(19.6, 52.1)
CX, CY = 1260*S - _fx*SC, 590*S + _fy*SC
def xy(lon, lat):
    x, y = proj(lon, lat); return CX + x*SC, CY - y*SC
VIEW = box(-14, 33, 48, 68)
def load(n):
    return json.load(open(f'{DL}/{n}.geojson'))['features']
land = unary_union([shape(f['geometry']).intersection(VIEW) for f in load('ne_10m_land') if shape(f['geometry']).intersects(VIEW)])
def gdate(p, k): return f"{p[k+'year']}-{p[k+'month']:02d}-{p[k+'day']:02d}"
hist = {}
for f in load('cshapes'):
    p = f['properties']
    if gdate(p, 'gws') <= '1939-09-01' <= gdate(p, 'gwe'):
        hist[p['cntry_name']] = shape(f['geometry']).buffer(0)
ne = {f['properties']['ADMIN']: shape(f['geometry']).buffer(0) for f in load('ne_50m_admin_0_countries')}
memel = ne['Lithuania'].intersection(Polygon([(20.9,55.07),(22.0,55.07),(22.3,55.3),(21.6,56.0),(20.9,56.0)]))
cz = hist['Czechoslovakia']
boh = cz.intersection(ne['Czechia'].buffer(0.02))
sk = cz.intersection(ne['Slovakia'].buffer(0.02)).difference(boh)
de = unary_union([hist['Germany (Prussia)'], hist['Austria'], boh, memel])
hu = unary_union([hist['Hungary'], cz.difference(boh).difference(sk)])
lt = hist['Lithuania'].difference(memel)
pl = hist['Poland']
dz = Polygon([(18.42,54.47),(18.58,54.44),(18.75,54.40),(19.0,54.36),(19.38,54.33),(19.35,54.22),(19.1,54.12),(18.85,54.08),(18.6,54.18),(18.45,54.3)])
dz = dz.difference(pl).difference(de)
C = {  # Name: (Geometrie, Farbe)
 'Deutsches Reich': (de, (120,124,112)), 'Polen': (pl, (196,52,58)),
 'Frankreich': (hist['France'], (62,104,170)), 'Vereinigtes Königreich': (hist['United Kingdom'], (176,96,120)),
 'Sowjetunion': (hist.get('Russia (Soviet Union)', Polygon()), (150,70,60)), 'Italien': (unary_union([hist['Italy/Sardinia'], hist['Albania']]), (90,140,90)),
 'Slowakei': (sk, (150,150,110)), 'Ungarn': (hu, (160,140,90)), 'Rumänien': (hist['Rumania'], (170,150,80)),
 'Litauen': (lt, (120,140,120)), 'Freie Stadt Danzig': (dz, (150,150,150)),
}
NEUTRAL = ['Switzerland','Spain','Estonia','Latvia','Ireland','Belgium','Portugal','Turkey (Ottoman Empire)','Netherlands','Norway','Bulgaria','Sweden','Finland','Denmark','Yugoslavia','Greece','Luxembourg']
FOCUS = 'Polen'
SEA, LAND, LINE = (16,26,33), (44,47,45), (12,16,18)
img = Image.new('RGB', (W, H), SEA); d = ImageDraw.Draw(img)
def polys(g):
    if g.is_empty: return []
    return [g] if isinstance(g, Polygon) else [p for p in getattr(g, 'geoms', []) if isinstance(p, Polygon)]
def fill(g, col, outline=None, w=1):
    for p in polys(g):
        d.polygon([xy(*c) for c in p.exterior.coords], fill=col, outline=outline, width=w)
        for r in p.interiors: d.polygon([xy(*c) for c in r.coords], fill=SEA)
def mix(c, t, k): return tuple(int(a*(1-k)+b*k) for a, b in zip(c, t))
# subtiles Gitter (Längen/Breiten)
for lon in range(-20, 60, 10):
    d.line([xy(lon, la/2) for la in range(60, 150)], fill=(24,36,45), width=2*S)
for lat in range(30, 75, 10):
    d.line([xy(lo/2, lat) for lo in range(-40, 120)], fill=(24,36,45), width=2*S)
fill(land, LAND)
for n in NEUTRAL: fill(hist[n].intersection(land), mix((70,74,70), LAND, 0.3), LINE, S)
for n, (g, c) in C.items():
    if n != FOCUS: fill(g.intersection(land), mix(c, LAND, 0.68), LINE, S)
# Fokus mit Glow
fg = C[FOCUS][0].intersection(land)
glow = Image.new('L', (W, H), 0); gd = ImageDraw.Draw(glow)
for p in polys(fg): gd.polygon([xy(*c) for c in p.exterior.coords], fill=255)
glow = glow.filter(ImageFilter.GaussianBlur(28*S))
img.paste(Image.new('RGB', (W, H), (230,90,90)), (0,0), glow.point(lambda v: int(v*0.55)))
d = ImageDraw.Draw(img)
fill(fg, C[FOCUS][1], (255,225,220), 3*S)
# Grenzen nochmal dünn
for n, (g, c) in C.items():
    for p in polys(g.intersection(land)): d.line([xy(*c) for c in p.exterior.coords], fill=LINE, width=S)
for p in polys(fg): d.line([xy(*c) for c in p.exterior.coords], fill=(255,226,220), width=3*S)
# Pfeile (deutscher Angriff)
def arrow(pts, col=(235,235,228), w=14):
    P = [xy(*p) for p in pts]
    # glatte Kurve (Catmull-Rom)
    Q = []
    for i in range(len(P)-1):
        p0 = P[max(i-1,0)]; p1, p2 = P[i], P[i+1]; p3 = P[min(i+2,len(P)-1)]
        for t in [k/20 for k in range(20)]:
            t2, t3 = t*t, t*t*t
            Q.append(tuple(0.5*((2*p1[j])+(-p0[j]+p2[j])*t+(2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t2+(-p0[j]+3*p1[j]-3*p2[j]+p3[j])*t3) for j in range(2)))
    Q.append(P[-1])
    sh = (0,0,0)
    for off, c, ww in [((3*S,4*S), sh, w+6), ((0,0), (25,25,25), w+6), ((0,0), col, w)]:
        q = [(a+off[0], b+off[1]) for a, b in Q[:-6]]
        d.line(q, fill=c, width=ww*S, joint='curve')
    (x1, y1), (x2, y2) = Q[-8], Q[-1]
    a = math.atan2(y2-y1, x2-x1); L = 46*S; B = 30*S
    tip = (x2+math.cos(a)*8*S, y2+math.sin(a)*8*S)
    tri = [tip, (x2-math.cos(a)*L+math.sin(a)*B, y2-math.sin(a)*L-math.cos(a)*B), (x2-math.cos(a)*L-math.sin(a)*B, y2-math.sin(a)*L+math.cos(a)*B)]
    d.polygon([(x+3*S, y+4*S) for x, y in tri], fill=sh); d.polygon(tri, fill=col, outline=(25,25,25), width=3*S)
arrow([(16.2,53.95),(17.3,53.6),(18.1,53.45)])     # Pommern: Korridor
arrow([(20.2,53.9),(20.4,53.4),(20.8,52.75)])       # Ostpreußen: Mlawa
arrow([(17.3,51.25),(18.2,51.25),(19.1,51.55)])     # Schlesien: 10. Armee
arrow([(18.6,50.25),(19.2,50.15),(19.75,50.12)])    # Oberschlesien: Krakau
arrow([(20.1,49.25),(20.7,49.55),(21.3,49.95)])     # Slowakei
# Orte
fo = lambda n, s: ImageFont.truetype(F+n, s*S)
def city(lon, lat, name, cap=False, dx=14, dy=-12):
    x, y = xy(lon, lat); r = (9 if cap else 6)*S
    d.ellipse([x-r, y-r, x+r, y+r], fill=(245,240,228), outline=(20,20,20), width=2*S)
    if cap: d.ellipse([x-3*S, y-3*S, x+3*S, y+3*S], fill=(20,20,20))
    d.text((x+dx*S, y+dy*S), name, font=fo('Oswald.ttf', 26 if cap else 22), fill=(245,240,228), stroke_width=3*S, stroke_fill=(10,10,10))
city(21.01, 52.23, 'WARSCHAU', True)
city(13.40, 52.52, 'BERLIN', True)
city(18.65, 54.35, 'DANZIG', dx=-120, dy=-48)
city(19.94, 50.06, 'KRAKAU', dx=-34, dy=14)
# Explosion Westerplatte
x, y = xy(18.67, 54.41)
for r, c in [(26,(255,170,60)),(16,(255,220,120)),(7,(255,250,230))]:
    d.ellipse([x-r*S, y-r*S, x+r*S, y+r*S], fill=c)
# Vignette
v = Image.new('L', (W, H), 0); vd = ImageDraw.Draw(v)
vd.rectangle([0,0,W,H], fill=170); vd.ellipse([-W*0.1, -H*0.25, W*1.15, H*1.25], fill=0)
v = v.filter(ImageFilter.GaussianBlur(120*S))
img.paste(Image.new('RGB', (W, H), (5,8,10)), (0,0), v)
# Panel links
pan = Image.new('RGBA', (W, H), (0,0,0,0)); pd = ImageDraw.Draw(pan)
pd.rounded_rectangle([60*S, 210*S, 650*S, 930*S], 18*S, fill=(10,14,17,215), outline=(230,190,80,255), width=2*S)
img.paste(pan, (0,0), pan); d = ImageDraw.Draw(img)
# Flagge Polen
fx, fy = 100*S, 260*S
d.rectangle([fx, fy, fx+120*S, fy+38*S], fill=(240,240,240)); d.rectangle([fx, fy+38*S, fx+120*S, fy+76*S], fill=(214,30,50))
d.rectangle([fx, fy, fx+120*S, fy+76*S], outline=(20,20,20), width=2*S)
d.text((fx+148*S, fy-14*S), 'POLEN', font=fo('Oswald.ttf', 72), fill=(245,240,228))
YEL = (240,195,60)
rows = [('HAUPTSTADT', 'Warschau'), ('EINWOHNER', 'rund 35 Millionen'), ('ARMEE', 'rund 1 Million Soldaten,\nMobilmachung erst am 31. August'),
        ('GEGNER', 'Deutsches Reich und Slowakei,\nab 17. September die Sowjetunion')]
y = 380*S
for k, v_ in rows:
    d.text((100*S, y), k, font=fo('Oswald.ttf', 24), fill=YEL)
    d.multiline_text((100*S, y+34*S), v_, font=fo('Marcellus-Regular.ttf', 32), fill=(235,232,222), spacing=6*S)
    y += (34+42*(v_.count('\n')+1)+30)*S
# Datumsleiste oben
d.rectangle([0, 0, W, 120*S], fill=(8,11,13))
d.line([0, 120*S, W, 120*S], fill=YEL, width=3*S)
d.text((60*S, 22*S), 'TAG 1', font=fo('Oswald.ttf', 64), fill=YEL)
d.text((290*S, 40*S), 'FREITAG, 1. SEPTEMBER 1939', font=fo('SpecialElite.ttf', 44), fill=(235,232,222))
d.text((W-60*S, 40*S), '04:45 UHR', font=fo('SpecialElite.ttf', 44), fill=(235,232,222), anchor='ra')
# Untertitel-Zeile
d.text((1180*S, 1000*S), 'Die „Schleswig-Holstein“ eröffnet das Feuer auf die Westerplatte.', font=fo('Marcellus-Regular.ttf', 38), fill=(245,240,228), anchor='mm', stroke_width=4*S, stroke_fill=(0,0,0))
img = img.resize((W//S, H//S), Image.LANCZOS); img.save(OUT, quality=92)
print('ok', OUT)
