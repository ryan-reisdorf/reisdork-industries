"""Render the customer story films (media/story-*.mp4). Every person, company and voice is synthetic.
Needs bpy, scikit-image, soundfile and numpy, plus voice lines from tools/voice_stories.py.
  python3 tools/render_stories.py a 1 --still 0.5 out.png    # film a, shot 1, one frame at 50 %
  python3 tools/render_stories.py a 1 outdir                 # every frame of that shot
"""
import sys, math, os
import numpy as np
import bpy
from mathutils import Vector
from skimage.measure import marching_cubes

FPS = 24
VOICE = os.environ.get('VOICE', '/tmp/kok')
V = Vector


# ---------- signed distance sculpting ----------
def ell(p, c, r):
    q = (p - np.array(c)) / np.array(r)
    k0 = np.linalg.norm(q, axis=-1)
    k1 = np.linalg.norm(q / np.array(r), axis=-1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)

def cap(p, a, b, ra, rb=None):
    a, b = np.array(a, float), np.array(b, float)
    rb = ra if rb is None else rb
    t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
    return np.linalg.norm(p - a - t[..., None] * (b - a), axis=-1) - (ra + (rb - ra) * t)

def su(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)

def ss(a, b, k):
    return -su(-a, b, k)

def grid(lo, hi, n):
    ax = [np.arange(l, h, n) for l, h in zip(lo, hi)]
    return np.stack(np.meshgrid(*ax, indexing='ij'), -1).astype(np.float32)

def mesh(name, f, lo, hi, step, mat):
    p = grid(lo, hi, step)
    v, t, _, _ = marching_cubes(f(p), 0, spacing=(step,) * 3)
    me = bpy.data.meshes.new(name)
    me.from_pydata((v + np.array(lo)).tolist(), [], t[:, ::-1].tolist())
    me.shade_smooth()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    me.materials.append(mat)
    return o


# ---------- materials ----------
def mat(name, col, rough=.5, metal=0., sheen=0., bump=None, coat=0., emit=0., sss=0.):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (col, col, col, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Sheen Weight'].default_value = sheen
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Subsurface Weight'].default_value = sss
    b.inputs['Subsurface Scale'].default_value = .01
    if emit:
        b.inputs['Emission Color'].default_value = (1, 1, 1, 1)
        b.inputs['Emission Strength'].default_value = emit
    if bump:
        kind, scale, strength = bump
        tc = n.new('ShaderNodeTexCoord')
        bp = n.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = strength
        bp.inputs['Distance'].default_value = .004
        if kind == 'noise':
            t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = 6
        else:
            t = n.new('ShaderNodeTexWave'); t.inputs['Scale'].default_value = scale
            t.bands_direction = kind
        l.new(tc.outputs['Object'], t.inputs['Vector'])
        l.new(t.outputs[0], bp.inputs['Height'])
        l.new(bp.outputs[0], b.inputs['Normal'])
    return m


# ---------- the speakers ----------
def figure(kind, line=None, turn=0.):
    """A plaster portrait, face toward -Y, head centre at the origin of its root empty."""
    skin = mat('skin', {'a': .4, 'b': .33, 'c': .5}[kind], .48, sss=.12, bump=('noise', 260, .05))
    hairm = mat('hair', {'a': .05, 'b': .03, 'c': .55}[kind], .42, sheen=.2)
    wide = {'a': .93, 'b': 1.04, 'c': 1.06}[kind]

    def head(p):
        q = p.copy(); q[..., 0] = np.abs(q[..., 0]) / wide
        d = ell(q, (0, .014, .03), (.074, .096, .088))
        d = su(d, ell(q, (0, -.026, -.045), (.057, .066, .08)), .035)
        d = su(d, ell(q, (0, -.072, -.104), (.024 * wide, .02, .018)), .03)          # chin
        d = su(d, cap(q, (.03, -.066, -.028), (.052, -.04, -.03), .018), .025)        # cheekbone
        d = su(d, cap(q, (0, -.086, .019), (.045, -.07, .016), .0085, .006), .016)  # brow
        d = ss(d, ell(q, (.031, -.107, -.006), (.018, .02, .013)), .014)              # socket
        d = su(d, ell(q, (.031, -.077, -.006), (.0155, .0135, .0115)), .004)          # closed lid
        d = ss(d, cap(q, (.017, -.0925, -.0115), (.045, -.0835, -.0105), .0014), .003)  # lash line
        nose = su(cap(q, (0, -.092, .01), (0, -.113, -.036), .0065, .0095), ell(q, (.009, -.101, -.04), (.0075, .009, .0065)), .008)
        d = su(d, nose, .010)
        d = ss(d, ell(q, (.0065, -.107, -.0485), (.003, .004, .003)), .003)
        q = q.copy(); q[..., 1] -= 11 * q[..., 0] ** 2 * (q[..., 0] < .03) * (q[..., 2] < -.055)    # lips follow the curve of the face
        d = su(d, ell(q, (.006, -.0885, -.0675), (.017, .0085, .0055)), .007)          # upper lip
        d = su(d, ell(q, (0, -.087, -.0785), (.016, .0085, .0065)), .007)            # lower lip
        d = ss(d, ell(q, (0, -.082, -.0728), (.0195, .024, .0019)), .0012)
        q = p.copy(); q[..., 0] = np.abs(q[..., 0]) / wide     # mouth line
        ear = ss(ell(q, (.076, .012, -.012), (.011, .02, .031)), ell(q, (.088, .007, -.008), (.009, .012, .02)), .006)
        d = su(d, ear, .006)
        return su(d, cap(p, (0, .026, -.08), (0, .046, -.26 if kind == 'a' else -.2), .05 * wide, (.056 if kind == 'a' else .046) * wide), .03)

    def hair(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        base = ell(p, (0, .018, .034), (.083 * wide, .104, .094))
        if kind == 'a':       # centre-parted, gathered low
            g = .0016 * np.sin(np.arctan2(z - .05, np.abs(x) + .02) * 34 + y * 60)
            d = base + g
            face = ell(p, (0, -.105, -.035), (.066, .072, .088))
            d = ss(d, face, .012)
            d = np.maximum(d, -(z + .055 - .5 * np.maximum(0, y)))
            bun = ell(p, (0, .125, -.02), (.036, .03, .034)) + .0014 * np.sin(np.arctan2(z + .02, x) * 3 + np.hypot(x, z + .02) * 520)
            return su(d, bun, .012)
        if kind == 'b':       # close crop
            d = ell(p, (0, .018, .034), (.079 * wide, .1, .091)) + .0007 * np.sin(x * 900) * np.sin(y * 800) * np.sin(z * 850)
            d = ss(d, ell(p, (0, -.118, -.03), (.074, .075, .098)), .006)
            return np.maximum(d, -(z + .03 - .15 * np.maximum(0, y)))
        # captain: beard
        a = np.arctan2(x, -y)
        d = su(ell(p, (0, -.03, -.074), (.067 * wide, .068, .066)), ell(p, (0, -.07, -.118), (.04, .034, .036)), .03)
        d = d + .0018 * np.sin(a * 46 + z * 90 + 2 * np.sin(z * 130))
        d = np.maximum(d, z + .045 - .35 * np.maximum(0, np.abs(x) - .03) - .2 * np.maximum(0, y + .06))
        d = ss(d, ell(p, (0, -.112, -.0735), (.02, .03, .0085)), .005)
        d = np.maximum(d, y - .02)
        tache = cap(np.stack([np.abs(x), y, z], -1), (.004, -.103, -.058), (.03, -.084, -.072), .0075, .005) + .0008 * np.sin(x * 900)
        return su(d, tache, .004)

    root = bpy.data.objects.new('head', None)
    bpy.context.collection.objects.link(root)
    h = mesh('skin', head, (-.1, -.135, -.25), (.1, .13, .14), .0019, skin)
    hr = mesh('hair', hair, (-.11, -.14, -.18), (.11, .17, .15), .0019, hairm)
    parts = [h, hr]
    if kind == 'b':           # wire glasses
        gm = mat('wire', .02, .25, 1)
        for s in (-1, 1):
            bpy.ops.mesh.primitive_torus_add(location=(s * .033, -.108, -.006), rotation=(math.pi / 2, 0, s * .12), major_radius=.0225, minor_radius=.0011, major_segments=64)
            parts.append(bpy.context.object)
            parts.append(rod((s * .055, -.104, -.002), (s * .083, .01, .0), .0011, gm))
        parts.append(rod((-.011, -.109, -.003), (.011, -.109, -.003), .0011, gm))
        for o in parts[2:]:
            if not o.data.materials: o.data.materials.append(gm)
            o.data.shade_smooth()
    if kind == 'c':           # knit cap
        def cap_(p):
            x, y, z = p[..., 0], p[..., 1], p[..., 2]
            a = np.arctan2(x, y)
            rib = .0016 * np.abs(np.sin(a * 34))
            zz = z - .22 * y
            crown = np.maximum(ell(p, (0, .02, .05), (.088, .112, .105)) - rib, .035 - zz)
            cuff = np.maximum(np.abs(ell(p, (0, .018, .035), (.0905, .1145, .15))) - .0052 - rib, np.abs(zz - .043) - .021)
            return su(crown, cuff, .005)
        parts.append(mesh('cap', cap_, (-.12, -.13, -.03), (.12, .17, .18), .0019, mat('knit', .035, .95, sheen=.6, bump=('noise', 500, .5))))
    for o in parts:
        o.parent = root

    # clothing stays still while the head moves
    dark = {'a': .025, 'b': .16, 'c': .045}[kind]
    cloth = mat('cloth', dark, .9, sheen=.35, bump=('noise', 420, .35))

    def body(p):
        q = p.copy(); q[..., 0] = np.abs(q[..., 0])
        w = {'a': .9, 'b': 1.05, 'c': 1.12}[kind]
        d = cap(q, (0, .055, -.275), (.15 * w, .055, -.325), .068, .062)
        d = su(d, ell(q, (0, .045, -.5), (.185 * w, .115, .27)), .07)
        d = su(d, cap(q, (.17 * w, .055, -.335), (.235 * w, .03, -.62), .058, .048), .03)
        fold = .0022 * np.sin(p[..., 2] * 75 + p[..., 0] * 38 + 2.2 * np.sin(p[..., 0] * 21))
        d = d + fold * np.clip((-p[..., 2] - .33) * 6, 0, 1)
        r = np.hypot(p[..., 0], p[..., 1] - .043)
        if kind == 'c':       # thick roll neck
            a = np.arctan2(p[..., 0], p[..., 1] - .043)
            col = np.hypot(np.maximum(np.abs(r - .068) - .004, 0), np.maximum(np.abs(p[..., 2] + .185) - .024, 0)) - .0105 - .0012 * np.sin(a * 52)
            return su(d, col, .012)
        if kind == 'a':       # fine roll neck
            col = np.hypot(np.maximum(np.abs(r - .055) - .002, 0), np.maximum(np.abs(p[..., 2] + .185) - .03, 0)) - .005
            return su(d, col, .02)
        col = np.hypot(np.maximum(np.abs(r - .063) - .0005, 0), np.maximum(np.abs(p[..., 2] + .212 + .25 * (p[..., 1] - .04)) - .018, 0)) - .0035   # work-shirt collar
        d = su(d, col, .022)
        return ss(d, cap(p, (0, -.09, -.24), (0, -.1, -.7), .0016), .003)
    torso = mesh('torso', body, (-.36, -.12, -.72), (.36, .21, -.14), .0036, cloth)
    if kind == 'a':           # open jacket over the roll neck
        def jacket(p):
            x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]
            q = np.stack([x, y, z], -1)
            d = cap(q, (0, .055, -.285), (.142, .055, -.325), .077, .07)
            d = su(d, ell(q, (0, .045, -.5), (.178, .124, .28)), .06)
            d = su(d, cap(q, (.16, .055, -.335), (.225, .03, -.62), .063, .054), .02)
            lap = np.where(y < .02, .012 + .30 * np.clip(z + .56, 0, 1), 0)
            d = np.maximum(d, (lap - x) * .9)
            r = np.hypot(x, y - .05)
            d = ss(d, np.maximum(r - .07, -.31 - z), .006)
            leaf = np.maximum(np.maximum(d - .005, x - lap - .042 * np.clip((z + .56) * 5, 0, 1)), np.maximum(y - .02, -.55 - z))
            return np.minimum(d, leaf)
        j = mesh('jacket', jacket, (-.36, -.14, -.72), (.36, .23, -.19), .0032, mat('wool', .17, .92, sheen=.4, bump=('noise', 380, .4)))
        torso = [torso, j]
    # lip sync: the jaw follows the loudness of the voice line
    for o, wgt in ((h, 1), (hr, 1 if kind == 'c' else 0)):
        if not wgt: continue
        o.shape_key_add(name='Basis')
        k = o.shape_key_add(name='open')
        n = len(o.data.vertices)
        co = np.empty(n * 3, np.float32); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        front = np.clip((-.02 - co[:, 1]) / .05, 0, 1)
        low = np.clip((-.0724 - co[:, 2]) / .0008, 0, 1) * np.clip((co[:, 2] + .165) / .045, 0, 1)
        corner = np.sqrt(np.clip(1 - (co[:, 0] / .0215) ** 2, 0, 1))
        amt = front * low * np.maximum(corner, np.clip((-.08 - co[:, 2]) / .02, 0, 1) * .8)
        co[:, 2] -= .0095 * amt; co[:, 1] += .003 * amt
        k.data.foreach_set('co', co.ravel())
        if line is not None:
            for f, val in enumerate(line):
                k.value = float(val); k.keyframe_insert('value', frame=f)
    # small, unhurried head movement
    N = 200
    for f in range(0, N, 4):
        t = f / FPS
        e = 0 if line is None else float(np.mean(line[max(0, f - 5):f + 6])) if f < len(line) else 0
        root.rotation_euler = (.03 * math.sin(t * 1.3 + 1) + .05 * e, .018 * math.sin(t * .9), turn * .18 + .045 * math.sin(t * .8 + .5))
        root.location = (.003 * math.sin(t * .7), -.004 * e, .002 * math.sin(t * 1.6))
        root.keyframe_insert('rotation_euler', frame=f); root.keyframe_insert('location', frame=f)
    return root


def envelope(name, lead=8):
    import soundfile as sf
    x, sr = sf.read(f'{VOICE}/{name}.wav')
    n = int(sr / FPS)
    e = np.array([np.sqrt(np.mean(x[i:i + n] ** 2)) for i in range(0, len(x), n)])
    e = np.clip(e / np.percentile(e, 92), 0, 1)
    e = np.convolve(np.pad(e, 1), [.2, .6, .2], 'valid')
    return np.concatenate([np.zeros(lead), e, np.zeros(60)])


# ---------- set building ----------
def rod(a, b, r, m):
    a, b = V(a), V(b)
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=(b - a).length, location=(a + b) / 2, vertices=24)
    o = bpy.context.object
    o.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler()
    o.data.materials.append(m); o.data.shade_smooth()
    return o

_cubes = {}
def box(c, s, m, bev=.0, rz=0.):
    """A box; plain ones share one mesh per material to keep big sets fast."""
    key = m.name if not bev else None
    me = _cubes.get(key)
    if me is None:
        me = bpy.data.meshes.new('box')
        k = [(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]
        if bev: k = [tuple(v * d for v, d in zip(p, s)) for p in k]
        me.from_pydata(k, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
        me.materials.append(m)
        if key: _cubes[key] = me
    o = bpy.data.objects.new('box', me); bpy.context.collection.objects.link(o)
    o.location = c; o.rotation_euler[2] = rz
    if bev:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 3
        me.shade_smooth()
    else:
        o.scale = s
    return o

def area(loc, to, size, power, sy=None):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = power; l.size = size
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = bpy.data.objects.new('a', l); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (V(to) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o

def sun(rot, power, ang=.01):
    l = bpy.data.lights.new('s', 'SUN'); l.energy = power; l.angle = ang
    o = bpy.data.objects.new('s', l); bpy.context.collection.objects.link(o)
    o.rotation_euler = rot
    return o

def sky(v, top=None):
    w = bpy.context.scene.world or bpy.data.worlds.new('w')
    bpy.context.scene.world = w; w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    bg = n['Background']; bg.inputs[0].default_value = (v, v, v, 1)
    if top is not None:       # overcast gradient
        tc = n.new('ShaderNodeTexCoord'); sp = n.new('ShaderNodeSeparateXYZ'); r = n.new('ShaderNodeValToRGB')
        r.color_ramp.elements[0].color = (v, v, v, 1); r.color_ramp.elements[1].color = (top, top, top, 1)
        r.color_ramp.elements[1].position = .45
        l.new(tc.outputs['Generated'], sp.inputs[0]); l.new(sp.outputs[2], r.inputs[0]); l.new(r.outputs[0], bg.inputs[0])

def camera(a, b, at, at2=None, lens=50, focus=None, f=2.0, n=100):
    c = bpy.data.cameras.new('c'); c.lens = lens
    o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o)
    for fr, p, q in ((0, a, at), (n, b, at2 or at)):
        o.location = p; o.rotation_euler = (V(q) - V(p)).to_track_quat('-Z', 'Y').to_euler()
        o.keyframe_insert('location', frame=fr); o.keyframe_insert('rotation_euler', frame=fr)
    linear(o)
    if focus:
        c.dof.use_dof = True; c.dof.focus_distance = (V(focus) - V(a)).length; c.dof.aperture_fstop = f
    bpy.context.scene.camera = o
    return o

def linear(o):
    for fc in curves(o):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'

def curves(o):
    act = o.animation_data.action
    if hasattr(act, 'fcurves'): return act.fcurves
    return [fc for l in act.layers for s in l.strips for bag in s.channelbags for fc in bag.fcurves]


# ---------- film a: the boardroom ----------
def boardroom():
    floor = mat('floor', .16, .28, coat=.2, bump=('noise', 6, .1))
    wall = mat('wall', .7, .9); walnut = mat('table', .035, .16, coat=.6)
    lea = mat('leather', .02, .42, bump=('noise', 160, .25)); chrome = mat('chrome', .7, .18, 1); fr = mat('frame', .02, .4)
    box((0, 0, -.05), (14, 9, .1), floor); box((0, 0, 3.15), (14, 9, .1), wall)
    box((-7, 0, 1.5), (.1, 9, 3.2), wall); box((7, 0, 1.5), (.1, 9, 3.2), wall); box((0, 4.5, 1.5), (14, .1, 3.2), wall)
    for i in range(8):                                                             # window wall
        box((-6.6 + i * 1.9, -4.4, 1.55), (.07, .14, 3.1), fr)
    box((0, -4.4, .1), (14, .14, .2), fr); box((0, -4.4, 2.95), (14, .14, .3), fr)
    box((0, 0, .73), (6.6, 1.5, .05), walnut, .02)
    for x in (-2.2, 2.2): box((x, 0, .36), (.7, .8, .7), fr, .02)
    for i in range(7):
        for s in (-1, 1): chair(-2.7 + i * .9, s * 1.08, 0 if s > 0 else math.pi, lea, chrome)
    clock((2.6, 4.43, 2.05))
    for x in (-1.6, 0, 1.6): box((x, 0, 2.55), (1.1, .05, .05), mat('lamp', .9, emit=5), .01)

def chair(x, y, r, lea, chrome):
    c, s = math.cos(r), math.sin(r)
    def at(a, b, z): return (x + a * c - b * s, y + a * s + b * c, z)
    box(at(0, 0, .47), (.5, .5, .07), lea, .03, r)
    box(at(0, .25, .8), (.48, .06, .56), lea, .028, r)
    for a in (-.24, .24): rod(at(a, -.18, .66), at(a, .22, .66), .014, chrome)
    rod(at(0, 0, .06), at(0, 0, .45), .028, chrome)
    for k in range(5):
        t = k * math.tau / 5; rod(at(0, 0, .08), at(.28 * math.cos(t), .28 * math.sin(t), .04), .014, chrome)

def clock(p, run=None):
    x, y, z = p
    w, k = mat('dial', .85, .5), mat('hand', .01, .5)
    for r, d, m in ((.3, .06, k), (.28, .064, w)):
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=(x, y, z), rotation=(math.pi / 2, 0, 0), vertices=96)
        bpy.context.object.data.materials.append(m)
    for i in range(12):
        t = i * math.tau / 12
        o = box((x + .235 * math.sin(t), y - .036, z + .235 * math.cos(t)), (.012, .006, .05), k); o.rotation_euler = (0, t, 0)
    for ln, wd, a in ((.13, .02, .9), (.2, .013, 0)):
        o = box((x + ln / 2 * math.sin(a), y - .04, z + ln / 2 * math.cos(a)), (wd, .006, ln), k); o.rotation_euler = (0, a, 0)


# ---------- film b: the warehouse ----------
def warehouse(rows=6, folder=False):
    conc = mat('concrete', .33, .2, coat=.35, bump=('noise', 9, .12)); steel = mat('steel', .5, .35, .8)
    deck = mat('deck', .3, .5); wall = mat('wall', .35, .9); lamp = mat('strip', 1, emit=22)
    box((0, 20, -.05), (26, 60, .1), conc); box((0, 20, 8.2), (26, 60, .1), wall)
    for x in (-13, 13): box((x, 20, 4), (.1, 60, 8.4), wall)
    box((0, 50, 4), (26, .1, 8.4), wall)
    for x in ((-8.2, -5.4, -1.9 - .55, 1.9 + .55, 5.4, 8.2)[:rows]):
        for j in range(13):
            y = -2 + j * 2.8
            for dx in (-.55, .55): box((x + dx, y, 3), (.09, .09, 6), steel)
            if j < 12:
                for z in (.25, 1.7, 3.15, 4.6, 5.9):
                    for dx in (-.55, .55): box((x + dx, y + 1.4, z), (.05, 2.72, .13), steel)
                    box((x, y + 1.4, z + .07), (1.1, 2.72, .02), deck)
    for x in (0, -3.9, 3.9):
        for j in range(12): box((x, j * 3.6 - 1, 7.7), (.22, 2.4, .06), lamp)

def folder(p):
    m = mat('manila', .72, .7, bump=('noise', 90, .1)); pa = mat('paper', .95, .8)
    x, y, z = p
    box((x, y, z + .004), (.32, .24, .003), m, .001); box((x + .004, y - .003, z + .008), (.3, .22, .004), pa)
    box((x, y, z + .013), (.32, .235, .003), m, .001); box((x + .09, y + .127, z + .004), (.1, .025, .003), m, .001)


# ---------- film c: the sea ----------
def sea(size=220, choppy=1.1, scale=1., res=16, n=100):
    bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, 0))
    o = bpy.context.object
    m = o.modifiers.new('ocean', 'OCEAN')
    m.geometry_mode = 'GENERATE'; m.repeat_x = m.repeat_y = 4
    m.spatial_size = int(size / 4); m.resolution = res; m.viewport_resolution = res
    m.wave_scale = scale; m.choppiness = choppy; m.wind_velocity = 9; m.wave_alignment = .3; m.random_seed = 4
    for f, t in ((0, 2.), (n, 2. + n / FPS * .8)):
        m.time = t; m.keyframe_insert('time', frame=f)
    linear(o)
    o.data.materials.append(mat('water', .012, .06, bump=('noise', 1.6, .35)))
    o.data.shade_smooth()
    o.location = (-1.5 * m.spatial_size, -.5 * m.spatial_size, 0)                   # tiles grow from one corner; centre them
    return o

def ferry(p, rz, s=1.):
    w, k, g = mat('white', .8, .4), mat('hull', .02, .35), mat('glass', .01, .1)
    e = bpy.data.objects.new('ferry', None); bpy.context.collection.objects.link(e)
    import bmesh
    me = bpy.data.meshes.new('hull'); bm = bmesh.new(); rings = []
    for x, hw, top, bot in ((-20, 4.6, 4.2, -.5), (-12, 5, 4, -1), (6, 5, 4.1, -1), (14, 3.4, 4.8, -.6), (21, .25, 5.8, .3)):
        rings.append([bm.verts.new(c) for c in ((x, -hw, top), (x, -hw * .82, bot), (x, hw * .82, bot), (x, hw, top))])
    for a, b in zip(rings, rings[1:]):
        for i in range(4): bm.faces.new((a[i], b[i], b[(i + 1) % 4], a[(i + 1) % 4]))
    bm.faces.new(rings[0]); bm.normal_update(); bm.to_mesh(me); me.materials.append(k)
    h = bpy.data.objects.new('hull', me); bpy.context.collection.objects.link(h)
    ps = [h, box((-4, 0, 5.6), (26, 8.6, 3), w, .3), box((-3, 0, 8.3), (19, 7, 2.4), w, .3), box((5, 0, 10.5), (5, 8.4, 2), w, .25),
          box((5.4, 0, 10.7), (4.6, 8.5, .8), g), box((-4, 0, 5.8), (23, 8.7, .8), g), box((-3, 0, 8.5), (16, 7.1, .7), g),
          box((-9, 0, 11), (3.2, 2.6, 3.4), k, .3), rod((4, 0, 11), (4, 0, 16), .12, w)]
    for o in ps: o.parent = e
    e.location = p; e.rotation_euler[2] = rz; e.scale = (s,) * 3
    return e

def rail(y, z, m, x0=-6, x1=6):
    for h in (1.05, .75, .45): rod((x0, y, z + h), (x1, y, z + h), .03 if h > 1 else .014, m)
    for i in range(int((x1 - x0) / 1.4) + 1): rod((x0 + i * 1.4, y, z), (x0 + i * 1.4, y, z + 1.05), .022, m)


# ---------- shots ----------
def place(root, p, turn):
    """Move the speaker, head centre to p."""
    e = bpy.data.objects.new('who', None); bpy.context.collection.objects.link(e)
    for o in bpy.context.scene.objects:
        if o.name in ('head',) or o.name.startswith(('torso', 'jacket')):
            o.parent = e
            if o.name != 'head': o.location.z = .022
    e.location = p; e.rotation_euler[2] = turn * .82
    return e

def build(film, shot, n):
    line = envelope(f'{film}{shot - 1}') if shot in (1, 3) else None
    P = V((0, 0, 1.28))
    if film == 'a':
        if shot in (1, 3):
            boardroom(); sky(1.6); r = figure('a', line, turn=(T := -.42 if shot == 1 else .38))
            place(r, (0, -2.3, 1.28), T); H = V((0, -2.3, 1.28))
            area(H + V((-1.9, -1.1, .8)), H, 1.0, 15); area(H + V((1.6, 1.2, .9)), H, .7, 30)
            if shot == 1: camera(H + V((-.42, -1.75, .0)), H + V((-.34, -1.68, .0)), H + V((-.2, 0, -.075)), lens=58, focus=H + V((0, -.09, 0)), f=1.8, n=n)
            else: camera(H + V((.42, -1.2, .03)), H + V((.36, -1.16, .03)), H + V((.09, 0, -.03)), lens=72, focus=H + V((0, -.09, 0)), f=2, n=n)
        if shot == 2:
            boardroom(); sky(1.1); sun((math.radians(58), 0, math.radians(-24)), 6)
            camera((5.6, -1.5, 1.32), (4.9, -1.2, 1.28), (-1.5, .35, .95), lens=27, focus=(1, 0, .8), f=5.6, n=n)
        if shot == 4:                                                              # an afternoon in four seconds
            boardroom(); sky(.7); s = sun((math.radians(50), 0, math.radians(-46)), 9)
            s.keyframe_insert('rotation_euler', frame=0); s.rotation_euler = (math.radians(66), 0, math.radians(40)); s.keyframe_insert('rotation_euler', frame=n); linear(s)
            camera((-4.4, 0, 1.75), (-4.15, 0, 1.7), (1.5, 0, .7), lens=30, focus=(-1, 0, .75), f=8, n=n)
    if film == 'b':
        sky(.05)
        if shot in (1, 3):
            warehouse(); r = figure('b', line, turn=(T := .42 if shot == 1 else -.38))
            place(r, (0, 0, 1.62), T); H = V((0, 0, 1.62))
            area(H + V((1.9, -1.1, .9)), H, 1.0, 44); area(H + V((-1.4, 1.1, .8)), H, .6, 40)
            if shot == 1: camera(H + V((.42, -1.75, .0)), H + V((.34, -1.68, .0)), H + V((.2, 0, -.075)), lens=58, focus=H + V((0, -.1, 0)), f=1.8, n=n)
            else: camera(H + V((-.42, -1.2, .02)), H + V((-.36, -1.16, .02)), H + V((-.09, 0, -.03)), lens=72, focus=H + V((0, -.1, 0)), f=2, n=n)
        if shot == 2:
            warehouse(); camera((0, -1.5, 1.5), (0, 1.2, 1.7), (0, 30, 2.6), lens=24, n=n)
        if shot == 4:
            warehouse(); folder((-2.25, 7.5, 1.785))
            area((-.6, 6.3, 3.0), (-2.3, 7.5, 1.8), .5, 30)
            camera((-1.1, 6.75, 2.25), (-1.3, 6.9, 2.17), (-2.2, 7.6, 1.8), lens=36, focus=(-2.2, 7.4, 1.8), f=2.2, n=n)
    if film == 'c':
        white = mat('paint', .75, .35, bump=('noise', 40, .1)); teak = mat('teak', .22, .55, bump=('X', 6, .3))
        if shot in (1, 3):
            sky(.75, .42); sea(400, scale=1.5, n=n).location.z = -6
            r = figure('c', line, turn=(T := -.45 if shot == 1 else .4))
            place(r, (0, 0, 1.68), T); H = V((0, 0, 1.68)); rail(1.1, 0, white)
            box((0, 0, -.05), (12, 2.4, .1), teak)
            area(H + V((-1.8, -1.5, .9)), H, 1.4, 38)
            if shot == 1: camera(H + V((-.42, -1.75, .02)), H + V((-.34, -1.68, .02)), H + V((-.2, 0, -.06)), lens=58, focus=H + V((0, -.09, 0)), f=2.2, n=n)
            else: camera(H + V((.42, -1.2, .03)), H + V((.36, -1.16, .03)), H + V((.09, 0, -.02)), lens=72, focus=H + V((0, -.09, 0)), f=2.4, n=n)
        if shot == 2:                                                              # a phone, set down
            sky(.8, .4); sea(400, scale=1.6, n=n).location.z = -6
            rail(1.0, 0, white); box((0, .2, .72), (5, .5, .05), teak, .01); box((0, 0, -.05), (12, 2.4, .1), teak)
            box((.12, .16, .7505), (.074, .152, .009), mat('phone', .03, .22, .3, coat=.6), .004, .35)
            for i in range(2): rod((.12 - .034 + .0, .16 + .052 - i * .024, .7545), (.12 - .034, .16 + .052 - i * .024, .7565), .0075, mat('lens', .01, .08))
            area((-1.2, -1, 2), (.1, .2, .75), .8, 22)
            camera((-.22, -.38, .93), (-.16, -.38, .92), (.14, .3, .79), lens=40, focus=(.12, .14, .755), f=2.4, n=n)
        if shot == 4:
            sky(.85, .4); sea(1000, scale=1.7, n=n)
            f = ferry((-14, 190, -.5), math.pi + .22)
            f.keyframe_insert('location', frame=0); f.location.x = -34 + 2; f.keyframe_insert('location', frame=n); linear(f)
            sun((math.radians(64), 0, math.radians(150)), 1.6, .2).visible_glossy = False
            camera((0, 0, 9), (0, 2, 10), (0, 190, 22), lens=34, n=n)


def crop(s):
    """Limit the render to the speaker; tools/cut_stories.py lays it over a still plate."""
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update()
    pts = [world_to_camera_view(s, s.camera, o.matrix_world @ V(c)) for o in s.objects
           if o.name.startswith(('skin', 'hair', 'cap', 'torso', 'jacket')) for c in o.bound_box]
    r = s.render; r.use_border = True; r.use_crop_to_border = False
    r.border_min_x = max(0, min(p.x for p in pts) - .015); r.border_max_x = min(1, max(p.x for p in pts) + .015)
    r.border_min_y = 0; r.border_max_y = min(1, max(p.y for p in pts) + .03)


def main():
    film, shot = sys.argv[1], int(sys.argv[2])
    n = int(os.environ.get('N', 100)); part = os.environ.get('PART', '')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    build(film, shot, n)
    r = s.render
    r.engine = 'CYCLES'; s.cycles.device = 'CPU'
    s.cycles.samples = int(os.environ.get('SPP', 12)); s.cycles.use_denoising = True
    s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 5; s.cycles.diffuse_bounces = 3
    s.cycles.sample_clamp_indirect = 4; s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
    r.use_persistent_data = True; r.resolution_x, r.resolution_y = 1024, 576
    r.resolution_percentage = int(os.environ.get('PCT', 100)); r.fps = FPS
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - High Contrast'
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'BW'
    if shot in (1, 3): s.camera.animation_data_clear()                             # interviews are shot on a tripod
    person = [o for o in s.objects if o.name.startswith(('skin', 'hair', 'cap', 'torso', 'jacket'))]
    if part == 'fig':
        crop(s)
        if film == 'c':
            r.film_transparent = True; r.image_settings.color_mode = 'RGBA'
            for o in s.objects:
                if o.type == 'MESH' and o not in person: o.visible_camera = False
    if part == 'plate' and film == 'c':
        for o in person: o.hide_render = True
    if '--still' in sys.argv:
        s.frame_set(int(float(sys.argv[4]) * n)); r.filepath = os.path.abspath(sys.argv[5]); bpy.ops.render.render(write_still=True)
    else:
        s.frame_start, s.frame_end, s.frame_step = 0, n + 1, 2                    # every other frame; the cut interpolates
        r.filepath = os.path.abspath(sys.argv[3]) + '/'; bpy.ops.render.render(animation=True)


main()
