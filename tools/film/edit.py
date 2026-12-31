"""Cut the film: titles, crossfades, score, encode.
  python3 tools/film/edit.py film          # media/film.mp4, media/film.jpg
  python3 tools/film/edit.py hero          # media/hero.mp4, media/hero.jpg
  python3 tools/film/edit.py film --at 9,20 --out DIR   # stills"""
import os, sys, glob, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))

FPS, X = 24, 0.5                                          # crossfade seconds
FR = os.environ.get('FILM_FRAMES', '/tmp/film/frames')
W, H = 1600, 668
SCENES = [  # name, seconds, title, tagline
    ('ring', 6.0, None, None),
    ('one', 7.0, 'DORK One', 'Our most advanced platform yet.'),
    ('ai', 5.5, 'DORK AI', 'Intelligence, responsibly scaled.'),
    ('cloud', 5.5, 'DORK Cloud', 'Enterprise-grade storage, reimagined.'),
    ('feed', 6.5, 'DORK Feed', 'A calmer way to stay informed.'),
    ('premium', 5.0, 'DORK Premium', 'The complete experience.'),
    ('spatial', 6.0, None, None),
    ('lineup', 5.5, None, None),
    ('end', 7.0, None, None),
]


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def window(t, a, b, fade=.7):
    return ease((t - a) / fade) * (1 - ease((t - b + fade) / fade))


def font(size, weight='SemiBold'):
    return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/InterDisplay-{weight}.otf', size)


SS = 2


def line(mask, xy, s, size, weight, alpha, anchor, track=-.02):
    """Letter-spaced line, drawn at twice the size so it can drift by sub-pixels."""
    if alpha <= 0:
        return
    f = font(size * SS, weight)
    adv = [f.getlength(s[:i+1]) - f.getlength(s[:i]) + track * size * SS for i in range(len(s))]
    x = xy[0] * SS - (sum(adv) / 2 if anchor == 'm' else 0)
    d = ImageDraw.Draw(mask)
    for c, a in zip(s, adv):
        d.text((x, xy[1] * SS), c, font=f, fill=int(255 * alpha), anchor='ls')
        x += a


def titles(name, t, T, title, tag):
    m = Image.new('L', (W * SS, H * SS), 0)
    if title:
        a, b = (3.0 if name == 'one' else 1.0), T - .45
        d = 10 * (1 - ease((t - a) / 1.0))
        line(m, (104, H/2 + 2 + d), title, 76, 'SemiBold', window(t, a, b), 'l', -.025)
        line(m, (108, H/2 + 52 + d), tag, 29, 'Regular', .68 * window(t, a + .3, b), 'l', -.008)
    if name == 'ring':
        line(m, (W/2, H/2 + 10), 'Reisdork Industries', 31, 'SemiBold', window(t, 4.2, T + 1), 'm')
    if name == 'end':
        line(m, (W/2, H/2 - 14), 'Building nothing today', 82, 'SemiBold', window(t, .7, 4.0), 'm', -.022)
        line(m, (W/2, H/2 + 76), 'for a better tomorrow.', 82, 'SemiBold', window(t, .7, 4.0), 'm', -.022)
        z = window(t, 4.2, 9)
        r = 34 * SS
        cx, cy = W/2 * SS, (H/2 - 46) * SS
        if z > 0:
            ImageDraw.Draw(m).ellipse((cx-r, cy-r, cx+r, cy+r), outline=int(255*z), width=9*SS)
        line(m, (W/2, H/2 + 48), 'Be happier. Do nothing.', 34, 'Regular', z, 'm', -.01)
        line(m, (W/2, H/2 + 98), 'Reisdork Industries', 20, 'Medium', .55 * window(t, 4.6, 9), 'm', 0)
    return np.asarray(m.resize((W, H), Image.LANCZOS), np.float32) / 255


SHADE = np.clip(1.0 - np.linspace(0, 1.7, W), 0, 1)[None, :] ** .8     # quiets the left behind cloud titles
grain = np.random.default_rng(3).normal(0, 1, (8, H, W)).astype(np.float32)


def shot(k, t):
    name, T, title, tag = SCENES[k]
    if name == 'end':
        img = np.zeros((H, W), np.float32)
    else:
        f = min(round(t * FPS), round(T * FPS) - 1)
        p = f'{FR}/{name}/{f:04d}.png'
        if not os.path.exists(p) and '--at' in sys.argv:
            p = min(glob.glob(f'{FR}/{name}/*.png'), key=lambda q: abs(int(q[-8:-4]) - f))
        im = Image.open(p).convert('L')
        img = np.asarray(im if im.size == (W, H) else im.resize((W, H), Image.LANCZOS), np.float32) / 255
    if name == 'cloud':
        img = img * (1 - .86 * SHADE * window(t, .6, T + 1))
    m = titles(name, t, T, title, tag)
    return img * (1 - m) + m


starts, _t = [], 0.0
for s in SCENES:
    starts.append(_t)
    _t += s[1] - X
TOTAL = _t + X


def frame(i):
    t = i / FPS
    out = np.zeros((H, W), np.float32)
    for k, s in enumerate(starts):
        T = SCENES[k][1]
        if s <= t < s + T:
            u = t - s
            a = min(ease(u / X) if k else ease(u / 1.0), 1.0)
            out = out * (1 - a) + shot(k, u) * a
    out *= 1 - ease((t - TOTAL + .8) / .8)
    out = np.clip(out + grain[i % 8] * .004, 0, 1)
    return (out * 255 + .5).astype(np.uint8)


def encode(size, out, frames, crf, audio=None):
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-s', f'{size[0]}x{size[1]}', '-r', str(FPS), '-i', '-']
    if audio:
        cmd += ['-i', audio, '-af', 'loudnorm=I=-17:TP=-1.5:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '160k', '-shortest']
    cmd += ['-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
            '-c:v', 'libx264', '-preset', 'slower', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out]
    grey = b'\x80' * (size[0] * size[1] // 2)
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in frames:
        p.stdin.write((f * (219 / 255) + 16.5).astype(np.uint8).tobytes() + grey)      # video-range luma, neutral chroma
    p.stdin.close()
    assert p.wait() == 0


def hero_frame(i):
    a = np.asarray(Image.open(f'{FR}/hero/{i:04d}.png').convert('L'), np.float32)
    g = np.random.default_rng(i).normal(0, .9, a.shape)          # light dither, so the dark falloff does not band
    return np.clip(a + g * (a > 2) + .5, 0, 255).astype(np.uint8)


def stills():
    """Untitled 4:3 crops for the film page."""
    for name, f, cx in (('one', 120, 1035), ('ai', 100, 1155), ('cloud', 90, 800), ('feed', 78, 1070), ('premium', 95, 1155), ('spatial', 72, 800)):
        im = Image.open(f'{FR}/{name}/{f:04d}.png').convert('L')
        x = min(max(cx - 445, 0), W - 890)
        im.crop((x, 0, x + 890, H)).resize((800, 600), Image.LANCZOS).save(f'media/film-{name}.jpg', quality=82, optimize=True, progressive=True)


if __name__ == '__main__':
    from multiprocessing import Pool
    what = sys.argv[1]
    if '--at' in sys.argv:
        out = sys.argv[sys.argv.index('--out') + 1]
        os.makedirs(out, exist_ok=True)
        for t in sys.argv[sys.argv.index('--at') + 1].split(','):
            Image.fromarray(frame(round(float(t) * FPS))).save(f'{out}/{float(t):05.1f}.png')
        sys.exit()
    with Pool(4) as pool:
        if what == 'hero':
            encode((1920, 1080), 'media/hero.mp4', pool.imap(hero_frame, range(288), 4), 20)
            Image.fromarray(hero_frame(0)).save('media/hero.jpg', quality=84, optimize=True, progressive=True)
        else:
            import score
            score.score([(s, SCENES[k][1] - X) for k, s in enumerate(starts)], TOTAL, '/tmp/film/score.wav')
            encode((W, H), 'media/film.mp4', pool.imap(frame, range(round(TOTAL * FPS)), 4), 23, '/tmp/film/score.wav')
            Image.fromarray(frame(round((starts[7] + 4.4) * FPS))).save('media/film.jpg', quality=84, optimize=True, progressive=True)
            stills()
