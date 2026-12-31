"""Render frames: python3 tools/film/render.py SCENE [--size WxH] [--spp N] [--at t,t,t] [--out DIR]
Resumable: finished frames are skipped."""
import sys, os, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import scenes


def arg(k, d):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d


name = sys.argv[1]
w, h = map(int, arg('--size', '1920x800').split('x'))
out = arg('--out', f'/tmp/film/frames/{name}')
os.makedirs(out, exist_ok=True)
scenes.reset(w, h, int(arg('--spp', '16')))
T, up = scenes.SCENES[name]()
S = scenes.S
crop = arg('--crop', None)                             # left,right,top,bottom as fractions; the rest stays black
if crop:
    l, r, t, b = map(float, crop.split(','))
    R = S.render
    R.use_border, R.use_crop_to_border = True, False
    R.border_min_x, R.border_max_x, R.border_min_y, R.border_max_y = l, r, 1 - b, 1 - t
at = arg('--at', None)
frames = [round(float(x) * scenes.FPS) for x in at.split(',')] if at else range(round(T * scenes.FPS))
for f in frames:
    p = f'{out}/{f:04d}.png'
    if not at and os.path.exists(p):
        continue
    t0 = time.time()
    for g in (f - 1, f + 1, f):                    # neighbours drive the motion blur
        up(g / scenes.FPS)
        for o in scenes.moving:
            o.keyframe_insert('location', frame=g + 10)
            o.keyframe_insert('rotation_quaternion' if o.rotation_mode == 'QUATERNION' else 'rotation_euler', frame=g + 10)
    S.frame_set(f + 10)
    S.render.filepath = p[:-4] + '.tmp.png'
    bpy.ops.render.render(write_still=True)
    os.replace(p[:-4] + '.tmp.png', p)
    print(f'{name} {f} {time.time()-t0:.1f}s', file=sys.stderr, flush=True)
