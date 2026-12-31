"""Scenes for the launch film and hero loop, modelled and lit in code (Blender Cycles).
Each scene function builds its set and returns (seconds, update(t)), t in seconds."""
import math, os, glob
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix, Euler

TAU = 2 * math.pi
TEX = os.environ.get('FILM_TEX', '/tmp/film/tex')
FONT = '/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf'
FPS = 24
S = None
moving = []


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * x * (x * (6 * x - 15) + 10)


def mix(a, b, x):
    return a + (b - a) * x


def vmix(a, b, x):
    return Vector(a).lerp(Vector(b), x)


# ---------- set-up ----------
def reset(w, h, spp):
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True)
    moving.clear()
    S = bpy.context.scene
    S.world = bpy.data.worlds.new('w')
    S.world.use_nodes = True
    r = S.render
    r.engine = 'CYCLES'
    r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = w, h, 100, FPS
    r.use_persistent_data = True
    r.use_motion_blur = True
    r.motion_blur_shutter = 0.5
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGB'
    r.image_settings.compression = 30
    c = S.cycles
    c.device = 'CPU'
    c.samples = spp
    c.use_adaptive_sampling = True
    c.adaptive_threshold = float(os.environ.get('ADAPT', .06))
    c.use_denoising = True
    c.denoising_quality = 'BALANCED'
    c.use_auto_tile = False
    c.use_light_tree = False
    S.world.cycles.sampling_method = 'NONE'
    c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = 6, 2, 5, 6
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 4
    S.view_settings.view_transform = 'AgX'
    S.view_settings.look = 'AgX - Medium High Contrast'
    studio(S.world.node_tree)


def studio(nt):
    """Black to the camera; reflections see a dim banded studio, so metal keeps its shape."""
    n, ln = nt.nodes, nt.links.new
    bg = n['Background']
    co, sep, ramp, path = (n.new('ShaderNode' + k) for k in ('TexCoord', 'SeparateXYZ', 'ValToRGB', 'LightPath'))
    el = ramp.color_ramp.elements
    el[0].position, el[1].position = 0.0, 1.0
    for x, v in ((.30, .004), (.47, .012), (.50, .055), (.56, .02), (.74, .05), (.80, .32), (.88, .32), (.93, .04)):
        el.new(x).color = (v, v, v, 1)
    el[0].color = el[-1].color = (.004, .004, .004, 1)
    ad = n.new('ShaderNodeMapRange')
    ad.inputs[1].default_value, ad.inputs[2].default_value = -1, 1
    ln(co.outputs['Generated'], sep.inputs[0])
    ln(sep.outputs[2], ad.inputs[0])
    ln(ad.outputs[0], ramp.inputs[0])
    ln(ramp.outputs[0], bg.inputs[0])
    ln(path.outputs['Is Glossy Ray'], bg.inputs[1])


def add(name, data):
    o = bpy.data.objects.new(name, data)
    S.collection.objects.link(o)
    return o


def empty(name='e', parent=None):
    o = add(name, None)
    o.parent = parent
    moving.append(o)
    return o


def camera(lens=50, fstop=None):
    c = add('cam', bpy.data.cameras.new('cam'))
    c.data.lens = lens
    c.data.clip_start = 0.01
    if fstop:
        c.data.dof.use_dof = True
        c.data.dof.aperture_fstop = fstop
    S.camera = c
    moving.append(c)
    return c


def look(cam, pos, at, roll=0, focus=None):
    pos, at = Vector(pos), Vector(at)
    q = (at - pos).to_track_quat('-Z', 'Y')
    cam.location = pos
    cam.rotation_mode = 'QUATERNION'
    cam.rotation_quaternion = q @ Euler((0, 0, roll)).to_quaternion()
    cam.data.dof.focus_distance = (Vector(focus if focus is not None else at) - pos).length


def light(pos, at, sx, sy, power, spread=180):
    d = bpy.data.lights.new('l', 'AREA')
    d.shape, d.size, d.size_y, d.energy = 'RECTANGLE', sx, sy, power
    d.spread = math.radians(spread)
    o = add('l', d)
    o.visible_camera = False
    aim(o, pos, at)
    moving.append(o)
    return o


def aim(o, pos, at):
    o.location = pos
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = (Vector(at) - Vector(pos)).to_track_quat('-Z', 'Y')


# ---------- materials ----------
def pbr(col, rough, metal=0.0, coat=0.0, spec=0.5):
    m = bpy.data.materials.new('m')
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (col, col, col, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = 0.03
    b.inputs['Specular IOR Level'].default_value = spec
    return m


def glow(col, strength):
    m = bpy.data.materials.new('g')
    m.use_nodes = True
    n = m.node_tree.nodes
    n.clear()
    e = n.new('ShaderNodeEmission')
    e.inputs[0].default_value = (col, col, col, 1)
    e.inputs[1].default_value = strength
    m.node_tree.links.new(e.outputs[0], n.new('ShaderNodeOutputMaterial').inputs[0])
    m['e'] = e.name
    return m


def strength(m, v):
    m.node_tree.nodes[m['e']].inputs[1].default_value = v


class Screen:
    """Glass-fronted display playing a captured interface."""
    def __init__(self, name, power=1.6):
        self.files = sorted(glob.glob(f'{TEX}/{name}_*.png'))
        self.img = bpy.data.images.load(self.files[0])
        m = self.mat = bpy.data.materials.new('screen')
        m.use_nodes = True
        nt, b = m.node_tree, m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (0, 0, 0, 1)
        b.inputs['Roughness'].default_value = 0.06
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = self.img
        t.extension = 'EXTEND'
        g = nt.nodes.new('ShaderNodeGamma')
        g.inputs[1].default_value = 2.1
        nt.links.new(t.outputs[0], g.inputs[0])
        nt.links.new(g.outputs[0], b.inputs['Emission Color'])
        self.p = b.inputs['Emission Strength']
        self.p.default_value = power
        self.power = power

    def show(self, x, on=1.0):
        """x: 0..1 through the capture."""
        f = self.files[int(round(x * (len(self.files)))) % len(self.files)]
        if self.img.filepath != f:
            self.img.filepath = f
            self.img.reload()
        self.p.default_value = self.power * on


# ---------- geometry ----------
def outline(w, h, r, n=14):
    pts = []
    for cx, cy, a0 in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def panel(w, h, r, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    me = bpy.data.meshes.new('p')
    pts = outline(w, h, r)
    me.from_pydata([(x, y, 0) for x, y in pts], [], [range(len(pts))])
    uv = me.uv_layers.new()
    for l in me.loops:
        x, y = pts[l.vertex_index]
        uv.data[l.index].uv = (x / w + .5, y / h + .5)
    me.materials.append(mat)
    o = add('p', me)
    o.parent, o.location, o.rotation_euler = parent, loc, rot
    return o


def slab(w, h, t, r, mat, bevel=0.01, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Rounded plate in XY, thickness t centred on z=0."""
    pts = outline(w, h, r)
    n = len(pts)
    v = [(x, y, -t/2) for x, y in pts] + [(x, y, t/2) for x, y in pts]
    f = [list(range(n))[::-1], list(range(n, 2*n))] + [(i, (i+1) % n, (i+1) % n + n, i+n) for i in range(n)]
    me = bpy.data.meshes.new('s')
    me.from_pydata(v, [], f)
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    o = add('s', me)
    b = o.modifiers.new('b', 'BEVEL')
    b.width, b.segments, b.harden_normals = bevel, 4, True
    b.limit_method, b.angle_limit = 'ANGLE', math.radians(40)
    o.parent, o.location, o.rotation_euler = parent, loc, rot
    return o


def torus(R, r, mat, parent=None, flat=1.0, seg=256):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=seg, minor_segments=48)
    o = bpy.context.object
    o.scale[2] = flat
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    o.parent = parent
    moving.append(o)
    return o


def text(body, size, mat, parent, loc, depth=0.002, space=1.0):
    c = bpy.data.curves.new('t', 'FONT')
    c.body, c.size, c.extrude, c.space_character = body, size, depth, space
    c.font = bpy.data.fonts.load(FONT, check_existing=True)
    c.materials.append(mat)
    o = add('t', c)
    o.parent, o.location = parent, loc
    return o


def floor(rough=0.18, col=0.012, near=2.5, far=8.0):
    """Glossy ground that falls off to black, so there is no horizon line."""
    m = pbr(col, rough)
    n, ln = m.node_tree.nodes, m.node_tree.links.new
    co, ln3, rng, mx, blk = (n.new('ShaderNode' + k) for k in ('NewGeometry', 'VectorMath', 'MapRange', 'MixShader', 'Emission'))
    ln3.operation, rng.interpolation_type = 'LENGTH', 'SMOOTHSTEP'
    rng.inputs[1].default_value, rng.inputs[2].default_value = near, far
    blk.inputs[1].default_value = 0
    ln(co.outputs['Position'], ln3.inputs[0])
    ln(ln3.outputs['Value'], rng.inputs[0])
    ln(rng.outputs[0], mx.inputs[0])
    ln(n['Principled BSDF'].outputs[0], mx.inputs[1])
    ln(blk.outputs[0], mx.inputs[2])
    ln(mx.outputs[0], n['Material Output'].inputs[0])
    return panel(200, 200, 1, m)


# ---------- products ----------
def laptop():
    W, D = 3.2, 2.3
    root = empty('laptop')
    alu, key, dark = pbr(0.32, 0.28, 1), pbr(0.012, 0.42), pbr(0.004, 0.1, coat=1)
    slab(W, D, 0.10, 0.13, alu, 0.018, root, (0, 0, 0.05))
    slab(2.72, 1.06, 0.004, 0.04, pbr(0.02, 0.5), 0.001, root, (0, 0.38, 0.101))
    kw, y0 = 2.72 / 14, 0.81
    for row in range(5):
        x = -1.36
        widths = [[1]*13 + [1], [1.5]+[1]*12+[.5], [1.8]+[1]*10+[2.2], [2.3]+[1]*9+[2.7], [1, 1, 1, 1.3, 5.4, 1.3, 1, 1, 1]][row]
        for q in widths:
            slab(q*kw-0.03, 0.17, 0.018, 0.022, key, 0.005, root, (x + q*kw/2, y0 - row*0.205, 0.112))
            x += q*kw
    slab(1.25, 0.76, 0.003, 0.05, pbr(0.26, 0.22, 1), 0.001, root, (0, -0.66, 0.1005))
    hinge = empty('hinge', root)
    hinge.location = (0, D/2 - 0.02, 0.105)
    slab(W, D, 0.045, 0.13, alu, 0.014, hinge, (0, -D/2 + .02, 0.028))
    panel(W-0.03, D-0.03, 0.12, dark, hinge, (0, -D/2 + .02, 0.0045), (math.pi, 0, 0))
    scr = Screen('one', 2.4)
    panel(W-0.14, (W-0.14)/1709*1203, 0.03, scr.mat, hinge, (0, -D/2 + .02, 0.0035), (math.pi, 0, 0))
    ring = torus(0.16, 0.012, pbr(0.9, 0.05, 1), hinge, 0.4)
    ring.location = (0, -D/2 + .02, 0.051)
    return root, hinge, scr


def phone(shot='feed'):
    w, h = 0.76, 1.66
    root = empty('phone')
    slab(w, h, 0.082, 0.15, pbr(0.22, 0.18, 1), 0.022, root)
    slab(w-0.022, h-0.022, 0.084, 0.14, pbr(0.003, 0.05, coat=1), 0.012, root)
    for y, l in ((0.30, .10), (0.12, .10)):
        slab(0.02, l, 0.026, 0.009, pbr(0.25, 0.2, 1), 0.004, root, (-w/2, y, 0))
    slab(0.02, .17, 0.026, 0.009, pbr(0.25, 0.2, 1), 0.004, root, (w/2, .2, 0))
    scr = Screen(shot, 2.4)
    sw = w - 0.055
    panel(sw, sw*1440/630, 0.127, scr.mat, root, (0, 0, 0.0426))
    # back
    chrome = pbr(0.9, 0.05, 1)
    ring = torus(0.085, 0.007, chrome, root, 0.4)
    ring.location = (0, 0.05, -0.0425)
    for y in (0.62, 0.40):
        c = slab(0.17, 0.17, 0.03, 0.084, pbr(0.02, 0.05, coat=1), 0.006, root, (0.21, y, -0.052))
        t = torus(0.082, 0.006, chrome, root)
        t.location = (0.21, y, -0.064)
    return root, scr


def card():
    root = empty('card')
    slab(1.6, 1.01, 0.018, 0.07, pbr(0.014, 0.32, 0.6, coat=0.25), 0.005, root)
    ink = pbr(0.85, 0.16, 1)
    z = 0.0095
    r = torus(0.052, 0.0095, ink, root, 0.35, 96)
    r.location = (-0.63, 0.355, z)
    text('DORK', 0.125, ink, root, (-0.54, 0.312, z))
    chip = slab(0.2, 0.155, 0.006, 0.03, pbr(0.75, 0.22, 1), 0.002, root, (0.60, 0.355, z))
    g = pbr(0.05, 0.4, 1)
    for a, b, x, y in ((0.2, .004, 0, .027), (0.2, .004, 0, -.027), (.004, .155, -.035, 0), (.004, .155, .035, 0)):
        slab(a, b, 0.002, 0.001, g, 0.0003, root, (0.60 + x, 0.355 + y, z + 0.0032))
    text('PREMIUM MEMBER', 0.062, ink, root, (-0.69, -0.40, z), space=1.14)
    text('0000', 0.062, ink, root, (0.51, -0.40, z), space=1.14)
    back = empty('b', root)
    back.rotation_euler = (0, math.pi, 0)
    r = torus(0.17, 0.02, ink, back, 0.3)
    r.location = (0, 0, z)
    return root


# ---------- ferrofluid ----------
class Blob:
    def __init__(self, R=1.0, sub=7):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1)
        self.o = bpy.context.object
        me = self.me = self.o.data
        me.materials.append(pbr(0.55, 0.07, 1))
        me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
        v = np.empty(len(me.vertices)*3, np.float32)
        me.vertices.foreach_get('co', v)
        self.n = v.reshape(-1, 3)
        self.n /= np.linalg.norm(self.n, axis=1, keepdims=True)
        self.R = R
        k = np.arange(260) + .5
        ph, th = np.arccos(1 - 2*k/260), math.pi*(1+5**.5)*k
        self.d = np.stack([np.cos(th)*np.sin(ph), np.sin(th)*np.sin(ph), np.cos(ph)], 1).astype(np.float32)
        dots = self.n @ self.d.T
        self.near = np.argmax(dots, 1)
        s = np.sort(dots, 1)
        a1, a2 = np.arccos(np.clip(s[:, -1], -1, 1)), np.arccos(np.clip(s[:, -2], -1, 1))
        x = np.clip((a2 - a1) / (a2 + a1), 0, 1)      # 1 on a spike axis, 0 on a cell border
        self.spike = np.where(a1 < 1e-3, 1, x) ** 1.7

    def set(self, t, ferro):
        n = self.n
        w = 0
        for i, (ax, f, a) in enumerate((((1, .3, .2), 2.1, .10), ((-.3, 1, .4), 2.7, .08), ((.2, -.5, 1), 3.6, .05), ((.7, .7, -.4), 5.2, .025))):
            w = w + a * np.sin(f * (n @ np.array(ax, np.float32)) + t * (1.1 + .37*i) + i*1.9)
        mag = 0.5 + 0.5 * np.sin(1.6 * self.d[self.near][:, 2] + 1.3 * self.d[self.near][:, 0] + t * 1.5)
        amp = np.clip(ferro * 1.5 - 0.5 * mag, 0, 1)
        r = self.R * (1 + w * (1 - .75*ferro) + self.spike * amp * 0.46 - .1*ferro)
        self.me.vertices.foreach_set('co', (n * r[:, None]).astype(np.float32).ravel())
        self.me.update()


# ---------- film scenes ----------
def ring():
    """Macro on the mark: light runs round a chrome ring, then the full ring resolves."""
    root = empty()
    root.rotation_euler = (math.pi/2, 0, 0)
    torus(1.0, 0.155, pbr(0.9, 0.045, 1), root, 1.0, 512)
    cam = camera(60, 2.8)
    key = light((0, -3, 3), (0, 0, 0), 0.35, 5, 260)
    rim = light((0, 2.5, 2.8), (0, 0, 0), 5, 0.4, 200)
    T = 6.0

    def up(t):
        e = ease(t / T)
        a = mix(2.6, 0.9, ease(t / (T*1.05)))
        p = Vector((math.cos(a), 0, math.sin(a)))
        c0 = p + Vector((0.55, -1.35, 0.2))
        look(cam, vmix(c0, (0, -10.4, 0), ease((t-1.2)/(T-1.2))), vmix(p, (0, 0, 0), ease((t-1.0)/(T-1.6))), mix(.35, 0, e), focus=vmix(p*1.0+Vector((0, -.12, 0)), (0, -.15, 0), e))
        b = -1.9 + t * 0.95
        aim(key, (3.2*math.sin(b), -2.6, 3.2*math.cos(b)), (0, 0, 0))
        key.data.energy = 260 * ease(t / 1.4)
        aim(rim, (-3*math.sin(b*.7), 2.4, 3*math.cos(b*.7)), (0, 0, 0))
        rim.data.energy = 220 * ease((t-.6) / 2)
    return T, up


def one():
    """Laptop opens; the workspace comes up."""
    root, hinge, scr = laptop()
    floor(0.22)
    cam = camera(52, 3.2)
    top = light((0, 3.2, 3.6), (0, .4, 0), 5, 0.7, 170)
    side = light((-4, -.5, 1.6), (0, 0, .3), 0.35, 3, 55)
    T = 7.0

    def up(t):
        o = ease((t - .5) / 2.4)
        hinge.rotation_euler = (-math.radians(mix(1.5, 108, o)), 0, 0)
        on = ease((t - 1.5) / 1.1)
        scr.show(mix(0, .999, max(0, t-1.5) / (T-1.5)), on)
        e = ease(t / (T * .72))
        look(cam, vmix((-3.9, -4.9, .75), (-1.1, -9.9, 1.7), e), vmix((-.2, .3, .45), (-.95, .55, 1.08), e), focus=vmix((0, -1.1, .2), (0, 1.2, 1.1), ease((t-.8)/2.2)))
        top.data.energy = 170 * ease(t / 1.0)
        root.rotation_euler = (0, 0, mix(.10, -.03, e))
    return T, up


def ai():
    """Nested rings turning about a lit core."""
    chrome = pbr(0.9, 0.05, 1)
    rs = [torus(R, r, chrome, None, 1, 320) for R, r in ((1.30, .022), (1.08, .03), (.86, .022), (.66, .034))]
    g = pbr(1, .32)
    b = g.node_tree.nodes['Principled BSDF']
    b.inputs['Transmission Weight'].default_value = 1
    b.inputs['IOR'].default_value = 1.18
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=.40)
    bpy.ops.object.shade_smooth()
    bpy.context.object.data.materials.append(g)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=.19)
    bpy.ops.object.shade_smooth()
    core = bpy.context.object
    cm = glow(1, 6)
    core.data.materials.append(cm)
    moving.append(core)
    cam = camera(60, 1.8)
    light((-3, -2, 3.2), (0, 0, 0), 2.5, .4, 110)
    light((3.2, 1.5, -.4), (0, 0, 0), .3, 4, 120)
    T = 5.5

    def up(t):
        k = t + 1.5
        for i, o in enumerate(rs):
            o.rotation_euler = (1.25 + k*(.55, -.42, .7, -.5)[i], k*(.3, .5, -.38, .62)[i] + i*.6, 0)
        p = .5 + .5*math.sin(k*2.2)
        strength(cm, (4 + 5*p) * ease(t/1.6))
        core.scale = (mix(.9, 1.1, p),)*3
        a = mix(-.35, .25, t/T)
        look(cam, (6.6*math.sin(a) - .4, -6.6*math.cos(a)*mix(1.0, 1.1, t/T), mix(.9, .2, t/T)), (-1.05, 0, 0), focus=(0, -.35, 0))
    return T, up


def cloud():
    """An aisle of identical storage towers."""
    m = pbr(0.02, 0.34, 0.4)
    led = glow(1, 5)
    floor(0.12, near=20, far=45)
    for i in range(26):
        for s in (-1, 1):
            y = i * 1.35
            slab(.9, 1.15, 3.6, .04, m, .015, None, (s*1.55, y, 1.8))
            x = s*(1.55-.452)
            # one status line per tower, facing the aisle
            slab(.004, .02, 2.9, .0015, led, .0004, None, (x, y - .42, 1.85))
    cam = camera(30, 4)
    for y in (3, 13, 24):
        light((0, y, 5.2), (0, y, 0), .5, 7, 230)
    T = 5.5

    def up(t):
        y = mix(-1.8, 6.2, t/T + .06*math.sin(TAU*t/T))
        look(cam, (.12*math.sin(t*.5), y, mix(.55, 1.55, ease(t/T))), (0, y + 8, mix(1.5, 1.6, ease(t/T))), mix(.0, .0, t), focus=(0, y+5, 1.5))
    return T, up


def feed():
    """Phone turns to face; the feed ends."""
    root, scr = phone()
    cam = camera(75, 2.8)
    light((-2.6, -1.2, 2.6), (0, 0, 0), .5, 3.5, 90)
    light((2.4, 1.2, .6), (0, 0, 0), .25, 4, 110)
    light((0, 2.5, 2.2), (0, 0, 0), 3, .3, 80)
    T = 6.5

    def up(t):
        e = ease(t / 3.0)
        root.rotation_euler = Euler((math.pi/2 + mix(.12, -.04, e), 0, mix(3.7, .38, e) - .55*ease((t-2)/5)), 'XYZ')
        root.location = (0.62, 0, .015*math.sin(t*1.2))
        scr.show(min(.999, max(0, t - .8) / (T - 1.5)))
        look(cam, vmix((-.5, -5.6, .9), (-.1, -9.6, .06), ease(t/T*1.15)), vmix((.45, 0, .22), (-.35, 0, 0), ease(t/T*1.15)), focus=(.62, -.05, 0))
    return T, up


def premium():
    """The card turns under a moving strip light."""
    c = card()
    cam = camera(85, 2.8)
    key = light((0, -2, 3), (0, 0, 0), .7, 4, 420)
    light((0, -5, 3.4), (.4, 0, 0), 3, .8, 260)
    light((-3, 1.2, -.3), (0, 0, 0), .3, 3, 160)
    light((2.5, 2.2, 1.8), (0, 0, 0), 2.5, .3, 110)
    T = 5.0

    def up(t):
        e = ease(t / (T*1.0))
        c.rotation_euler = Euler((math.radians(68), mix(-.30, .02, e), mix(-3.5, -.34, ease(t/(T*.85)))), 'XYZ')
        c.location = (.45, 0, 0)
        x = mix(-3.4, 2.6, t/T)
        aim(key, (x, -2.2, 2.4), (.4, 0, 0))
        look(cam, vmix((.45, -5.2, .9), (-.45, -9.4, .7), e), vmix((.35, 0, .02), (-.42, 0, 0), e), focus=(.45, -.08, 0))
    return T, up


def spatial():
    b = Blob(1.0)
    cam = camera(70, 4)
    key = light((-2.6, -2, 2.8), (0, 0, 0), 2.4, .8, 260)
    r1 = light((3, .8, .6), (0, 0, 0), .3, 4, 210)
    light((-2.5, 2.4, -1.2), (0, 0, 0), 3, .4, 150)
    light((0, 1.5, 3.4), (0, 0, 0), 1.2, 1.2, 140)
    T = 6.0

    def up(t):
        f = ease((t - .8) / 2.0) * (1 - ease((t - 4.4) / 1.6))
        b.set(t*1.2 + 2, f)
        b.o.rotation_euler = (.3, 0, t*.32)
        a = mix(.3, -.2, t/T)
        look(cam, (9.4*math.sin(a), -9.4*math.cos(a), .7), (0, 0, 0), focus=(0, -.9, 0))
    return T, up


def lineup():
    """Everything, together."""
    root, hinge, scr = laptop()
    hinge.rotation_euler = (-math.radians(108), 0, 0)
    ph, ps = phone('feedloop')
    c = card()
    floor(0.16)
    ph.rotation_euler = (math.radians(82), 0, -.30)
    ph.location = (2.15, -.35, .855)
    c.rotation_euler = (math.radians(75), 0, .32)
    c.location = (-2.3, -.6, .53)
    back = empty()
    back.rotation_euler = (math.pi/2, 0, 0)
    back.location = (0, 2.6, 1.9)
    torus(2.25, .11, pbr(.9, .06, 1), back, 1, 400)
    cam = camera(50, 5.6)
    top = light((0, 1.6, 5), (0, .4, 0), 7, .9, 420)
    sw = light((-5, -2.2, 2.4), (0, 0, .8), .4, 3.4, 120)
    light((5, -.6, 2.6), (0, 0, .8), .3, 3.4, 110)
    T = 5.5

    def up(t):
        scr.show(.18)
        ps.show(.01)
        e = ease(t/(T*1.1))
        aim(sw, (mix(-5.5, -2.6, e), -2.6, 2.6), (0, 0, .7))
        look(cam, vmix((1.4, -9.4, 1.0), (0, -11.6, 1.6), e), vmix((.5, 0, 1.0), (0, 0, 1.12), e), focus=(0, .4, 1))
    return T, up


# ---------- homepage hero loop (seamless, 12 s) ----------
def hero():
    """Phone, card and ring turning in the upper right. The rest stays black for the headline."""
    T = 12.0
    rig = empty('rig')
    root, scr = phone('feedloop')
    root.parent = rig
    c = card()
    c.parent = rig
    ringe = empty('re', rig)
    torus(1.12, .045, pbr(.9, .05, 1), ringe, 1, 400)
    cam = camera(50, 4)
    light((-2.6, -1.6, 2.6), (.0, 0, 0), .5, 3.4, 90).parent = rig
    light((2.6, 1.0, .8), (0, 0, 0), .3, 4, 130).parent = rig
    light((-.6, 2.6, 2.2), (0, 0, 0), 3, .4, 120).parent = rig
    light((-1.6, -4.2, 2.8), (-.6, -.5, -.5), 1.6, .5, 420).parent = rig
    look(cam, (0, -7.2, 0), (0, 0, 0), focus=(0, -.05, 0))
    rig.location = (1.52, 0, .52)
    rig.scale = (.94,)*3

    def up(t):
        p = TAU * t / T
        root.rotation_euler = Euler((math.pi/2 - .05 + .04*math.sin(p), .03*math.sin(p), -.42 + .30*math.sin(p)), 'XYZ')
        root.location = (0, 0, .03*math.sin(p + 1))
        scr.show(t / T)
        ringe.rotation_euler = Euler((math.pi/2 + .55 + .10*math.sin(p), .35 + .12*math.cos(p), 0), 'XYZ')
        c.rotation_euler = Euler((math.radians(72), .2, .5 - p), 'XYZ')
        c.scale = (.62,)*3
        c.location = (-.70 + .05*math.sin(p), -.55, -.52 + .04*math.cos(p))
    return T, up


SCENES = {f.__name__: f for f in (ring, one, ai, cloud, feed, premium, spatial, lineup, hero)}
