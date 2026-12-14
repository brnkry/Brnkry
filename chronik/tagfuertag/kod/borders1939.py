# Grenzen Europa am 1. September 1939 (CShapes 2.0 + Korrekturen)
import json
from shapely.geometry import shape, Polygon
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
    dz = Polygon([(18.42,54.47),(18.58,54.44),(18.75,54.40),(19.0,54.36),(19.38,54.33),(19.35,54.22),(19.1,54.12),(18.85,54.08),(18.6,54.18),(18.45,54.3)])
    de = unary_union([hist['Germany (Prussia)'], hist['Austria'], boh, memel]).difference(dz)
    dz = dz.difference(pl)
    R = {
     'DE': de, 'PL': pl, 'DZ': dz, 'SK': sk,
     'HU': unary_union([hist['Hungary'], cz.difference(boh).difference(sk)]),
     'LT': hist['Lithuania'].difference(memel), 'LV': hist['Latvia'], 'EE': hist['Estonia'],
     'FR': hist['France'], 'GB': hist['United Kingdom'], 'IE': hist['Ireland'],
     'SU': hist['Russia (Soviet Union)'], 'IT': hist['Italy/Sardinia'], 'AL': hist['Albania'],
     'RO': hist['Rumania'], 'FI': hist['Finland'], 'SE': hist['Sweden'], 'NO': hist['Norway'],
     'DK': hist['Denmark'], 'NL': hist['Netherlands'], 'BE': hist['Belgium'], 'LU': hist['Luxembourg'],
     'CH': hist['Switzerland'], 'ES': hist['Spain'], 'PT': hist['Portugal'], 'YU': hist['Yugoslavia'],
     'BG': hist['Bulgaria'], 'GR': hist['Greece'], 'TR': hist['Turkey (Ottoman Empire)'],
    }
    return R
