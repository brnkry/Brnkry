"""Stahlhelm-Film: Modelle und Materialien (Blender/Cycles, bpy). 1 Einheit = 10 cm."""
import bpy, math, random
import numpy as np
from scipy.interpolate import PchipInterpolator


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def interp(keys):
    """Spiegelsymmetrische Funktion ueber dem Winkel (Grad, 0 = vorn)."""
    k = sorted(keys.items())
    x = np.array([a for a, _ in k], float); y = np.array([b for _, b in k], float)
    xs = np.concatenate([-x[1:][::-1], x, 360 - x[:-1][::-1]])
    ys = np.concatenate([y[1:][::-1], y, y[:-1][::-1]])
    f = PchipInterpolator(xs, ys)
    return lambda d: f(np.mod(d, 360))


def mesh(name, v, f, smooth=True):
    m = bpy.data.meshes.new(name); m.from_pydata([tuple(map(float, p)) for p in v], [], f); m.update()
    o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o)
    if smooth:
        m.polygons.foreach_set('use_smooth', [True] * len(m.polygons)); m.update()
    return o


def schale(name, a, b, n, H, joint, rim, out, pw, dicke=0.012, nphi=360, nd=48, nf=36, kamm=0, afront=None):
    """Helmschale: Kuppel (Superellipse) + ausgestellter Rand. Winkelfunktionen in Einheiten."""
    d = np.linspace(0, 360, nphi, endpoint=False); ph = np.radians(d)
    zb, zr, e, p = joint(d), rim(d), out(d), pw(d)
    c, s = np.cos(ph), np.sin(ph)
    ax = np.where(c > 0, afront or a, a)
    V = [(0, 0, H)]; rows = []
    for i in range(1, nd + 1):
        al = i / nd * math.pi / 2
        r, h = math.sin(al) ** (2 / n), max(math.cos(al), 0) ** (2 / n)
        z = zb + (H - zb) * h
        rows.append(np.stack([ax * c * r, b * s * r, z], 1))
    nl = np.hypot(c / ax, s / b); nx, ny = c / ax / nl, s / b / nl
    for i in range(1, nf + 1):
        t = i / nf
        o = e * t ** p; dz = (zb - zr) * (1 - (1 - t) ** 1.25)
        rows.append(np.stack([ax * c + nx * o, b * s + ny * o, zb - dz], 1))
    A = np.stack(rows)
    V += A.reshape(-1, 3).tolist(); F = []
    ix = lambda i, j: 1 + i * nphi + j % nphi
    F += [(0, ix(0, j), ix(0, j + 1)) for j in range(nphi)]
    for i in range(len(rows) - 1):
        F += [(ix(i, j), ix(i + 1, j), ix(i + 1, j + 1), ix(i, j + 1)) for j in range(nphi)]
    ob = mesh(name, V, F)
    m = ob.modifiers.new('d', 'SOLIDIFY'); m.thickness = dicke; m.offset = -1
    bv = ob.modifiers.new('b', 'BEVEL'); bv.width = dicke * .3; bv.segments = 2; bv.limit_method = 'ANGLE'; bv.angle_limit = 1
    return ob


def zyl(name, r, h, loc, rot, seg=48, bev=.01):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=seg)
    o = bpy.context.object; o.name = name
    b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 3
    for p in o.data.polygons: p.use_smooth = True
    return o


def niet(loc, r=.045):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=24, ring_count=12)
    o = bpy.context.object
    for p in o.data.polygons: p.use_smooth = True
    return o


def gruppe(name, obs, mat):
    e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e)
    for o in obs:
        o.parent = e
        if mat: o.data.materials.append(mat)
    return e


# Masse: Dean 1920 S. 134 (Kuppel 9 in lang, Nackenschutz unten 9,28 in), Groesse 66: L 30,8 B 24,2 H 17,3 cm
def m1916(mat, dicke=.012, name='M1916'):
    j = interp({0: .93, 40: .92, 75: .86, 110: .80, 180: .74})
    r = interp({0: .70, 28: .665, 44: .56, 57: .33, 70: .15, 90: .08, 135: .03, 180: .0})
    o = interp({0: .46, 25: .42, 48: .27, 66: .17, 95: .17, 130: .26, 180: .37})
    p = interp({0: 1.15, 40: 1.3, 70: 1.7, 110: 1.9, 180: 1.9})
    s = schale(name, 1.15, .99, 2.55, 1.73, j, r, o, p, dicke)
    L = [s]
    for sg in (1, -1):
        g = math.radians(82) * sg; x, y = 1.12 * math.cos(g), .955 * math.sin(g)
        rot = (math.radians(90), 0, 0)
        L += [zyl('l1', .105, .10, (x, y + sg * .02, 1.13), rot), zyl('l2', .066, .20, (x, y + sg * .10, 1.13), rot),
              zyl('l3', .034, .03, (x, y + sg * .205, 1.13), rot)]
        g = math.radians(47) * sg; L.append(niet((1.15 * math.cos(g), .99 * math.sin(g), .97)))
    L.append(niet((-1.15, 0, .82)))
    return gruppe(name, L, mat), s


def brodie(mat):
    c = lambda v: interp({0: v, 90: v, 180: v})
    j = c(.86); r = interp({0: .70, 90: .60, 180: .70}); o = interp({0: .46, 90: .40, 180: .44}); p = c(1.05)
    s = schale('Brodie', 1.10, .98, 2.05, 1.60, j, r, o, p, .010)
    return gruppe('BrodieG', [s, niet((0, 0, 1.6), .05)], mat), s


def adrian(mat):
    c = lambda v: interp({0: v, 90: v, 180: v})
    j = interp({0: .84, 90: .74, 180: .72}); r = interp({0: .60, 60: .58, 90: .56, 180: .46})
    o = interp({0: .30, 45: .21, 90: .11, 135: .16, 180: .23}); p = c(1.1)
    s = schale('Adrian', 1.13, .95, 2.05, 1.62, j, r, o, p, .009)
    # Kamm entlang der Mittellinie
    V, F = [], []; N = 80
    for i in range(N + 1):
        t = math.radians(28 + 124 * i / N)
        prof = math.sin(math.pi * i / N) ** .45
        cx, cz = 1.13 * math.cos(t), .80 + .82 * math.sin(t)
        nx, nz = math.cos(t), math.sin(t)
        h = .16 * prof
        for w, k in ((-.17, -.01), (-.075, .35), (-.055, .85), (0, 1), (.055, .85), (.075, .35), (.17, -.01)):
            V.append((cx + nx * h * k, w * (.35 + .65 * prof), cz + nz * h * k))
        if i:
            for q in range(6):
                a = (i - 1) * 7 + q; F.append((a, a + 1, a + 8, a + 7))
    k = mesh('Kamm', V, F)
    return gruppe('AdrianG', [s, k], mat), s


def schaller(mat):
    """Deutscher Schaller, 15. Jh.: glatte Glocke mit langem Nackenschirm und Sehschlitzkante."""
    j = interp({0: .72, 60: .74, 110: .76, 180: .74})
    r = interp({0: .16, 40: .18, 75: .22, 110: .18, 150: .08, 180: .02})
    o = interp({0: .08, 50: .09, 90: .12, 120: .30, 150: .68, 180: 1.02})
    p = interp({0: 1.5, 90: 1.5, 180: 1.25})
    s = schale('Schaller', 1.20, 1.0, 2.05, 1.72, j, r, o, p, .016)
    V, F = [], []; N = 90
    for i in range(N + 1):
        t = math.radians(8 + 150 * i / N); prof = math.sin(math.pi * i / N) ** .6
        cx, cz = 1.2 * math.cos(t), .73 + .99 * math.sin(t)
        for w, k in ((-.10, 0), (-.012, 1), (.012, 1), (.10, 0)):
            V.append((cx + math.cos(t) * .055 * k * prof, w, cz + math.sin(t) * .055 * k * prof))
        if i:
            for q in range(3):
                a = (i - 1) * 4 + q; F.append((a, a + 1, a + 5, a + 4))
    g = mesh('Grat', V, F)
    L = [s, g]
    for d in (35, -35, 70, -70, 105, -105, 140, -140, 180):
        q = math.radians(d); L.append(niet((1.2 * math.cos(q), 1.0 * math.sin(q), .80), .035))
    return gruppe('SchallerG', L, mat), s


def verschmelzen(name, teile, mat, voxel=.035, glatt=14):
    """Ellipsoide -> ein glatter Koerper (Voxel-Remesh)."""
    obs = []
    for (x, y, z), (a, b, c), rot in teile:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1, location=(x, y, z), rotation=rot); o = bpy.context.object
        o.scale = (a, b, c); obs.append(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = voxel; r.use_smooth_shade = True
    m = o.modifiers.new('s', 'SMOOTH'); m.iterations = glatt; m.factor = .6
    if mat: o.data.materials.append(mat)
    return o


def bueste(mat, name='Bueste'):
    """Neutrale Gipsbueste ohne Gesicht."""
    t = [((-.03, 0, .72), (.98, .77, .80), (0, 0, 0)), ((.30, 0, .12), (.62, .60, .84), (0, .06, 0)), ((.34, 0, -.36), (.52, .46, .34), (0, .22, 0)), ((.62, 0, -.46), (.22, .26, .20), (0, 0, 0)),
         ((.89, 0, .14), (.14, .10, .25), (0, .30, 0)), ((-.14, 0, -.55), (.53, .53, .95), (0, -.22, 0)), ((-.24, 0, -1.02), (.66, .95, .40), (0, .1, 0)),
         ((-.20, 0, -1.62), (.84, 1.80, .66), (0, 0, 0)), ((-.18, 0, -2.45), (.93, 1.86, 1.35), (0, 0, 0)), ((-.18, 0, -2.1), (.90, 1.88, .9), (0, 0, 0)), ((-.12, .76, .20), (.17, .06, .27), (0, .15, 0)), ((-.12, -.76, .20), (.17, .06, .27), (0, .15, 0))]
    return verschmelzen(name, t, mat)


# ---------- Materialien ----------
class N:
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True
        s.t = s.m.node_tree; s.t.nodes.clear()
        s.out = s.t.nodes.new('ShaderNodeOutputMaterial'); s.b = s.t.nodes.new('ShaderNodeBsdfPrincipled')
        s.l(s.b.outputs[0], s.out.inputs[0])
        s.co = s.t.nodes.new('ShaderNodeTexCoord').outputs['Object']
    def l(s, a, b): s.t.links.new(a, b)
    def n(s, k, **kw):
        x = s.t.nodes.new(k)
        for a, v in kw.items(): setattr(x, a, v)
        return x
    def noise(s, sc, det=8, rough=.6, dist=0, co=None):
        x = s.n('ShaderNodeTexNoise'); x.inputs['Scale'].default_value = sc; x.inputs['Detail'].default_value = det
        x.inputs['Roughness'].default_value = rough; x.inputs['Distortion'].default_value = dist
        s.l(co or s.co, x.inputs['Vector']); return x.outputs[0]
    def ramp(s, v, *st):
        x = s.n('ShaderNodeValToRGB'); el = x.color_ramp.elements
        while len(el) < len(st): el.new(.5)
        for q, (p, c) in zip(el, st):
            q.position = p; q.color = (*c, 1) if isinstance(c, tuple) else (c, c, c, 1)
        s.l(v, x.inputs[0]); return x.outputs[0]
    def mix(s, f, a, b):
        x = s.n('ShaderNodeMix', data_type='RGBA'); s.l(f, x.inputs[0])
        for v, i in ((a, 6), (b, 7)):
            if isinstance(v, tuple): x.inputs[i].default_value = (*v, 1)
            else: s.l(v, x.inputs[i])
        return x.outputs[2]
    def math(s, op, a, b):
        x = s.n('ShaderNodeMath', operation=op)
        for v, i in ((a, 0), (b, 1)):
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: s.l(v, x.inputs[i])
        return x.outputs[0]
    def bump(s, h, st, dist=.02, nrm=None):
        x = s.n('ShaderNodeBump'); x.inputs['Strength'].default_value = st; x.inputs['Distance'].default_value = dist
        s.l(h, x.inputs['Height'])
        if nrm: s.l(nrm, x.inputs['Normal'])
        return x.outputs[0]
    def set(s, k, v):
        i = s.b.inputs[k]
        if hasattr(v, 'links') or hasattr(v, 'is_linked'): s.l(v, i)
        else: i.default_value = (*v, 1) if isinstance(v, tuple) else v


def lack(name='Feldgrau', farbe=(.075, .088, .070), abrieb=.5, nass=0):
    m = N(name)
    geo = m.n('ShaderNodeNewGeometry').outputs['Pointiness']
    kante = m.ramp(geo, (.505, 0.), (.56, 1.))
    gro = m.noise(2.2, 10, .62, .3); fein = m.noise(38, 6, .7); mik = m.noise(260, 3, .6)
    kr = m.n('ShaderNodeMapping'); m.l(m.co, kr.inputs[0]); kr.inputs['Scale'].default_value = (3, 60, 9); kr.inputs['Rotation'].default_value = (.4, .7, .2)
    strich = m.ramp(m.noise(3.0, 5, .6, .6, kr.outputs[0]), (.66, 0.), (.70, 1.))
    ab = m.ramp(m.math('MULTIPLY', m.noise(5, 12, .72, .4), m.ramp(fein, (.3, .7), (.7, 1.))), (.60 - .1 * abrieb, 0.), (.63 - .1 * abrieb, 1.))
    wear = m.math('MAXIMUM', m.math('MAXIMUM', ab, m.math('MULTIPLY', kante, m.ramp(fein, (.42, 0.), (.55, 1.)))), m.math('MULTIPLY', strich, m.ramp(gro, (.5, 0.), (.6, 1.))))
    f2 = tuple(c * .82 for c in farbe); f3 = tuple(min(1, c * 1.2) for c in farbe)
    col = m.mix(m.ramp(gro, (.35, 0.), (.68, 1.)), f2, f3)
    met = m.mix(m.ramp(fein, (.35, 0.), (.65, 1.)), (.05, .027, .017), (.23, .22, .21))
    m.set('Base Color', m.mix(wear, col, met))
    m.set('Metallic', m.math('MULTIPLY', wear, .75))
    m.set('Roughness', m.ramp(gro, (.3, .44 - .22 * nass), (.7, .66 - .25 * nass)))
    m.set('Specular IOR Level', .45)
    m.set('Normal', m.bump(mik, .12, .004, m.bump(wear, .35, -.006, m.bump(fein, .10, .008))))
    return m.m


def rost(name='Rost'):
    m = N(name)
    a = m.noise(3.0, 12, .68, .6); b = m.noise(14, 10, .72, .2); c = m.noise(70, 6, .7)
    col = m.ramp(b, (.30, (.014, .010, .008)), (.46, (.048, .024, .014)), (.60, (.105, .048, .024)), (.78, (.20, .115, .062)))
    erde = m.ramp(m.math('MULTIPLY', a, m.ramp(c, (.2, .75), (.8, 1.1))), (.43, 0.), (.55, 1.))
    m.set('Base Color', m.mix(erde, col, (.050, .036, .024)))
    m.set('Metallic', .08); m.set('Roughness', m.ramp(b, (.3, .72), (.7, .95)))
    h = m.math('ADD', m.math('MULTIPLY', b, 1.), m.math('MULTIPLY', c, .35))
    m.set('Normal', m.bump(erde, .7, .02, m.bump(h, .9, .035)))
    # Durchrostung: kleine Loecher
    loch = m.ramp(m.math('MULTIPLY', m.noise(2.4, 9, .62, .5), m.ramp(b, (.25, .86), (.75, 1.12))), (.690, 1.), (.694, 0.))
    m.set('Alpha', loch)
    return m.m


def stahl(name='Blank'):
    m = N(name)
    a = m.noise(3, 10, .65, .4); f = m.noise(45, 6, .7)
    m.set('Base Color', m.ramp(a, (.3, (.17, .175, .185)), (.7, (.42, .43, .45)))); m.set('Metallic', 1.)
    m.set('Roughness', m.ramp(a, (.3, .42), (.7, .24)))
    m.set('Normal', m.bump(f, .06, .006, m.bump(m.noise(6, 2), .10, .03)))
    return m.m


def gips(name='Gips', farbe=(.62, .63, .64)):
    m = N(name); f = m.noise(28, 8, .6)
    m.set('Base Color', m.mix(m.ramp(m.noise(3, 6), (.35, 0.), (.7, 1.)), tuple(c * .82 for c in farbe), farbe))
    m.set('Roughness', .82); m.set('Normal', m.bump(f, .10, .01)); return m.m


def matt(name, farbe, rough=.8, bump=.3, sc=18, dist=.03):
    m = N(name); f = m.noise(sc, 10, .65)
    m.set('Base Color', m.mix(m.ramp(f, (.32, 0.), (.7, 1.)), tuple(c * .45 for c in farbe), farbe))
    m.set('Roughness', rough); m.set('Normal', m.bump(f, bump, dist)); return m.m


# ---------- Buehne ----------
def area(loc, ziel, size, watt, col=(1, 1, 1), spread=180, sy=None):
    d = bpy.data.lights.new('A', 'AREA'); d.energy = watt; d.size = size; d.color = col; d.spread = math.radians(spread)
    if sy: d.shape = 'RECTANGLE'; d.size_y = sy
    o = bpy.data.objects.new('A', d); bpy.context.collection.objects.link(o); o.location = loc; zielen(o, ziel); return o


def spot(loc, ziel, watt, winkel, blend=.4, r=.05, col=(1, 1, 1)):
    d = bpy.data.lights.new('S', 'SPOT'); d.energy = watt; d.spot_size = math.radians(winkel); d.spot_blend = blend
    d.shadow_soft_size = r; d.color = col
    o = bpy.data.objects.new('S', d); bpy.context.collection.objects.link(o); o.location = loc; zielen(o, ziel); return o


def zielen(o, z):
    from mathutils import Vector
    o.rotation_euler = (Vector(z) - Vector(o.location)).to_track_quat('-Z', 'Y').to_euler()


def kamera(loc, ziel, mm, fokus=None, f=2.8, roll=0):
    c = bpy.data.cameras.new('K'); c.lens = mm; o = bpy.data.objects.new('K', c)
    bpy.context.collection.objects.link(o); o.location = loc; zielen(o, ziel)
    if roll: o.rotation_euler.rotate_axis('Z', math.radians(roll))
    if fokus:
        from mathutils import Vector
        c.dof.use_dof = True; c.dof.focus_distance = (Vector(fokus) - Vector(loc)).length; c.dof.aperture_fstop = f / 10
    bpy.context.scene.camera = o; return o


def welt(col, st=1.):
    w = bpy.data.worlds.new('W'); bpy.context.scene.world = w; w.use_nodes = True
    b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (*col, 1); b.inputs[1].default_value = st; return w


def himmel(unten, oben, st):
    w = welt(oben, st); t = w.node_tree; b = t.nodes['Background']
    g = t.nodes.new('ShaderNodeTexCoord'); s = t.nodes.new('ShaderNodeSeparateXYZ'); r = t.nodes.new('ShaderNodeValToRGB')
    t.links.new(g.outputs['Generated'], s.inputs[0]); t.links.new(s.outputs[2], r.inputs[0]); t.links.new(r.outputs[0], b.inputs[0])
    e = r.color_ramp.elements; e[0].position = .0; e[0].color = (*unten, 1); e[1].position = .55; e[1].color = (*oben, 1)


def nebel(loc, scale, dichte, col=(.8, .85, .9), aniso=.4):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.scale = scale
    m = bpy.data.materials.new('Nebel'); m.use_nodes = True; t = m.node_tree; t.nodes.clear()
    u = t.nodes.new('ShaderNodeOutputMaterial'); v = t.nodes.new('ShaderNodeVolumeScatter')
    v.inputs['Color'].default_value = (*col, 1); v.inputs['Density'].default_value = dichte; v.inputs['Anisotropy'].default_value = aniso
    t.links.new(v.outputs[0], u.inputs['Volume']); o.data.materials.append(m); return o


def render(pfad, w=960, h=540, spp=48, exposure=0., look='AgX - Medium High Contrast'):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = spp
    s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .02
    s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'
    s.cycles.max_bounces = 6; s.cycles.volume_bounces = 0; s.cycles.transparent_max_bounces = 12; s.cycles.sample_clamp_indirect = 4
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    s.view_settings.view_transform = 'AgX'
    try: s.view_settings.look = look
    except Exception as e: print('look', e)
    s.view_settings.exposure = exposure
    s.render.image_settings.file_format = 'PNG'; s.render.filepath = pfad
    s.render.threads_mode = 'AUTO'
    import time; t = time.time(); bpy.ops.render.render(write_still=True); print('RENDER', pfad, round(time.time() - t, 1), 's', flush=True)
