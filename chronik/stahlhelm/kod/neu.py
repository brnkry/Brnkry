"""Szenen fuer Senaryo v2: Luftloecher, Kanten, Stirnplatte, Kevlar, Rueckkehr. python neu.py <szene> <out> <w> <h> <spp>"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy
from helm import *
import szenen as S
from mathutils import Vector
EIS = (.72, .85, 1.0)
def kurven():
    j = interp({0: .88, 40: .87, 75: .82, 110: .77, 180: .70}); r = interp({0: .70, 28: .67, 44: .58, 57: .38, 70: .20, 90: .12, 135: .08, 180: .05})
    return j, r
def m35(mat, art=35, detail=True):
    j, r = kurven(); k = 1.22 if art == 42 else 1.
    o = interp({0: .36 * k, 25: .33 * k, 48: .22 * k, 66: .14 * k, 95: .13 * k, 130: .18 * k, 180: .26 * k}); p = interp({0: 1.15, 40: 1.3, 70: 1.7, 110: 1.9, 180: 1.8})
    a, b, H = 1.10, .97, 1.63
    s = schale(f'M{art}', a, b, 2.45, H, j, r, o, p, .011); L = [s]
    if art != 42:   # umgelegte Kante: Wulst entlang des Randes
        d = np.linspace(0, 360, 361); ph = np.radians(d); c, q = np.cos(ph), np.sin(ph); nl = np.hypot(c / a, q / b); e = o(d) - .012
        P = np.stack([a * c + c / a / nl * e, b * q + q / b / nl * e, r(d) + .012], 1)
        cu = bpy.data.curves.new('W', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .021; cu.bevel_resolution = 6; sp = cu.splines.new('POLY'); sp.points.add(len(P) - 1)
        for i, v in enumerate(P): sp.points[i].co = (*map(float, v), 1)
        sp.use_cyclic_u = True; w = bpy.data.objects.new('Wulst', cu); bpy.context.collection.objects.link(w); L.append(w)
    bpy.context.view_layer.update(); ev = s.evaluated_get(bpy.context.evaluated_depsgraph_get())
    def an(deg, z):
        g = math.radians(deg); o0 = Vector((3 * math.cos(g), 3 * math.sin(g), z)); ok, loc, n, _ = ev.ray_cast(o0, (Vector((0, 0, z)) - o0).normalized()); return loc, n
    sw = matt('Loch', (.002, .002, .002), .9, 0)
    for sg in (1, -1):
        loc, n = an(84 * sg, 1.16); rot = n.to_track_quat('Z', 'Y').to_euler()
        def tor(R, rr, off, sc=(1, 1, 1)):
            bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=rr, location=loc + n * off, rotation=rot, major_segments=64, minor_segments=20); t = bpy.context.object; t.scale = sc
            for f in t.data.polygons: f.use_smooth = True
            return t
        L.append(tor(.047, .015, .006) if art == 35 else tor(.052, .024, -.006, (1, 1, .8)))
        bpy.ops.mesh.primitive_cylinder_add(radius=.036, depth=.012, location=loc + n * .002, rotation=rot, vertices=48); bpy.context.object.data.materials.append(sw); L.append(bpy.context.object)
        for dg, z in ((40 * sg, .96),): l2, _ = an(dg, z); L.append(niet(l2, .043))
    l2, _ = an(180, .84); L.append(niet(l2, .043))
    e = bpy.data.objects.new(f'G{art}', None); bpy.context.collection.objects.link(e)
    for x in L:
        x.parent = e
        if not x.data.materials: x.data.materials.append(mat)
    return e, s
def licht3(xs):
    for x in xs:
        area((x + 1.4, 3.4, 4.2), (x, 0, .8), 1.2, 380, EIS); area((x - 1.2, -3.4, 5.2), (x, 0, .8), 1.5, 150, (.9, .95, 1.))
    area((-9, -7, 2), (0, 0, .7), 3, 90, EIS)
def reihe(bau, xs, dreh=14):
    for f, x in zip(bau, xs):
        H, _ = f(); H.location = (x, 0, -.3); H.rotation_euler = (0, 0, math.radians(180 + dreh))
def loecher():   # Zapfen, eingesetzter Ring, mitgepraegter Rand: Nahaufnahme der drei Helmseiten
    welt((.008, .011, .016), 1.); S.buehne((.012, .014, .018)); xs = (-3.1, 0, 3.1)
    reihe((lambda: m1916(lack(abrieb=.45)), lambda: m35(lack(abrieb=.3), 35), lambda: m35(lack(abrieb=.3), 40)), xs, 8); licht3(xs)
    kamera((0, -13.5, 1.6), (0, 0, .42), 49, (0, -.9, .8), 4.5); return dict(exposure=.55)
def loch_makro(art):
    welt((.006, .008, .012), 1.); m = lack(abrieb=.55)
    H, _ = m1916(m) if art == 16 else m35(m, art)
    H.rotation_euler = (0, 0, math.radians(180)); 
    area((-2.6, -3.0, 3.6), (0, -.9, 1.1), .8, 170, EIS); area((3.2, -2.4, 1.6), (0, -.9, 1.1), .5, 60, (.8, .9, 1.)); area((0, -7, 1), (0, 0, 1), 3, 30, EIS)
    z = Vector((-.13, -.95, 1.12)); kamera(z + Vector((-1.7, -4.6, 1.0)), z + Vector((.10, 0, .02)), 92, z, 5.6); return dict(exposure=.4)
def loch16(): return loch_makro(16)
def loch35(): return loch_makro(35)
def loch40(): return loch_makro(40)
def kante(art):
    welt((.006, .008, .012), 1.); H, _ = m35(lack(abrieb=.5), art); H.rotation_euler = (math.radians(0), math.radians(0), math.radians(180 + 28))
    area((-3, -3.4, .1), (.4, -.8, .2), .9, 190, EIS); area((3.4, -2.6, 2.4), (.5, -.8, .3), .7, 110, (.85, .92, 1.)); area((0, -6, -2.5), (.4, -.8, .1), 1.5, 50, EIS)
    z = Vector((.55, -.95, .20)); kamera(z + Vector((-.9, -4.6, .75)), z, 150, z, 8); return dict(exposure=.45)
def kante40(): return kante(40)
def kante42(): return kante(42)
def stirnplatte():
    welt((.008, .011, .016), 1.); S.buehne((.012, .014, .018)); H, s = m1916(lack(abrieb=.5))
    V, F = [], []; na, nz = 90, 26
    for i in range(na + 1):
        g = math.radians(-80 + 160 * i / na); u = abs(-1 + 2 * i / na); hi = 1.62 - .36 * u ** 3; lo = .90 + .17 * u ** 4
        for k in range(nz + 1):
            z = lo + (hi - lo) * k / nz; h = max(0., min(1., (z - .86) / (1.73 - .86))); q = (1 - h ** 1.275) ** (1 / 2.55)
            V.append((1.15 * math.cos(g) * q + .10 * math.cos(g), .99 * math.sin(g) * q + .10 * math.sin(g), z))
            if i and k: a = i * (nz + 1) + k; F.append((a, a - 1, a - nz - 2, a - nz - 1))
    P = mesh('Platte', V, F); m = P.modifiers.new('d', 'SOLIDIFY'); m.thickness = .055; m.offset = 1; b = P.modifiers.new('b', 'BEVEL'); b.width = .012; b.segments = 3
    P.data.materials.append(lack('Platte', (.052, .060, .050), abrieb=.8)); P.parent = H
    H.location.z = -.45; H.rotation_euler = (0, 0, math.radians(180 + 42)); licht3((0,)); area((-4, -5, 1.5), (0, 0, .5), 1.5, 120, EIS)
    kamera((0, -10, 1.3), (0, 0, .42), 74, (-.6, -.8, .6), 4.5); return dict(exposure=.5)
def rueckkehr():   # 1916 und Kevlar im selben Licht
    welt((.008, .011, .016), 1.); S.buehne((.012, .014, .018)); A, _ = m1916(lack(abrieb=.45))
    c = lambda d: interp(d)
    K = schale('Kevlar', 1.24, 1.06, 2.3, 1.72, c({0: .86, 60: .80, 110: .62, 180: .58}), c({0: .78, 35: .74, 58: .42, 80: .14, 120: .12, 180: .14}), c({0: .16, 40: .10, 70: .10, 110: .13, 180: .12}), c({0: 1.2, 180: 1.4}), .055)
    K.data.materials.append(matt('Aramid', (.050, .058, .034), .82, .35, 60, .012))
    A.location = (-2.05, .1, -.46); K.location = (2.0, .1, -.55); K.rotation_euler = A.rotation_euler = (0, 0, math.radians(180 + 12)); sm = matt('Sockel', (.022, .025, .030), .45, .05)
    for x in (-1.95, 1.95):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, .1, -1.42)); o = bpy.context.object; o.scale = (3.1, 2.7, 1.9); o.data.materials.append(sm); b = o.modifiers.new('b', 'BEVEL'); b.width = .02; b.segments = 3
        area((x + 1.2, 3.8, 4.4), (x, 0, .5), 1.2, 420, EIS); area((x - .8, -2.2, 6.2), (x, 0, .6), 1.6, 130, (.9, .95, 1.))
    area((-9, -5, 2), (0, 0, .5), 3, 70, EIS); nebel((0, 2, 3), (40, 30, 12), .010, (.8, .88, 1.), .2); kamera((0, -13.5, 1.35), (0, 0, .28), 62, (0, -.9, .5), 4); return dict(exposure=.5)
if __name__ == '__main__':
    a = sys.argv[1:]; reset(); kw = globals()[a[0]]() or {}; render(a[1], int(a[2]), int(a[3]), int(a[4]), **kw)
