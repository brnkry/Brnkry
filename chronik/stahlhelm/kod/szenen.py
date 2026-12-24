"""Musterbilder: python szenen.py <szene> <out.png> <w> <h> <spp>"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy
from helm import *
from mathutils import noise as mn, Vector

EIS = (.72, .85, 1.0)


def gelaende(gr, n, amp, mat, seed=0, mulde=None, z0=0):
    """Fraktal verschobener Boden."""
    xs = np.linspace(-gr, gr, n); V = []
    for y in xs:
        for x in xs:
            p = Vector((x * .45 + seed, y * .45, seed))
            h = mn.fractal(p, 1.0, 2.1, 5) * amp + abs(mn.fractal(p * 5.5, .9, 2.0, 5)) * amp * .42 + mn.fractal(p * 26, .8, 2., 3) * amp * .07
            if mulde:
                for mx, my, r, t in mulde: h += t * math.exp(-((x - mx) ** 2 + (y - my) ** 2) / r ** 2)
            V.append((x, y, h + z0))
    F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]
    o = mesh('Boden', V, F); o.data.materials.append(mat)
    A = np.array(V)[:, 2].reshape(n, n)
    return o, lambda x, y: float(A[int(np.clip((y + gr) / (2 * gr) * (n - 1), 0, n - 1)), int(np.clip((x + gr) / (2 * gr) * (n - 1), 0, n - 1))])


def klumpen(hoehe, mat, n, gr, smin, smax, frei=None, seed=1):
    random.seed(seed); base = []
    for k in range(6):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1, location=(0, 0, -50)); o = bpy.context.object
        for v in o.data.vertices:
            q = v.co.copy() * 1.4 + Vector((k * 9, 0, 0)); v.co *= 1 + mn.fractal(q, 1., 2., 4) * .55
        for p in o.data.polygons: p.use_smooth = True
        o.data.materials.append(mat); base.append(o.data)
    for i in range(n):
        x, y = random.uniform(-gr, gr), random.uniform(-gr, gr)
        s = smin * (smax / smin) ** (random.random() ** 3)
        if frei and frei(x, y, s): continue
        o = bpy.data.objects.new('k', base[i % 6]); bpy.context.collection.objects.link(o)
        o.location = (x, y, hoehe(x, y) + s * .15); o.scale = (s, s * random.uniform(.6, 1), s * random.uniform(.45, .9)); o.rotation_euler = [random.uniform(0, 6) for _ in range(3)]


def gras(hoehe, mat, n, gr, h0, seed=3, frei=None):
    random.seed(seed); V, F = [], []
    for _ in range(n):
        cx, cy = random.uniform(-gr, gr), random.uniform(-gr, gr)
        if frei and frei(cx, cy): continue
        for _ in range(random.randint(8, 26)):
            x, y = cx + random.gauss(0, .10), cy + random.gauss(0, .10); z = hoehe(x, y) - .03
            a, hh, b, w = random.uniform(0, 6.28), h0 * random.uniform(.35, 1.15), random.uniform(.1, .9), random.uniform(.006, .013)
            dx, dy = math.cos(a), math.sin(a); k = len(V)
            for i in range(6):
                t = i / 5; ww = w * (1 - t * .95)
                V += [(x + dx * b * hh * t * t - dy * ww, y + dy * b * hh * t * t + dx * ww, z + hh * (t - .35 * b * t * t)), (x + dx * b * hh * t * t + dy * ww, y + dy * b * hh * t * t - dx * ww, z + hh * (t - .35 * b * t * t))]
                if i: F.append((k + 2 * i - 2, k + 2 * i - 1, k + 2 * i + 1, k + 2 * i))
    o = mesh('Gras', V, F); o.data.materials.append(mat)


# 1. Der Fund: verrosteter Helm in der Ackerkrume, Morgen, Gegenlicht im Dunst
def fund():
    himmel((.62, .68, .74), (.20, .27, .36), .55)
    e = matt('Erde', (.075, .052, .036), .92, .8, 9, .05)
    _, h = gelaende(9, 420, .30, e, 4, [(0, 0, 1.3, -.28), (1.6, 1.4, .9, .15)])
    klumpen(h, e, 2600, 6, .02, .22, lambda x, y, s: math.hypot(x, y) < 1.35 + s)
    g = matt('Halm', (.20, .19, .085), .75, .1)
    gras(h, g, 190, 6, .75, frei=lambda x, y: math.hypot(x, y) < 1.7 or (x > .2 and abs(y - .4 * x) < 1.4))
    H, _ = m1916(rost(), .02); H.location = (0, 0, -.42); H.rotation_euler = (math.radians(13), math.radians(-9), math.radians(-150))
    area((-7, 5, 3.2), (0, 0, .4), 3.5, 1500, (1., .93, .84)); area((6, -3, 5), (0, 0, .3), 4, 620, EIS)
    nebel((0, 0, 1.6), (40, 40, 4.5), .0050, (.85, .9, 1.), .6)
    kamera((6.0, -5.0, 1.55), (.2, .1, .30), 60, (.55, -.5, .45), 4.0)
    return dict(exposure=-.1)


def buehne(farbe=(.018, .021, .026)):
    V, F = [], []
    prof = [(-40, 0)] + [(4 + 8 * math.sin(t * math.pi / 40), 8 - 8 * math.cos(t * math.pi / 40)) for t in range(21)] + [(12, 60)]
    for i, (y, z) in enumerate(prof):
        V += [(-70, y, z - 2.62), (70, y, z - 2.62)]
        if i: F.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
    mesh('Kehle', V, F).data.materials.append(matt('Boden', farbe, .42, .05, 6))


# 2. Licht statt Splitter: gleiche Bueste, gleiches Licht von schraeg oben hinten, drei Helme. Schatten = Schutz
def licht():
    welt((.010, .014, .020), 1.); buehne(); gp = gips()
    for i, (f, mt) in enumerate(((adrian, lack('Horizont', (.055, .075, .105), .2)), (brodie, lack('Khaki', (.085, .075, .045), .2)), (m1916, lack(abrieb=.3)))):
        y = (i - 1) * 3.95 - .12
        b = bueste(gp, f'B{i}'); H, _ = f(mt)
        for o in (b, H): o.rotation_euler = (0, 0, math.radians(-90))
        # Reihe entlang X, Blick nach links unten zur Kamera -Y ... Profil
        for o in (b, H): o.location = (y, 0, 0); o.rotation_euler = (0, 0, math.radians(180 + 14))
        H.location.z = .10
        spot((y + 5.0, -4.6, 7.4), (y + .1, 0, -.1), 9000, 22, .25, .03, EIS)
    area((-2, 7, 4), (0, 0, 0), 6, 130, (.55, .72, 1.)); area((-6, -12, 1), (0, 0, 0), 8, 60, (.6, .75, 1.))
    nebel((0, 0, 4), (40, 24, 14), .010, (.8, .88, 1.), .3)
    kamera((0, -18, .25), (0, 0, -.25), 56, (0, -.7, .3), 5.6)
    return dict(exposure=.5)


def balken(x0, x1, y, z, mat, seed):
    random.seed(seed)


# 3. Im Graben: Rueckenansicht, der Nackenschirm im Vordergrund, Explosion am Nachthimmel
def graben():
    himmel((.030, .050, .085), (.006, .010, .020), 1.)
    e = matt('Lehm', (.060, .046, .034), .55, .9, 5, .09); hz = matt('Holz', (.085, .062, .042), .75, .7, 7, .05)
    tu = matt('Tuch', (.060, .066, .058), .95, .9, 55, .02); sack = matt('Sack', (.10, .088, .066), .95, .7, 40, .02)
    random.seed(7)
    # Grabenwaende laengs der Blickrichtung +X
    for sg in (1, -1):
        for i in range(26):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(3.2 + i * 1.55, sg * (4.1 + random.uniform(-.12, .12)), -1.6 + random.uniform(-.2, .2)), rotation=(random.uniform(-.05, .05), random.uniform(-.03, .03), random.uniform(-.06, .06)))
            o = bpy.context.object; o.scale = (.26, .26, 9.5); o.data.materials.append(hz)
        for k in range(9):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(20, sg * (4.38 + random.uniform(-.04, .04)), -5.8 + k * 1.02), rotation=(0, random.uniform(-.004, .004), 0))
            o = bpy.context.object; o.scale = (44, .14, .94); o.data.materials.append(hz)
        for i in range(24):
            for r in range(2):
                bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1, location=(1.5 + i * 1.75 + r * .8 + random.uniform(-.15, .15), sg * (4.9 + random.uniform(-.2, .2)), 3.65 + r * .72 + random.uniform(-.05, .05)), rotation=(random.uniform(-.1, .1), random.uniform(-.1, .1), random.uniform(-.2, .2)))
                o = bpy.context.object; o.scale = (.98, .62, .42); o.data.materials.append(sack)
                for v in o.data.vertices: v.co = Vector([math.copysign(abs(c) ** .72, c) for c in v.co]) * (1 + .05 * mn.noise(v.co * 3 + Vector((i, r, sg))))
                for p in o.data.polygons: p.use_smooth = True
    for sg in (1, -1):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(20, sg * 6.6, -1.6)); o = bpy.context.object; o.scale = (70, 4, 10.2); o.data.materials.append(e)
    bpy.ops.mesh.primitive_plane_add(size=90, location=(20, 0, -6.4)); bpy.context.object.data.materials.append(e)
    # Drei Figuren von hinten: Helm, Hals, Mantel
    lk = lack(abrieb=.55, nass=.6)
    for x, y, z, rz, s in ((0, .95, 0, 7, 1), (6.6, -1.7, -.35, -10, 1), (12.5, .8, -.2, 14, 1)):
        H, _ = m1916(lk, name=f'H{x}'); H.location = (x, y, z); H.rotation_euler = (0, math.radians(-8), math.radians(rz))
        t = [((0, 0, .62), (.95, .76, .82), (0, 0, 0)), ((-.12, 0, -.45), (.55, .54, .95), (0, 0, 0)), ((-.18, 0, -.98), (.74, .80, .30), (0, .15, 0)), ((-.28, 0, -1.5), (.85, 1.3, .55), (0, 0, 0)),
             ((-.3, 1.2, -2.0), (.72, .85, .62), (.35, 0, 0)), ((-.3, -1.2, -2.0), (.72, .85, .62), (-.35, 0, 0)), ((-.25, 0, -3.0), (1.05, 1.85, 1.7), (0, 0, 0)),
             ((-.15, 1.95, -3.4), (.58, .52, 1.6), (.08, 0, 0)), ((-.15, -1.95, -3.4), (.58, .52, 1.6), (-.08, 0, 0)), ((-.2, 0, -5.4), (1.1, 1.65, 2.2), (0, 0, 0))]
        o = verschmelzen(f'Mantel{x}', t, tu, .05, 8); o.location = (x, y, z); o.rotation_euler = (0, 0, math.radians(rz))
    # Sprengpunkt am Himmel: Kern + Splitterbahnen + Licht
    P = Vector((46, 5.0, 17)); random.seed(3)
    gl = N('Glut'); gl.t.nodes.remove(gl.b); em = gl.n('ShaderNodeEmission'); em.inputs[0].default_value = (1., .74, .48, 1); em.inputs[1].default_value = 34; gl.l(em.outputs[0], gl.out.inputs[0])
    V, F = [], []
    for _ in range(70):
        d = Vector((random.gauss(-.25, .75), random.gauss(0, .8), random.gauss(-.75, .55))).normalized()
        r0 = random.uniform(2, 11); r1 = r0 + random.uniform(.5, 2.2); w = random.uniform(.006, .013)
        q = d.cross(Vector((0, .3, 1))).normalized() * w; k = len(V); a, b = P + d * r0, P + d * r1 + Vector((0, 0, -.008 * r1 * r1))
        V += [a - q * .3, a + q * .3, b + q, b - q]; F.append((k, k + 1, k + 2, k + 3))
    o = mesh('Bahnen', V, F, False); o.data.materials.append(gl.m)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=.42, location=P); bpy.context.object.data.materials.append(gl.m)
    d = bpy.data.lights.new('Blitz', 'POINT'); d.energy = 110000; d.shadow_soft_size = .5; d.color = (1., .86, .72); o = bpy.data.objects.new('Blitz', d); bpy.context.collection.objects.link(o); o.location = P
    rauch(P, 3.2)
    area((-5, 6, 7), (0, .9, .6), 2.5, 420, (.50, .70, 1.)); area((-7, -6, 3), (0, 0, 0), 5, 90, (.45, .65, 1.))
    nebel((18, 0, 6), (56, 60, 34), .012, (.75, .84, 1.), .55)
    kamera((-9.6, -2.0, .55), (6, .85, 1.35), 38, (-.9, .9, .5), 11)
    return dict(exposure=.35)


def rauch(P, r):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=P); o = bpy.context.object
    m = bpy.data.materials.new('Rauch'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); L = t.links.new
    u = t.nodes.new('ShaderNodeOutputMaterial'); v = t.nodes.new('ShaderNodeVolumeScatter'); c = t.nodes.new('ShaderNodeTexCoord')
    n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .75; n.inputs['Detail'].default_value = 7; L(c.outputs['Object'], n.inputs['Vector'])
    ln = t.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L(c.outputs['Object'], ln.inputs[0])
    d = t.nodes.new('ShaderNodeMath'); d.operation = 'MULTIPLY_ADD'; L(ln.outputs['Value'], d.inputs[0]); d.inputs[1].default_value = -.24 / r * 1.0; L(n.outputs[0], d.inputs[2])
    k = t.nodes.new('ShaderNodeMath'); k.operation = 'MULTIPLY_ADD'; L(d.outputs[0], k.inputs[0]); k.inputs[1].default_value = 9; k.inputs[2].default_value = -3.1; k.use_clamp = False
    q = t.nodes.new('ShaderNodeMath'); q.operation = 'MAXIMUM'; L(k.outputs[0], q.inputs[0]); q.inputs[1].default_value = 0
    L(q.outputs[0], v.inputs['Density']); v.inputs['Anisotropy'].default_value = .3; L(v.outputs[0], u.inputs['Volume']); o.data.materials.append(m)


# 4. Einschlag: Makro auf den Nackenschirm, Splitter prallt ab
def einschlag():
    welt((.004, .006, .010), 1.)
    H, s = m1916(lack(abrieb=.75, nass=.35)); H.rotation_euler = (0, math.radians(6), math.radians(205))
    bpy.context.view_layer.update()
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get(); ev = s.evaluated_get(dg); M = s.matrix_world
    o0 = Vector((2.2, -2.6, 1.6)); ziel = Vector((1.05, -.62, .42))
    ok, loc, nrm, _ = ev.ray_cast(M.inverted() @ o0, (M.inverted().to_3x3() @ (ziel - o0)).normalized())
    P = M @ loc; Nn = (M.to_3x3() @ nrm).normalized(); print('Treffer', ok, P, Nn)
    random.seed(11)
    gl = N('Funke'); gl.t.nodes.remove(gl.b); em = gl.n('ShaderNodeEmission'); em.inputs[0].default_value = (1., .70, .42, 1); em.inputs[1].default_value = 26; gl.l(em.outputs[0], gl.out.inputs[0])
    V, F = [], []
    for _ in range(240):
        d = (Nn * abs(random.gauss(.35, .35)) + Vector((random.gauss(.15, .6), random.gauss(-.1, .6), random.gauss(-.25, .55)))).normalized()
        if d.dot(Nn) < .03: continue
        r = random.random() ** 2.2 * 1.0; ln = random.uniform(.03, .16) * (.4 + r); w = random.uniform(.0005, .0013)
        a = P + d * (r + .02); b = P + d * (r + ln) + Vector((0, 0, -.05 * r)); q = d.cross(Vector((.4, -1, .2))).normalized() * w; k = len(V)
        V += [a - q * .2, a + q * .2, b + q, b - q]; F.append((k, k + 1, k + 2, k + 3))
    mesh('Funken', V, F, False).data.materials.append(gl.m)
    # Splitter: gezacktes Stahlstueck
    st = stahl()
    for (off, sc, sub) in ((Nn * .34 + Vector((.12, -.10, .26)), .115, 2), (Nn * .62 + Vector((-.1, .1, -.32)), .035, 1), (Nn * .5 + Vector((.42, .0, .05)), .028, 1)):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1, location=P + off, rotation=(1, .5, 2)); o = bpy.context.object
        for v in o.data.vertices: v.co = Vector((v.co.x * 1.5, v.co.y * .75, v.co.z * .5)) * (1 + .75 * mn.noise(v.co * 1.9 + Vector((sc * 40, 3, 1))))
        o.scale = (sc,) * 3; o.data.materials.append(st)
    d = bpy.data.lights.new('F', 'POINT'); d.energy = 5; d.shadow_soft_size = .03; d.color = (1., .72, .48); o = bpy.data.objects.new('F', d); bpy.context.collection.objects.link(o); o.location = P + Nn * .14
    area((-3.5, 2.2, 4), (.6, -.2, .7), 1.6, 420, EIS); area((4.5, 1.2, 2.2), (.8, -.3, .6), 1.0, 120, (.6, .78, 1.)); area((1, -6, 3), P, 2, 26, EIS)
    kamera((3.9, -6.3, 1.25), P + Vector((-.42, .3, .42)), 78, P + Nn * .05, 5.6)
    return dict(exposure=.35)


# 5. Fuenfhundert Jahre: Schaller und M1916 im selben Licht
def linie():
    welt((.008, .011, .016), 1.); buehne((.012, .014, .018))
    A, _ = schaller(stahl()); B, _ = m1916(lack(abrieb=.45))
    A.location = (-2.05, .1, -.455); B.location = (2.0, .1, -.465)
    A.rotation_euler = (0, 0, math.radians(180 + 12)); B.rotation_euler = (0, 0, math.radians(180 + 12))
    sm = matt('Sockel', (.022, .025, .030), .45, .05)
    for x in (-1.85, 1.9):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, .1, -1.42)); o = bpy.context.object; o.scale = (3.1, 2.7, 1.9); o.data.materials.append(sm)
        b = o.modifiers.new('b', 'BEVEL'); b.width = .02; b.segments = 3
        area((x + 1.2, 3.8, 4.4), (x, 0, .5), 1.2, 420, EIS); area((x - .8, -2.2, 6.2), (x, 0, .6), 1.6, 130, (.9, .95, 1.))
    area((-9, -5, 2), (0, 0, .5), 3, 70, EIS)
    nebel((0, 2, 3), (40, 30, 12), .010, (.8, .88, 1.), .2)
    kamera((0, -13.5, 1.35), (0, 0, .28), 62, (0, -.9, .5), 4)
    return dict(exposure=.5)


def bewegung(ordner, w, h, spp, n=96):
    """Das Licht wandert von vorn nach hinten ueber die drei Buesten."""
    reset(); licht()
    if not os.path.exists('hd/licht2.png'): render('hd/licht2.png', 1920, 1080, 26, .5)
    S = bpy.context.scene; S.render.use_persistent_data = True
    sp = [o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SPOT']
    K = S.camera; k0 = K.location.copy(); os.makedirs(ordner, exist_ok=True)
    for f in range(n):
        p = f'{ordner}/{f:03d}.png'
        if os.path.exists(p): continue
        t = f / (n - 1); t = t * t * (3 - 2 * t)
        for i, o in enumerate(sp):
            y = (i - 1) * 3.95 - .12; q = math.radians(-58 + 108 * t)
            o.location = (y + 6.6 * math.sin(q), -4.6, 2.6 + 7.2 * math.cos(q)); zielen(o, (y + .1, 0, -.1))
        K.location = k0 + Vector((-.9 + 1.8 * t, 1.6 * t, 0)); zielen(K, (0, 0, -.25))
        render(p, w, h, spp, .5)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'bewegung': bewegung(a[1], int(a[2]), int(a[3]), int(a[4])); sys.exit()
    reset(); kw = globals()[a[0]]() or {}
    render(a[1], int(a[2]), int(a[3]), int(a[4]), **kw)
