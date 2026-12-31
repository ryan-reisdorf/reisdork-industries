"""Modelling, lighting and finishing helpers for render_art.py (Blender Cycles)."""
import math, os, sys, warnings
import bpy
from mathutils import Vector
import numpy as np
from PIL import Image, ImageFilter

warnings.filterwarnings('ignore', category=DeprecationWarning)
DRAFT = '--draft' in sys.argv
OUT = os.environ.get('ART_OUT', 'media/art')
TMP = os.environ.get('ART_TMP', '/tmp')
V = Vector


# ---------- Helpers ----------
def reset(bg=0.0, strength=1.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 8
    s.cycles.adaptive_threshold = .02
    s.cycles.caustics_reflective = False
    s.cycles.sample_clamp_indirect = 6
    s.view_settings.view_transform = 'AgX'
    w = bpy.data.worlds.new('w')
    s.world = w
    w.use_nodes = True
    b = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
    out = w.node_tree.nodes.get('World Output') or w.node_tree.nodes.new('ShaderNodeOutputWorld')
    w.node_tree.links.new(b.outputs[0], out.inputs[0])
    b.inputs[0].default_value = (bg, bg, bg, 1)
    b.inputs[1].default_value = strength
    return s


def mat(v=.5, rough=.5, metal=0., bump=0., scale=40., trans=0., ior=1.45, emit=0., var=0., coat=0., stretch=None, sss=0.):
    m = bpy.data.materials.new('m')
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = next(x for x in n if x.type == 'BSDF_PRINCIPLED')
    i = p.inputs
    i['Base Color'].default_value = (v, v, v, 1)
    i['Roughness'].default_value = rough
    i['Metallic'].default_value = metal
    i['Transmission Weight'].default_value = trans
    i['IOR'].default_value = ior
    i['Coat Weight'].default_value = coat
    if sss:
        i['Subsurface Weight'].default_value = sss
        i['Subsurface Radius'].default_value = (.05, .05, .05)
    if emit:
        i['Emission Color'].default_value = (1, 1, 1, 1)
        i['Emission Strength'].default_value = emit
    if bump or var:
        tc = n.new('ShaderNodeTexCoord')
        mp = n.new('ShaderNodeMapping')
        l.new(tc.outputs['Object'], mp.inputs[0])
        if stretch:
            mp.inputs['Scale'].default_value = stretch
        t = n.new('ShaderNodeTexNoise')
        t.inputs['Scale'].default_value = scale
        t.inputs['Detail'].default_value = 8
        l.new(mp.outputs[0], t.inputs['Vector'])
        if bump:
            b = n.new('ShaderNodeBump')
            b.inputs['Strength'].default_value = bump
            b.inputs['Distance'].default_value = .02
            l.new(t.outputs[0], b.inputs['Height'])
            l.new(b.outputs[0], i['Normal'])
        if var:
            r = n.new('ShaderNodeMapRange')
            r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = .3, .7
            r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = max(v - var, 0), v + var
            l.new(t.outputs[0], r.inputs['Value'])
            l.new(r.outputs[0], i['Base Color'])
    return m


def _finish(o, m, bevel=0, seg=4, smooth=True):
    if m:
        o.data.materials.append(m)
    if bevel:
        b = o.modifiers.new('b', 'BEVEL')
        b.width, b.segments, b.limit_method = bevel, seg, 'ANGLE'
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
        if bevel:
            o.modifiers.new('n', 'WEIGHTED_NORMAL').keep_sharp = True
    return o


def mesh(verts, faces, m=None, **k):
    d = bpy.data.meshes.new('d')
    d.from_pydata(verts, [], faces)
    d.update()
    o = bpy.data.objects.new('o', d)
    bpy.context.collection.objects.link(o)
    return _finish(o, m, **k)


def box(size, loc, m, rot=(0, 0, 0), bevel=.01, **k):
    """Box centred on x and y, standing on loc z."""
    x, y, z = size[0] / 2, size[1] / 2, size[2]
    v = [(a, b, c) for c in (0, z) for a, b in ((-x, -y), (x, -y), (x, y), (-x, y))]
    o = mesh(v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, bevel=bevel, **k)
    o.location, o.rotation_euler = loc, rot
    return o


def rounded(w, h, t, r, loc, m, rot=(0, 0, 0), bevel=.004, n=20):
    """Rounded-rectangle slab in the xy plane, thickness t."""
    pts = []
    for cx, cy, a0 in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        pts += [(cx + r*math.cos(math.radians(a0+90*i/n)), cy + r*math.sin(math.radians(a0+90*i/n))) for i in range(n+1)]
    N = len(pts)
    v = [(x, y, 0) for x, y in pts] + [(x, y, t) for x, y in pts]
    f = [tuple(range(N-1, -1, -1)), tuple(range(N, 2*N))] + [(i, (i+1) % N, N+(i+1) % N, N+i) for i in range(N)]
    o = mesh(v, f, m, bevel=bevel)
    o.location, o.rotation_euler = loc, rot
    return o


def lathe(profile, loc, m, n=96, rot=(0, 0, 0)):
    """Revolve [(radius, z), ...] around z."""
    v = [(r*math.cos(2*math.pi*i/n), r*math.sin(2*math.pi*i/n), z) for r, z in profile for i in range(n)]
    f = [(k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i) for k in range(len(profile)-1) for i in range(n)]
    o = mesh(v, f, m)
    o.location, o.rotation_euler = loc, rot
    e = o.modifiers.new('e', 'EDGE_SPLIT')
    e.split_angle = math.radians(40)
    return o


def cyl(r, h, loc, m, rot=(0, 0, 0), b=.01):
    b = min(b, r*.45, h*.45)
    arc = [(r-b+b*math.sin(a), h-b+b*math.cos(a)) for a in (i*math.pi/12 for i in range(7))]
    return lathe([(0, 0), (r-b, 0)] + [(r-b+b*math.sin(a), b-b*math.cos(a)) for a in (i*math.pi/12 for i in range(7))] + arc[::-1][:0] + arc[::-1] + [(0, h)], loc, m, rot=rot)


def rod(a, b, r, m, r2=None):
    a, b = V(a), V(b)
    d = b - a
    o = lathe([(0, 0), (r, 0), (r2 or r, d.length), (0, d.length)], a, m, n=32)
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    return o


def ball(r, loc, m, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=128, ring_count=64)
    o = bpy.context.object
    o.scale = scale
    return _finish(o, m)


def tube(pts, r, m, cyclic=False):
    c = bpy.data.curves.new('c', 'CURVE')
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.resolution_u, c.use_fill_caps = '3D', r, 6, 24, True
    s = c.splines.new('BEZIER')
    s.bezier_points.add(len(pts)-1)
    for p, q in zip(s.bezier_points, pts):
        p.co, p.handle_left_type, p.handle_right_type = q, 'AUTO', 'AUTO'
    s.use_cyclic_u = cyclic
    o = bpy.data.objects.new('c', c)
    bpy.context.collection.objects.link(o)
    c.materials.append(m)
    return o


def grid(w, d, nx, ny, fn, m, thick=0):
    """Surface z = fn(x, y) or full point from fn, over a w x d grid."""
    v = []
    for j in range(ny+1):
        for i in range(nx+1):
            q = fn(w*(i/nx-.5), d*(j/ny-.5))
            v.append(q)
    f = [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]
    o = mesh(v, f, m)
    if thick:
        o.modifiers.new('s', 'SOLIDIFY').thickness = thick
    return o


def cushion(w, d, h, loc, m, rot=(0, 0, 0), e=.35, ez=.7, wrinkle=.012, n=72):
    """Soft pillow: a superellipsoid with slight wrinkling."""
    p = lambda c, k: math.copysign(abs(c)**k, c)
    v = []
    for j in range(n//2+1):
        t = -math.pi/2+math.pi*j/(n//2)
        for i in range(n):
            u = 2*math.pi*i/n
            x, y, z = p(math.cos(t), ez)*p(math.cos(u), e), p(math.cos(t), ez)*p(math.sin(u), e), p(math.sin(t), ez)
            k = 1+wrinkle*(math.sin(7*x+3*y)+math.sin(9*y-4*z+2))
            v.append((x*w/2*k, y*d/2*k, z*h/2*k))
    f = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(n//2) for i in range(n)]
    o = mesh(v, f, m)
    o.location, o.rotation_euler = loc, rot
    s = o.modifiers.new('s', 'SUBSURF')
    s.levels = s.render_levels = 1
    return o


def fabric(v=.85, through=.5):
    """Thin cloth that lets light through."""
    m = bpy.data.materials.new('f')
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    out = next(x for x in n if x.type == 'OUTPUT_MATERIAL')
    d, t, x = n.new('ShaderNodeBsdfDiffuse'), n.new('ShaderNodeBsdfTranslucent'), n.new('ShaderNodeMixShader')
    d.inputs[0].default_value = t.inputs[0].default_value = (v, v, v, 1)
    x.inputs[0].default_value = through
    l.new(d.outputs[0], x.inputs[1]); l.new(t.outputs[0], x.inputs[2]); l.new(x.outputs[0], out.inputs[0])
    return m


def group(loc=(0, 0, 0), rot=0, rx=0, ry=0):
    """Context that parents everything made inside it to one empty."""
    class G:
        def __enter__(self):
            self.was = set(bpy.context.scene.objects)
        def __exit__(self, *_):
            e = bpy.data.objects.new('e', None)
            new = [o for o in bpy.context.scene.objects if o not in self.was and not o.parent]
            bpy.context.collection.objects.link(e)
            for o in new:
                o.parent = e
            e.location, e.rotation_euler = loc, (math.radians(rx), math.radians(ry), math.radians(rot))
    return G()


def area(loc, target, size, power, size_y=None, spread=180):
    bpy.ops.object.light_add(type='AREA', location=loc)
    o = bpy.context.object
    o.data.size, o.data.energy, o.data.spread = size, power, math.radians(spread)
    if size_y:
        o.data.shape, o.data.size_y = 'RECTANGLE', size_y
    o.rotation_euler = (V(target)-V(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def spot(loc, target, power, angle, blend=.3, radius=.1):
    bpy.ops.object.light_add(type='SPOT', location=loc)
    o = bpy.context.object
    o.data.energy, o.data.spot_size, o.data.spot_blend, o.data.shadow_soft_size = power, math.radians(angle), blend, radius
    o.rotation_euler = (V(target)-V(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def sun(direction, power, angle=.6):
    bpy.ops.object.light_add(type='SUN')
    o = bpy.context.object
    o.data.energy, o.data.angle = power, math.radians(angle)
    o.rotation_euler = V(direction).to_track_quat('-Z', 'Y').to_euler()
    return o


def cam(loc, target, lens=50, focus=None, fstop=2.8, roll=0, shift=(0, 0)):
    bpy.ops.object.camera_add(location=loc)
    o = bpy.context.object
    q = (V(target)-V(loc)).to_track_quat('-Z', 'Y')
    o.rotation_euler = q.to_euler()
    if roll:
        o.rotation_euler.rotate_axis('Z', math.radians(roll))
    o.data.lens = lens
    o.data.shift_x, o.data.shift_y = shift
    if focus is not None:
        o.data.dof.use_dof = True
        o.data.dof.focus_distance = (V(focus)-V(loc)).length
        o.data.dof.aperture_fstop = fstop
    bpy.context.scene.camera = o
    return o


def cyc(m, y=6, z=12, r=2.5, w=60, front=-30):
    """Seamless studio backdrop."""
    p = [(front, 0), (y-r, 0)] + [(y-r+r*math.sin(a), r-r*math.cos(a)) for a in (i*math.pi/48 for i in range(1, 25))] + [(y, z)]
    v = [(x, a, b) for a, b in p for x in (-w/2, w/2)]
    return mesh(v, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(p)-1)], m)


# ---------- Finishing ----------
def shoot(name, w, h, samples=256, exposure=0., grain=.012, black=0., white=1., gamma=1., vig=0., crop=0., q=90):
    """Render, grade and save. With REFINISH set, regrade the last raw render instead."""
    s = bpy.context.scene
    k = .4 if DRAFT else 1
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = int(w*k), int(h*k), 100
    s.cycles.samples = 48 if DRAFT else samples
    s.view_settings.exposure = exposure
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_depth = '16'
    f = f'{TMP}/{name}.png'
    s.render.filepath = f
    if not (os.environ.get('REFINISH') and os.path.exists(f)):
        bpy.ops.render.render(write_still=True)
    im = Image.open(f).convert('RGB').convert('L')
    if crop:
        im = im.crop((0, 0, im.width, round(im.height*(1-crop))))
    a = np.asarray(im, dtype=np.float32)/255
    a = np.clip((a-black)/(white-black), 0, 1)**gamma
    H, W = a.shape
    if vig:
        yy, xx = np.mgrid[-1:1:H*1j, -1:1:W*1j]
        a *= 1-vig*np.clip((xx**2+yy**2)/2, 0, 1)
    rng = np.random.default_rng(7)
    g = np.asarray(Image.fromarray((rng.normal(size=(H, W))*40+128).clip(0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(.6)), dtype=np.float32)/128-1
    a = a + g*grain*3*(.35+a*(1-a)*2.6)
    im = Image.fromarray((np.clip(a, 0, 1)*255).astype('uint8'))
    os.makedirs(OUT, exist_ok=True)
    im.convert('RGB').save(f'{OUT}/{name}.webp', quality=q, method=6)
    print(name, W, H, os.path.getsize(f'{OUT}/{name}.webp')//1024, 'KB')
