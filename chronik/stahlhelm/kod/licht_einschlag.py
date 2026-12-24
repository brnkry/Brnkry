"""v2: Einschlag in drei Paessen, Lichttest mit freigestellten Koepfen. python v2.py einschlag|licht ... """
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy
from helm import *
import szenen as S
from mathutils import Vector, noise as mn
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as w2c
EIS = (.72, .85, 1.0)
def einschlag(pas):
    welt((.004, .006, .010), 1.)
    H, s = m1916(lack(abrieb=.75, nass=.35)); H.rotation_euler = (0, math.radians(6), math.radians(205)); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); ev = s.evaluated_get(dg); M = s.matrix_world.copy(); Mi = M.inverted()
    o0 = Vector((2.2, -2.6, 1.9)); ziel = Vector((1.0, -.62, .62)); ok, loc, nrm, _ = ev.ray_cast(Mi @ o0, (Mi.to_3x3() @ (ziel - o0)).normalized())
    P = M @ loc; Nn = (M.to_3x3() @ nrm).normalized()
    if pas > 0:   # Delle genau am Treffpunkt
        for v in s.data.vertices:
            d = (v.co - loc).length
            if d < .5: v.co -= nrm * (.058 * math.exp(-(d / .085) ** 2) - .007 * math.exp(-((d - .15) / .04) ** 2))
        s.data.update(); bl = stahl(); bpy.context.view_layer.update()
        # blank geschlagener Fleck
        ev = s.evaluated_get(bpy.context.evaluated_depsgraph_get()); random.seed(5); V, F = [], []
        t1 = nrm.orthogonal().normalized(); t2 = nrm.cross(t1); nr, nw = 9, 60; ok = True
        for i in range(nr + 1):
            for k in range(nw):
                w = k / nw * 2 * math.pi; r = i / nr * .040 * (1 + .30 * mn.noise(Vector((math.cos(w) * 2.2, math.sin(w) * 2.2, 3))) + .10 * mn.noise(Vector((math.cos(w) * 7, math.sin(w) * 7, 1))))
                p = loc + t1 * r * math.cos(w) + t2 * r * math.sin(w) + nrm * .3; h, l, n, _ = ev.ray_cast(p, -nrm); V.append(M @ ((l if h else p - nrm * .3) + nrm * .0016))
        for i in range(nr):
            for k in range(nw): F.append((i * nw + k, (i + 1) * nw + k, (i + 1) * nw + (k + 1) % nw, i * nw + (k + 1) % nw))
        mesh('Blank', V, F).data.materials.append(bl)
    if pas == 2:
        random.seed(11); gl = N('Funke'); gl.t.nodes.remove(gl.b); em = gl.n('ShaderNodeEmission'); em.inputs[0].default_value = (1., .70, .42, 1); em.inputs[1].default_value = 26; gl.l(em.outputs[0], gl.out.inputs[0]); V, F = [], []
        for _ in range(300):
            d = (Nn * abs(random.gauss(.35, .35)) + Vector((random.gauss(.0, .6), random.gauss(-.1, .6), random.gauss(-.05, .6)))).normalized()
            if d.dot(Nn) < .03: continue
            r = random.random() ** 2.4 * 1.1; ln = random.uniform(.03, .16) * (.4 + r); w = random.uniform(.0005, .0013); a = P + d * (r + .01); b = P + d * (r + ln) + Vector((0, 0, -.05 * r)); q = d.cross(Vector((.4, -1, .2))).normalized() * w; k = len(V); V += [a - q * .2, a + q * .2, b + q, b - q]; F.append((k, k + 1, k + 2, k + 3))
        mesh('Funken', V, F, False).data.materials.append(gl.m)
        d = bpy.data.lights.new('F', 'POINT'); d.energy = 5; d.shadow_soft_size = .02; d.color = (1., .72, .48); o = bpy.data.objects.new('F', d); bpy.context.collection.objects.link(o); o.location = P + Nn * .10
    area((-3.5, 2.2, 4), (.6, -.2, .7), 1.6, 420, EIS); area((4.5, 1.2, 2.2), (.8, -.3, .6), 1.0, 120, (.6, .78, 1.)); area((1, -6, 3), P, 2, 60, EIS); area((3.2, -2.6, 2.6), P, .5, 26, EIS)
    kamera((3.9, -6.3, 1.45), P + Vector((-.30, .2, .16)), 80, P + Nn * .02, 5.6); bpy.context.view_layer.update()
    c = w2c(bpy.context.scene, bpy.context.scene.camera, P); print('PIX', c.x, 1 - c.y)
    return dict(exposure=.45)
def licht():
    welt((.012, .017, .026), 1.); gp = gips(); H3 = []
    for i, (f, mt) in enumerate(((adrian, lack('Horizont', (.055, .075, .105), .2)), (brodie, lack('Khaki', (.085, .075, .045), .2)), (m1916, lack(abrieb=.3)))):
        y = (i - 1) * 3.95 - .12; b = bueste(gp, f'B{i}'); H, _ = f(mt)
        for o in (b, H): o.location = (y, 0, 0); o.rotation_euler = (0, 0, math.radians(194))
        H.location.z = .10; spot((y + 5.0, -4.6, 7.4), (y + .1, 0, -.1), 9000, 22, .25, .03, EIS)
    area((-2, 7, 4), (0, 0, 0), 6, 420, (.55, .72, 1.)); area((-6, -12, 1), (0, 0, 0), 8, 70, (.6, .75, 1.)); area((5, 6, 1.5), (0, 0, 0), 4, 200, (.55, .72, 1.))
    # Sandsackbruestung davor
    random.seed(8); sack = matt('Sack', (.105, .095, .075), .95, .8, 34, .03)
    for r in range(3):
        for i in range(16):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1, location=(-12.6 + i * 1.72 + (r % 2) * .86 + random.uniform(-.1, .1), -1.75 + random.uniform(-.08, .08) + r * .08, -3.55 + r * .66 + random.uniform(-.04, .04)), rotation=(random.uniform(-.08, .08), random.uniform(-.05, .05), random.uniform(-.12, .12)))
            o = bpy.context.object; o.scale = (.95, .62, .40); o.data.materials.append(sack)
            for v in o.data.vertices: q = Vector([math.copysign(abs(c) ** .70, c) for c in v.co]); v.co = q * (1 + .06 * mn.noise(v.co * 2.6 + Vector((i, r, 1))) + .018 * mn.noise(v.co * 9 + Vector((i, r, 5))))
            for p in o.data.polygons: p.use_smooth = True
    area((-3, -10, 1.5), (0, -1.8, -3.), 5, 95, (.62, .78, 1.)); area((-9, -1, 3), (0, -1.8, -2.6), 3, 260, EIS)
    kamera((0, -18, .25), (0, 0, -.35), 56, (0, -.7, .3), 8)
    S0 = bpy.context.scene; S0.render.film_transparent = True; S0.render.image_settings.color_mode = 'RGBA'
def stellen(q):
    sp = [o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SPOT']
    for i, o in enumerate(sp): y = (i - 1) * 3.95 - .12; a = math.radians(q); o.location = (y + 6.6 * math.sin(a), -4.6, 2.6 + 7.2 * math.cos(a)); zielen(o, (y + .1, 0, -.1))
if __name__ == '__main__':
    a = sys.argv[1:]; w, h, spp = map(int, a[2:5])
    if a[0] == 'einschlag':
        for p in range(3): reset(); kw = einschlag(p); render(f'{a[1]}{p}.png', w, h, spp, **kw)
    else:
        reset(); licht(); bpy.context.scene.render.use_persistent_data = True; n = 48; os.makedirs(a[1], exist_ok=True)
        for f in (map(int, a[5].split(',')) if len(a) > 5 else range(n)):
            p = f'{a[1]}/{f:03d}.png'
            if not os.path.exists(p): stellen(-58 + 108 * f / (n - 1)); render(p, w, h, spp, .5)
