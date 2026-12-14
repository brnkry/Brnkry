# Grenzen Europa am 1. September 1939 (CShapes 2.0 + Korrekturen)
import json
from shapely.geometry import shape, Polygon, box
from shapely.ops import unary_union
def load(dl, n): return json.load(open(f'{dl}/{n}.geojson'))['features']
def gdate(p, k): return f"{p[k+'year']}-{p[k+'month']:02d}-{p[k+'day']:02d}"
def borders(dl, day='1939-09-01'):
    hist = {}
    for f in load(dl, 'cshapes'):
        p = f['properties']
        if gdate(p, 'gws') <= day <= gdate(p, 'gwe'):
            hist[p['cntry_name']] = shape(f['geometry']).buffer(0)
    ne = {f['properties']['ADMIN']: shape(f['geometry']).buffer(0) for f in load(dl, 'ne_50m_admin_0_countries')}
    memel = ne['Lithuania'].intersection(Polygon([(20.9,55.07),(22.0,55.07),(22.3,55.3),(21.6,56.0),(20.9,56.0)]))
    cz = hist['Czechoslovakia']
    boh = cz.intersection(ne['Czechia'].buffer(0.02))
    sk = cz.intersection(ne['Slovakia'].buffer(0.02)).difference(boh)
    pl = hist['Poland']
    # Olsagebiet (seit Okt. 1938 polnisch): grobe CShapes-Kante bei Mosty/Jablunkapass korrigieren
    zaol = boh.intersection(Polygon([(18.33, 49.95), (18.42, 49.84), (18.47, 49.76), (18.55, 49.69), (18.58, 49.62), (18.66, 49.55),
                                     (18.72, 49.48), (19.0, 49.4), (19.0, 49.95)]))
    pl = unary_union([pl, zaol]); boh = boh.difference(zaol)
    # Restflächen der Tschechoslowakei: große Stücke = Ungarn (1938/39), Splitter = Slowakei
    rest = cz.difference(boh).difference(sk).difference(pl)
    hu_add = []
    for q in getattr(rest, 'geoms', [rest]):
        if q.area > 0.05: hu_add.append(q)
        else: sk = sk.union(q)
    sk = unary_union([q for q in getattr(sk, 'geoms', [sk]) if q.geom_type in ('Polygon', 'MultiPolygon')])
    land = unary_union([shape(f['geometry']).buffer(0) for f in load(dl, 'ne_10m_land') if shape(f['geometry']).intersects(box(17, 53, 21, 56))])
    dz = Polygon([(18.555,54.6),(19.38,54.6),(19.38,54.33),(19.35,54.22),(19.1,54.12),(18.85,54.08),(18.6,54.18),(18.45,54.3),(18.42,54.42),(18.555,54.475)]).intersection(land)
    de = unary_union([hist['Germany (Prussia)'], hist['Austria'], boh, memel]).difference(dz)
    dz = dz.difference(pl)
    R = {
     'DE': de, 'PL': pl, 'DZ': dz, 'SK': sk,
     'HU': unary_union([hist['Hungary']] + hu_add),
     'LT': hist['Lithuania'].difference(memel), 'LV': hist['Latvia'], 'EE': hist['Estonia'],
     'FR': hist['France'], 'GB': hist['United Kingdom'], 'IE': hist['Ireland'],
     'SU': hist['Russia (Soviet Union)'], 'IT': hist['Italy/Sardinia'], 'AL': hist['Albania'],
     'RO': hist['Rumania'], 'FI': hist['Finland'], 'SE': hist['Sweden'], 'NO': hist['Norway'],
     'DK': hist['Denmark'], 'NL': hist['Netherlands'], 'BE': hist['Belgium'], 'LU': hist['Luxembourg'],
     'CH': hist['Switzerland'], 'ES': hist['Spain'], 'PT': hist['Portugal'], 'YU': hist['Yugoslavia'],
     'BG': hist['Bulgaria'], 'GR': hist['Greece'], 'TR': hist['Turkey (Ottoman Empire)'],
    }
    return R
