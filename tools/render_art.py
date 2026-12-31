"""Render the site's bespoke stills and the careers loop with Blender's Cycles.
Setup: pip install bpy pillow numpy (Python 3.13), plus ffmpeg for the loop.
Run from repo root: python3 tools/render_art.py hall still ... [--draft]
Writes media/art/. Every room and object is invented."""
import glob, math, os, random, subprocess, sys
import bpy
import numpy as np
from PIL import Image
from art_kit import *  # noqa: F403
from art_kit import V, OUT, TMP, _finish


# ---------- Homepage ----------
def hall():
    """A lit, empty plinth in a long dark hall."""
    reset(.0)
    conc = mat(.16, .6, bump=.12, scale=5, var=.012)
    floor = mat(.05, .16, bump=.03, scale=6, var=.012)
    box((60, 40, .2), (0, 8, -.2), floor, bevel=0)
    box((60, .5, 14), (0, 13, 0), conc, bevel=0)
    for i in range(-7, 8):
        if i:
            box((.75, .75, 14), (i*2.9+math.copysign(1.2, i), 7.5, 0), conc, bevel=.02)
    white = mat(.82, .55, bump=.05, scale=30)
    box((1.3, 1.3, 1.5), (0, 4, 0), white, bevel=.012)
    spot((0, 1.2, 10), (0, 4, .5), 5200, 17, .35, .12)
    spot((-3.5, -6, 6), (0, 4, .8), 1500, 10, .8, .3)
    area((0, 9.6, 13.5), (0, 13, 0), 40, 900, .5)
    for i in range(-7, 8):
        if i:
            x = i*2.9+math.copysign(1.2, i)
            area((x-math.copysign(1.45, i), 11.2, .02), (x-math.copysign(1.45, i), 13, 5), 2.4, 20, .1)
    area((0, 11.2, .02), (0, 13, 5), 6, 70, .1)
    cam((0, -11.5, 1.9), (0, 4, 1.95), 44)
    shoot('hall', 2240, 960, 96, exposure=.35, vig=.25, crop=.045)


def still():
    """Arch, stair, sphere: a balanced still life on a light set."""
    reset(1, .28)
    wall = mat(.8, .7, bump=.12, scale=9)
    pl = mat(.78, .6, bump=.1, scale=14)
    cyc(wall, y=2.6, r=1.2)
    # arch
    n = 48
    ro, ri, h, t = 1.0, .62, 1.55, .55
    outer = [(-ro, 0), (-ro, h)] + [(-ro*math.cos(math.pi*i/n), h+ro*math.sin(math.pi*i/n)) for i in range(1, n)] + [(ro, h), (ro, 0)]
    inner = [(-ri, 0), (-ri, h)] + [(-ri*math.cos(math.pi*i/n), h+ri*math.sin(math.pi*i/n)) for i in range(1, n)] + [(ri, h), (ri, 0)]
    N = len(outer)
    v = [(x, y, z) for y in (-t/2, t/2) for pts in (outer, inner) for x, z in pts]
    f = []
    for i in range(N-1):
        a, b, c, d = i, i+1, N+i+1, N+i
        f += [(a, d, c, b), (2*N+a, 2*N+b, 2*N+c, 2*N+d), (a, b, 2*N+b, 2*N+a), (d, 2*N+d, 2*N+c, c)]
    f += [(0, 2*N, 3*N, N), (N-1, 2*N-1, 4*N-1, 3*N-1)]
    arch = mesh(v, f, pl, bevel=.012)
    arch.location = (.35, .75, 0)
    e = arch.modifiers.new('e', 'EDGE_SPLIT')
    e.split_angle = math.radians(35)
    for i in range(4):
        box((.27*(4-i), .8, .22), (-.32-.135*(4-i), .1, .22*i), pl, bevel=.008)
    cyl(.42, .3, (.62, -.5, 0), pl, b=.012)
    ball(.36, (.62, -.5, .66), mat(.02, .12, coat=1))
    ball(.13, (-.455, .1, 1.01), mat(.75, .06, metal=1))
    cyl(.05, 2.3, (-1.25, .85, 0), pl)
    sun((.8, .5, -.62), 5, 1.2)
    cam((-.35, -7.6, 1.75), (-.13, 0, 1.28), 68, focus=(.62, -.8, .7), fstop=5.6)
    shoot('still', 1440, 1800, 96, exposure=.25, white=.9, black=.04)


# ---------- Products ----------
def one():
    reset(1, .5)
    cyc(mat(.72, .55), y=5, r=2.5)
    al = mat(.62, .3, metal=1, bump=.02, scale=300)
    dark = mat(.015, .35)
    rounded(3.2, 2.2, .075, .14, (0, 0, .02), al, bevel=.02)
    # keyboard well and keys
    rounded(2.74, .96, .004, .05, (0, .42, .094), mat(.03, .6), bevel=0)
    for r, n in enumerate((14, 14, 13, 12)):
        w = 2.68/n
        for i in range(n):
            rounded(w-.03, .155, .014, .02, (-1.34+w*(i+.5), .79-.19*r, .098), dark, bevel=.004, n=4)
    for x, w in ((-1.16, .33), (-.8, .33), (0, 1.2), (.8, .33), (1.16, .33)):
        rounded(w-.03, .155, .014, .02, (x, .03, .098), dark, bevel=.004, n=4)
    rounded(1.1, .68, .002, .04, (0, -.56, .095), mat(.5, .5), bevel=0)
    # lid
    a = math.radians(108)
    hinge = V((0, 1.08, .1))
    up = V((0, -math.cos(a), math.sin(a)))
    c = hinge + up*1.08
    rot = (math.pi-a, 0, 0)
    nrm = V((0, -math.sin(a), -math.cos(a)))
    rounded(3.2, 2.12, .045, .14, c-nrm*.045, al, rot, bevel=.015)
    rounded(3.12, 2.04, .004, .11, c+nrm*.001-nrm*.0, dark, rot, bevel=0)
    m = bpy.data.materials.new('scr')
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = next(x for x in n if x.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value = (.01, .01, .01, 1)
    p.inputs['Roughness'].default_value = .5
    tc, gr, rp = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeTexGradient'), n.new('ShaderNodeValToRGB')
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0, 0, .6)
    mp.inputs['Location'].default_value = (.5, .5, 0)
    mp.inputs['Scale'].default_value = (.36, .36, 1)
    l.new(tc.outputs['Object'], mp.inputs[0]); l.new(mp.outputs[0], gr.inputs[0]); l.new(gr.outputs[0], rp.inputs[0]); l.new(rp.outputs[0], p.inputs['Emission Color'])
    rp.color_ramp.elements[0].color = (.12, .12, .125, 1)
    rp.color_ramp.elements[1].color = (.95, .95, .96, 1)
    p.inputs['Emission Strength'].default_value = .9
    rounded(3.0, 1.92, .003, .07, c+nrm*.006, m, rot, bevel=0)
    area((-4, -2, 5), (0, 0, .5), 3, 260)
    area((4.5, 1, 3.5), (0, .3, .5), 2, 120)
    area((0, 4.4, 5), (0, 1, 1), 5, 160, 1)
    cam((-3.9, -6.7, 2.9), (0, .3, .8), 51, focus=(-.6, -.2, .4), fstop=5.6)
    shoot('one', 1920, 1080, 96, exposure=.35, white=.93)


def ai():
    reset(0)
    cyc(mat(.02, .22, bump=.02, scale=8), y=9, r=5)
    core = mat(.8, .05, metal=1)
    ball(.62, (0, 0, 1.75), core)
    steel = mat(.6, .18, metal=1)
    for r, rx, rz, w in ((.98, 18, 20, .010), (1.24, -32, 65, .012), (1.52, 63, -25, .014)):
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=w*1.6, location=(0, 0, 1.75), rotation=(math.radians(rx), math.radians(rz/2), math.radians(rz)), major_segments=256, minor_segments=24)
        _finish(bpy.context.object, steel)
    glass = mat(1, .0, trans=1, ior=1.12)
    ball(1.72, (0, 0, 1.75), glass)
    ball(1.705, (0, 0, 1.75), mat(1, 0, trans=1, ior=1/1.12))
    area((-3.4, -1.2, 3.6), (0, 0, 1.75), .7, 130, 3.5)
    area((3.8, .8, 2.4), (0, 0, 1.75), .35, 100, 3.6)
    area((0, 1.8, 5.2), (0, 0, 1.75), 3.2, 90, .5)
    spot((0, 1, 9), (0, 5, 0), 900, 70, 1, 1)
    cam((0, -10.4, 2), (0, 0, 1.72), 58)
    shoot('ai', 1920, 1080, 96, exposure=.4, vig=.2)


def cloud():
    reset(1, .7)
    cyc(mat(.8, .5), y=6, r=3)
    fr = mat(.97, .32, trans=.92, ior=1.3)
    op = mat(.85, .35)
    dk = mat(.02, .25, coat=.6)
    mt = mat(.6, .25, metal=1)
    z = .02
    for i, (m, t, dx, a) in enumerate(((dk, .16, 0, 0), (fr, .22, .10, 5), (mt, .07, -.04, -3), (fr, .22, .03, 9), (op, .12, .13, 2), (fr, .22, -.02, 12))):
        rounded(2.6, 1.8, t, .3, (dx, 0, z), m, (0, 0, math.radians(a)), bevel=.03)
        z += t+.012
    ball(.27, (.35, -.1, z+.27), mat(.7, .08, metal=1))
    area((-4, -1, 5), (0, 0, .5), 3, 330)
    area((4, 3, 2.5), (0, 0, .5), 2.4, 260)
    cam((-2.9, -7.2, 3.1), (.05, 0, .66), 66, focus=(-.4, -.9, .8), fstop=4)
    shoot('cloud', 1920, 1080, 96, exposure=.15, white=.93, black=.03)


def feed():
    reset(0)
    cyc(mat(.02, .2, bump=.015, scale=10), y=9, r=5)
    frame = mat(.5, .22, metal=1)
    blk = mat(.004, .04, coat=1)
    e = bpy.data.objects.new('e', None)
    bpy.context.collection.objects.link(e)
    def put(o):
        o.parent = e
        return o
    R = (math.radians(90), 0, 0)
    put(rounded(1.5, 3.1, .16, .24, (0, .08, 1.56), frame, R, bevel=.035))
    put(rounded(1.45, 3.05, .012, .215, (0, -.078, 1.56), blk, R, bevel=.004))
    put(rounded(1.36, 2.96, .003, .18, (0, -.0905, 1.56), mat(.9, .3, emit=.55), R, bevel=0))
    y = -.0945
    ink, g1, g2 = mat(.02, .4), mat(.45, .4, emit=.06), mat(.72, .4, emit=.16)
    put(rounded(.4, .11, .002, .054, (0, y, 2.93), ink, R, bevel=0))
    put(rounded(.42, .075, .002, .03, (-.36, y, 2.68), ink, R, bevel=0))
    for z0 in (2.45, 1.2):
        put(rounded(.16, .16, .002, .08, (-.52, y, z0), g1, R, bevel=0))
        put(rounded(.36, .045, .002, .02, (-.2, y, z0+.03), ink, R, bevel=0))
        put(rounded(.22, .035, .002, .015, (-.27, y, z0-.045), g1, R, bevel=0))
        hh = .82 if z0 > 2 else .78
        put(rounded(1.2, hh, .002, .06, (0, y, z0-.14-hh/2), g2, R, bevel=0))
        put(rounded(.42, .42, .002, .21, (.22, y-.002, z0-.14-hh/2), g1, R, bevel=0))
    for s, z0, l in ((1, 2.1, .4), (-1, 2.3, .22), (-1, 1.98, .22)):
        put(box((.02, .05, l), (s*.755, 0, z0), frame, bevel=.008))
    e.rotation_euler = (0, 0, math.radians(27))
    area((-3.6, 2.2, 2.6), (0, 0, 1.6), .5, 200, 4, 70)
    area((3.6, 2.4, 2.6), (0, 0, 1.6), .6, 250, 4, 70)
    area((0, 2, 6), (0, 0, 1.5), 3, 80, .6)
    spot((0, 1, 9), (0, 5, 0), 900, 70, 1, 1)
    cam((0, -11.6, 1.9), (0, 0, 1.6), 62)
    shoot('feed', 1920, 1080, 96, exposure=.1, vig=.2)


def premium():
    reset(0)
    cyc(mat(.018, .3, bump=.02, scale=8), y=9, r=5)
    card = mat(.035, .32, metal=1, bump=.12, scale=60, stretch=(1, 60, 1))
    edge = mat(.75, .2, metal=1)
    e = bpy.data.objects.new('e', None)
    bpy.context.collection.objects.link(e)
    def put(o):
        o.parent = e
        return o
    put(rounded(3.37, 2.125, .06, .13, (0, 0, 0), edge, bevel=.008))
    put(rounded(3.355, 2.11, .006, .125, (0, 0, .0565), card, bevel=.002))
    chip = mat(.7, .22, metal=1)
    put(rounded(.46, .36, .006, .06, (-1.13, .18, .061), chip, bevel=.002))
    ln = mat(.02, .5)
    for dx in (-.08, .08):
        put(box((.008, .34, .002), (-1.13+dx, .18, .0665), ln, bevel=0))
    for dy in (-.06, .06):
        put(box((.44, .008, .002), (-1.13, .18+dy, .0665), ln, bevel=0))
    bpy.ops.mesh.primitive_torus_add(major_radius=.15, minor_radius=.022, location=(1.3, .72, .062), major_segments=128)
    put(_finish(bpy.context.object, chip))
    e.location = (0, 0, 1.28)
    e.rotation_euler = (math.radians(58), math.radians(-14), math.radians(16))
    area((-3, -2.2, 4.2), (0, 0, 1.2), .6, 110, 4)
    area((3.2, 1.6, 3.2), (0, 0, 1.2), .5, 160, 4)
    area((0, -4, 6), (0, 0, 1), 4, 60, .5)
    spot((0, 1, 9), (0, 5, 0), 900, 70, 1, 1)
    cam((0, -9.4, 1.9), (0, 0, 1.25), 62)
    shoot('premium', 1920, 1080, 96, exposure=.5, vig=.2)


# ---------- Workspaces ----------
def oak(v=.34, up=False):
    """Oak with the grain along x, or along z for turned parts."""
    return mat(v, .5, bump=.06, var=.07, scale=2.2, stretch=(14, 14, 1) if up else (1, 14, 14))


def plant(loc, n=11, h=.75, s=1.):
    """Snake plant in a plain pot."""
    rnd = random.Random(4)
    leaf, pot = mat(.09, .4, var=.05, scale=14), mat(.8, .6)
    with group(loc):
        lathe([(0, 0), (.13*s, 0), (.17*s, .3*s), (.15*s, .3*s), (.14*s, .25*s), (0, .25*s)], (0, 0, 0), pot)
        for i in range(n):
            a, l, lean, tw = i*2.4, h*rnd.uniform(.65, 1.1), rnd.uniform(.08, .28), rnd.uniform(-.6, .6)
            r0 = .09*s*math.sqrt(i/n)
            v = []
            for k in range(15):
                t = k/14
                w = .038*s*(.7+1.2*t)*(1-t**5)
                cx, cz, b = r0+lean*l*t*t, .22*s+l*t, a+math.pi/2+tw*t
                for q in (-1, 0, 1):
                    v.append((cx*math.cos(a)+q*w*math.cos(b)-.012*abs(q)*math.cos(a), cx*math.sin(a)+q*w*math.sin(b)-.012*abs(q)*math.sin(a), cz))
            mesh(v, [(3*k+c, 3*k+c+1, 3*k+c+4, 3*k+c+3) for k in range(14) for c in (0, 1)], leaf).modifiers.new('s', 'SOLIDIFY').thickness = .005


def mug(loc, m, r=.042, h=.09, coffee=True):
    with group(loc, 30):
        lathe([(0, 0), (r*.9, 0), (r, .008), (r, h), (r-.004, h+.002), (r-.007, h), (r-.007, .012), (0, .012)], (0, 0, 0), m)
        tube([(r-.003, 0, h*.8), (r+.028, 0, h*.72), (r+.03, 0, h*.38), (r-.003, 0, h*.24)], .0055, m)
        if coffee:
            lathe([(0, h*.82), (r-.006, h*.82)], (0, 0, 0), mat(.012, .06))


def chair(loc, rot, w, legs=None):
    """Plain wooden chair with a curved back rail."""
    l = legs or w
    with group(loc, rot):
        for x in (-.19, .19):
            rod((x*1.08, -.21, 0), (x, -.17, .45), .013, l, .017)
            rod((x*1.08, .25, 0), (x, .19, .45), .013, l, .017)
            rod((x, .19, .45), (x*1.02, .25, .83), .015, l, .012)
            rod((x*1.04, -.19, .22), (x*1.04, .22, .22), .009, l)
        rounded(.46, .44, .03, .09, (0, 0, .445), w, bevel=.01)
        rail = lambda x, z: (x, .245+.05*(1-(x/.22)**2)+.02*(z/.08), .72+z)
        grid(.46, .15, 24, 6, rail, w, .016)


def room(floor, wall, x0=-2.6, x1=3.2, y1=2.4, h=2.9, win=(-1.1, 1.5, .85, 2.45), panes=(2, 2), left=True):
    """Floor, back wall, right wall and a left wall with one window. win = y0, y1, z0, z1."""
    W, C = x1-x0+.2, (x0+x1)/2-.1
    box((W, 14, .1), (C, y1-7, -.1), floor, bevel=0)
    box((x1-x0+.4, .2, h), ((x0+x1)/2, y1+.1, 0), wall, bevel=0)
    box((.2, 14, h), (x1+.1, y1-7, 0), wall, bevel=0)
    box((W, 14, .1), (C, y1-7, h), wall, bevel=0)
    box((x1-x0, .015, .1), ((x0+x1)/2, y1-.008, 0), mat(.82, .5), bevel=.003)
    a, b, c, d = win
    X = x0-.1
    y0 = y1-14
    box((.2, a-y0, h), (X, (a+y0)/2, 0), wall, bevel=0)
    box((.2, y1-b, h), (X, (b+y1)/2, 0), wall, bevel=0)
    box((.2, b-a, c), (X, (a+b)/2, 0), wall, bevel=0)
    box((.2, b-a, h-d), (X, (a+b)/2, d), wall, bevel=0)
    fr = mat(.8, .4)
    for i in range(panes[0]+1):
        box((.05, .045, d-c), (X, a+(b-a)*i/panes[0], c), fr, bevel=.004)
    for i in range(panes[1]+1):
        box((.05, b-a, .045), (X, (a+b)/2, c+(d-c)*i/panes[1]-.022), fr, bevel=.004)
    box((.3, b-a+.1, .03), (x0+.02, (a+b)/2, c-.03), fr, bevel=.006)
    area((X-.35, (a+b)/2, (c+d)/2), (5, (a+b)/2, (c+d)/2-.6), b-a, 55, d-c).visible_camera = False
    sky = box((.1, 30, 16), (X-9, 6, -6), mat(1, 1, emit=3), bevel=0)    # bright sky seen through the window
    sky.visible_shadow = sky.visible_diffuse = False


def planks(y0=-5, y1=3, w=.16):
    rnd = random.Random(2)
    ms = [mat(v, .38, bump=.05, var=.05, scale=2.5, stretch=(1, 16, 16)) for v in (.24, .28, .33, .3)]
    y = y0
    while y < y1:
        x = -4+rnd.random()*1.5
        while x < 5:
            l = rnd.uniform(1.4, 2.4)
            box((l-.003, w-.003, .012), (x+l/2, y, 0), rnd.choice(ms), bevel=.0015)
            x += l
        y += w


def desk():
    """A home workspace: closed laptop, lamp, one mug."""
    reset(1, .9)
    room(mat(.1), mat(.74, .8, bump=.06, scale=12), win=(-1.0, 1.3, .95, 2.5))
    planks()
    o = oak(.42)
    blk, wht = mat(.015, .35), mat(.8, .3, coat=.4)
    y = 1.85
    box((1.75, .78, .035), (.35, y, .72), o, bevel=.006)
    for x in (-.42, 1.12):
        for dy in (-.3, .3):
            rod((x+(.05 if x > 0 else -.05), y+dy*1.1, 0), (x, y+dy, .72), .014, blk, .02)
    box((1.5, .02, .07), (.35, y+.3, .65), blk, bevel=.003)
    rounded(.33, .23, .014, .014, (.3, y-.1, .7555), mat(.6, .28, metal=1), (0, 0, math.radians(4)), bevel=.004)
    mug((.72, y-.12, .755), wht)
    with group((-.22, y+.12, .755), 8):
        for i, (a, b, t, v) in enumerate(((.24, .17, .03, .7), (.23, .16, .022, .06), (.21, .15, .035, .45), (.2, .14, .018, .8))):
            box((a, b, t), (0, 0, sum((.03, .022, .035, .018)[:i])), mat(v, .6), (0, 0, .05*(i-1)), bevel=.003)
    with group((1.0, y+.18, .755), 205):
        cyl(.085, .018, (0, 0, 0), blk, b=.004)
        rod((0, 0, .01), (-.08, 0, .34), .006, blk)
        rod((-.08, 0, .34), (.2, 0, .54), .006, blk)
        ball(.012, (-.08, 0, .34), blk)
        lathe([(.018, .09), (.028, .085), (.075, 0), (.072, 0), (.02, .078)], (.23, 0, .46), blk, rot=(0, math.radians(18), 0))
    chair((.35, 1.28, 0), 186, o, oak(.42, True))
    plant((-1.55, 1.75, .0), h=.85, s=1.25)
    box((.62, .025, .82), (.35, 2.385, 1.35), blk, bevel=.003)
    box((.58, .01, .78), (.35, 2.372, 1.37), mat(.86, .7), bevel=0)
    sun((.9, .72, -.3), 11, .6)
    cam((.2, -3.6, 1.3), (-.05, 1.9, 1.04), 47, roll=.7)
    shoot('desk', 1600, 1200, 96, exposure=1.15, grain=.014, white=.95, black=.03, vig=.15)


def table():
    """Meeting room with a clean whiteboard."""
    reset(1, .9)
    room(mat(.1), mat(.74, .8, bump=.06, scale=12), x0=-3, x1=3, y1=4.4, win=(-1.2, 3.4, .5, 2.55), panes=(4, 1))
    planks(-5, 5)
    o, blk = oak(.3), mat(.015, .35)
    rounded(1.15, 3.9, .04, .12, (0, 1.5, .7), o, bevel=.008)
    for y in (.1, 2.9):
        box((.7, .06, .7), (0, y, 0), blk, bevel=.004)
        box((.85, .09, .02), (0, y, 0), blk, bevel=.004)
    for i in range(4):
        for s in (-1, 1):
            chair((s*(.74+.05*((i*3+s) % 3)), .1+.93*i, 0), -90*s+(i*7+s*5) % 9-4, blk)
    chair((.1, -.95, 0), 184, blk)
    box((2.7, .03, 1.35), (0, 4.38, 1.0), mat(.62, .3, metal=1), bevel=.004)
    box((2.62, .012, 1.27), (0, 4.36, 1.04), mat(.9, .12, coat=.5), bevel=0)
    box((.7, .07, .015), (.4, 4.33, .985), mat(.62, .3, metal=1), bevel=.002)
    cyl(.009, .13, (.3, 4.33, 1.012), blk, (0, math.pi/2, 0), b=.002)
    lam = mat(.03, .4)
    for y in (.6, 2.4):
        lathe([(.03, .2), (.05, .19), (.24, 0), (.235, 0), (.045, .18)], (0, y, 1.72), lam)
        rod((0, y, 1.9), (0, y, 2.9), .004, blk)
        ball(.045, (0, y, 1.76), mat(1, .5, emit=5))
    mug((.28, .75, .74), mat(.8, .3, coat=.4))
    sun((.9, .5, -.36), 11, .6)
    cam((1.15, -4.1, 1.55), (-.12, 2.2, 1.0), 33, roll=-.6)
    shoot('table', 1600, 1200, 96, exposure=1.15, grain=.014, white=.95, black=.03, vig=.15)


def lounge(p=None):
    """Daybed by an open window. p in [0, 1) moves the curtains through one loop."""
    ph = 2*math.pi*(p or 0)
    reset(1, .9)
    room(mat(.1), mat(.74, .8, bump=.06, scale=12), x0=-2.4, x1=3.4, win=(-.7, 2.0, .35, 2.6), panes=(2, 1))
    planks()
    o, lin, dk = oak(.36), mat(.72, .95, bump=.25, scale=260), mat(.1, .95, bump=.3, scale=200)
    with group((.75, 1.72, 0)):
        for x in (-1, 1):
            for y in (-.36, .36):
                rod((x, y, 0), (x, y, .26), .018, o, .024)
        box((2.2, .9, .06), (0, 0, .24), o, bevel=.008)
        cushion(2.14, .86, .2, (0, 0, .39), lin, e=.13, ez=.35, wrinkle=.004)
        cushion(.6, .42, .19, (-.76, .1, .58), mat(.82, .95, bump=.2, scale=240), (math.radians(16), math.radians(-14), math.radians(74)), ez=.9)
        fold = lambda x, y: (x+.62+.035*math.sin(5*y+1)+.02*y, max(-.455, min(.44, y*1.0)) if abs(y) < .45 else math.copysign(.462+.012*math.sin(16*x), y), (.522+.01*math.sin(14*x+4*y)+.006*math.sin(31*x-7*y)) if abs(y) < .43 else .522-(abs(y)-.43)*1.0+.004*math.sin(20*x))
        grid(.62, 1.3, 60, 120, fold, dk, .012)
    sheer = fabric(.9, .55)
    for a, b, k in ((-1.15, -.25, 0), (1.45, 2.3, 2.1)):
        def f(u, v, a=a, b=b, k=k):
            t = 1-(v/2.62+.5)                 # 0 at the rail, 1 at the hem
            s = (u/(b-a)+.5)
            y = a+(b-a)*s
            blow = t**1.7*(.17+.13*math.sin(ph+k+s*1.8)+.045*math.sin(2*ph+k*2+s*5-t*2))
            return (-2.27+blow+.045*(.6+.4*t)*math.sin(s*46+.5*math.sin(ph+t*3)), y+t*t*.05*math.sin(ph+k), 2.74-2.68*t)
        grid(b-a, 2.62, 200, 60, f, sheer)
    rod((-2.27, -1.3, 2.75), (-2.27, 2.35, 2.75), .011, mat(.02, .35))
    with group((-.75, 1.85, 0)):
        cyl(.24, .025, (0, 0, .46), o, b=.006)
        for i in range(3):
            q = i*2.094+.4
            rod((.2*math.cos(q), .2*math.sin(q), 0), (.13*math.cos(q), .13*math.sin(q), .46), .011, o, .014)
        mug((.05, -.06, .485), mat(.8, .3, coat=.4))
        box((.2, .14, .02), (-.08, .06, .485), mat(.06, .6), (0, 0, .5), bevel=.003)
    plant((2.45, 1.85, 0), h=1.0, s=1.35, n=13)
    lathe([(0, 0), (1.05, 0), (1.05, .012), (0, .014)], (.7, .55, .012), mat(.55, .95, bump=.5, scale=120))
    sun((.9, .62, -.33), 11, .6)
    cam((.45, -3.9, 1.25), (.16, 1.6, 1.0), 35)
    if p is None:
        shoot('lounge', 1920, 1080, 96, exposure=.95, grain=.012, white=.95, black=.03, vig=.15)


def notes():
    """Overhead: a new notebook, a sharpened pencil, coffee."""
    reset(1, .22)
    o = oak(.36)
    box((4, 3, .1), (0, 0, -.1), o, bevel=0)
    pg = mat(.86, .8, bump=.03, scale=90)
    cov = mat(.02, .6)
    with group((-.04, .0, 0), 7):
        rounded(.44, .305, .006, .012, (0, 0, 0), cov, bevel=.002)
        for s in (-1, 1):
            f = lambda x, y, s=s: (s*(x+.107), y, .008+.012*math.exp(-((x+.107)/.028)**2*.5)*min(1, (x+.107)/.012)+.004*(1-(x+.107)/.214))
            g = grid(.214, .292, 60, 2, f, pg, .004)
        tube([(.012, .147, .02), (.014, .0, .019), (.02, -.147, .019), (.034, -.2, .004)], .0011, cov)
    with group((.29, -.02, .0045), 82):
        lathe([(0, 0), (.0007, 0), (.0012, .004)], (0, 0, 0), cov, rot=(0, math.pi/2, 0))
        lathe([(.0012, .004), (.0042, .022)], (0, 0, 0), mat(.6, .7), rot=(0, math.pi/2, 0))
        lathe([(.0042, .022), (.0042, .175), (0, .175)], (0, 0, 0), mat(.02, .3), n=6, rot=(0, math.pi/2, 0))
    wht = mat(.82, .3, coat=.4)
    lathe([(0, .004), (.045, .004), (.075, .013), (.074, .015), (.044, .007), (0, .007)], (-.4, .16, 0), wht)
    mug((-.4, .16, .007), wht, r=.042, h=.06)
    with group((-1.86, .53, 1.2), -17):    # out of frame: casts the window shadow
        for i in range(-2, 5):
            box((3, .035, .02), (0, i*.3, 0), cov, bevel=0)
            box((.035, 3, .02), (i*.42, 0, 0), cov, bevel=0)
    sun((.85, -.25, -.55), 7, .7)
    cam((0, -.035, 1.5), (0, 0, 0), 60)
    shoot('notes', 1600, 1200, 96, exposure=.3, grain=.014, white=.92, black=.03, vig=.12)


# ---------- Leadership ----------
def _portrait(name, fn, target=.4, dist=5.2):
    reset(1, .1)
    cyc(mat(.42, .8, bump=.04, scale=6), y=2.4, r=1.4)
    fn()
    area((-2.6, -2.4, 3.1), (0, 0, .6), 1.1, 300)
    area((3, -1, 1.8), (0, 0, .6), 1.6, 26)
    area((1.4, 2.0, 2.9), (0, 0, .7), .7, 55)
    cam((0, -dist, 1.15), (0, 0, target), 92, focus=(0, -.1, .6), fstop=5.6)
    shoot(name, 960, 1200, 96, exposure=.45, grain=.014, white=.88, black=.05, vig=.25)


def chair1():
    def f():
        chair((0, 0, 0), 152, oak(.3), oak(.3, True))
    _portrait('chair1', f)


def chair2():
    """Cantilever, steel tube."""
    def f():
        st, le = mat(.65, .12, metal=1), mat(.02, .45, bump=.08, scale=90)
        with group((0, 0, 0), -26):
            pts = [(-.24, .24, .9), (-.24, .2, .5), (-.24, .15, .44), (-.24, -.18, .45), (-.24, -.25, .4), (-.24, -.25, .06), (-.24, -.19, .013), (-.24, .22, .013), (-.2, .27, .013)]
            tube(pts+[(-x, y, z) for x, y, z in pts[::-1]], .0125, st)
            grid(.5, .4, 30, 20, lambda x, y: (x, y-.01, .462-.02*(1-(x/.25)**2)), le, .012)
            grid(.5, .27, 30, 14, lambda x, y: (x, .23+.018*(1-(x/.25)**2)+.09*y, .74+y), le, .012)
    _portrait('chair2', f)


def chair3():
    """Three-legged stool."""
    def f():
        o, l = oak(.4), oak(.4, True)
        with group((0, 0, 0), 20):
            lathe([(0, .44), (.15, .44), (.185, .455), (.19, .475), (.175, .485), (.1, .478), (0, .475)], (0, 0, 0), o)
            for i in range(3):
                q = i*2.094+.5
                c, s = math.cos(q), math.sin(q)
                rod((.23*c, .23*s, 0), (.12*c, .12*s, .45), .013, l, .019)
                q2 = q+2.094
                k = .18
                rod((k*c, k*s, .2), (k*math.cos(q2), k*math.sin(q2), .2), .008, l)
    _portrait('chair3', f, target=.24, dist=4.4)


def chair4():
    """Task chair."""
    def f():
        blk, me, st = mat(.02, .5), mat(.05, .9, bump=.5, scale=300), mat(.6, .2, metal=1)
        with group((0, 0, 0), 28):
            for i in range(5):
                q = i*1.2566+.2
                c, s = math.cos(q), math.sin(q)
                rod((0, 0, .12), (.29*c, .29*s, .075), .022, st, .014)
                cyl(.028, .02, (.29*c-.01*s, .29*s+.01*c, .03), blk, (math.pi/2, 0, q), b=.005)
                cyl(.028, .02, (.29*c+.03*s, .29*s-.03*c, .03), blk, (math.pi/2, 0, q), b=.005)
            rod((0, 0, .1), (0, 0, .42), .022, st)
            box((.2, .2, .04), (0, 0, .4), blk, bevel=.01)
            cushion(.5, .48, .085, (0, 0, .475), me, e=.3, ez=.5, wrinkle=.003)
            tube([(0, .1, .42), (0, .28, .43), (0, .345, .6), (0, .345, .74)], .018, blk)
            grid(.46, .5, 30, 30, lambda x, y: (x*(1-.25*abs(y+.05)), .24+.042*(1-(x/.23)**2)+.05*math.cos(y*6)-.02, .84+y), me, .025)
            for s in (-1, 1):
                tube([(s*.2, .05, .43), (s*.3, .05, .45), (s*.3, .04, .62), (s*.3, .0, .665)], .013, blk)
                rounded(.07, .25, .022, .03, (s*.3, -.03, .665), blk, bevel=.008)
    _portrait('chair4', f, target=.48)


def chair5():
    """Upholstered armchair."""
    def f():
        lin, o = mat(.68, .95, bump=.35, scale=220), oak(.25)
        with group((0, 0, 0), -24):
            for x in (-.3, .3):
                for y in (-.28, .28):
                    rod((x*1.08, y*1.08, 0), (x, y, .18), .012, o, .02)
            cushion(.76, .74, .2, (0, 0, .26), lin, e=.16, ez=.4, wrinkle=.002)
            cushion(.54, .62, .17, (0, -.06, .41), lin, e=.22, ez=.5, wrinkle=.006)
            for s in (-1, 1):
                cushion(.14, .72, .42, (s*.33, -.01, .4), lin, e=.25, ez=.4, wrinkle=.003)
            cushion(.74, .17, .68, (0, .31, .57), lin, (math.radians(-9), 0, 0), e=.25, ez=.35, wrinkle=.004)
    _portrait('chair5', f, target=.36, dist=5.4)


# ---------- Careers loop ----------
def loop(frames=72, w=1120, h=630):
    """Seamless 6-second loop of the lounge. Rendered at 12 fps, interpolated to 24.
    FRAMES=a:b renders part of it; the last part encodes."""
    a, b = (int(x) for x in os.environ.get('FRAMES', f'0:{frames}').split(':'))
    s = None
    for i in range(a, b):
        f = f'{TMP}/loop-{i:04d}.png'
        if os.path.exists(f):
            continue
        lounge(i/frames)
        s = bpy.context.scene
        s.render.resolution_x, s.render.resolution_y = w, h
        s.cycles.samples, s.view_settings.exposure = 16, .95
        s.cycles.seed = 1
        s.render.filepath = f
        bpy.ops.render.render(write_still=True)
    if len(glob.glob(f'{TMP}/loop-*.png')) >= frames:
        # Paint out the sliver of sun that slips past the curtain onto the wall at full swing.
        x0, y0, x1, y1 = (round(v*w/1120) for v in (220, 380, 256, 458))
        src = np.asarray(Image.open(f'{TMP}/loop-{round(frames*.42):04d}.png').convert('RGB')).astype(float)[y0:y1, x0:x1]
        for i in range(round(frames*.43), round(frames*.72)):
            f = f'{TMP}/loop-{i:04d}.png'
            a = np.asarray(Image.open(f).convert('RGB')).astype(float)
            p = a[y0:y1, x0:x1]
            a[y0:y1, x0:x1] = src+(p[:, -4:]-src[:, -4:]).mean()
            Image.fromarray(a.clip(0, 255).astype('uint8')).save(f)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-stream_loop', '2', '-framerate', '12', '-i', f'{TMP}/loop-%04d.png', '-ss', '6', '-t', '6', '-vf', 'minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1,hue=s=0,colorlevels=rimin=.03:gimin=.03:bimin=.03:rimax=.95:gimax=.95:bimax=.95,vignette=PI/11,noise=alls=3:allf=t',
                        '-c:v', 'libx264', '-crf', '21', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-an', f'{OUT}/lounge.mp4'], check=True)


SCENES = {f.__name__: f for f in (hall, still, one, ai, cloud, feed, premium, desk, table, lounge, notes, chair1, chair2, chair3, chair4, chair5, loop)}
if __name__ == '__main__':
    for a in sys.argv[1:]:
        if a in SCENES:
            SCENES[a]()
