"""Cut the customer films from rendered frames and voice lines: media/story-*.mp4, posters and caption cues.
Needs numpy, Pillow, soundfile, ffmpeg and Inter. Run after voice_stories.py and render_stories.py:
  FRAMES=/tmp/fr VOICE=/tmp/kok python3 tools/cut_stories.py [a b c]
"""
import glob, json, os, subprocess, sys
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from build_stories import STORIES

FR, VOICE = os.environ.get('FRAMES', '/tmp/fr'), os.environ.get('VOICE', '/tmp/kok')
W, H, FPS, LEAD, CARD, SR = 1280, 720, 24, 8, 84, 24000
rng = np.random.default_rng(3)


def font(w, s):
    return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/InterDisplay-{w}.otf', s)


def load(p):
    return np.asarray(Image.open(p).convert('L'), np.float32) / 255


def interview(film, shot):
    """Speaker frames over the locked-off background."""
    k = f'{FR}/{film}{shot}'
    for f in sorted(glob.glob(f'{k}/*.png')):
        im = Image.open(f)
        if film == 'c':
            a = np.asarray(im.convert('RGBA'), np.float32) / 255
            a = a.copy(); a[..., 3] = np.asarray(im.getchannel('A').filter(ImageFilter.GaussianBlur(1)), np.float32) / 255   # calm the sampled edge
            a[..., 3] = np.clip(a[..., 3] * 1.5 - .5, 0, 1)
            bg = Image.open(f'{k}-bg/{os.path.basename(f)}').convert('L').resize(im.size, Image.BICUBIC)
            bg = np.asarray(bg, np.float32) / 255
            yield a[..., 0] * a[..., 3] + bg * (1 - a[..., 3])
        else:
            a = np.asarray(im.convert('L'), np.float32) / 255
            if 'mask' not in locals():
                plate = load(f'{k}-plate.png')
                ys, xs = np.where(a > .05)
                m = Image.new('L', im.size, 0)
                ImageDraw.Draw(m).rectangle((xs.min() + 8, max(ys.min() + 8, 0) if ys.min() else 0, xs.max() - 8, im.size[1]), fill=255)
                mask = np.asarray(m.filter(ImageFilter.GaussianBlur(3)), np.float32) / 255
            yield a * mask + plate * (1 - mask)


def shot(film, n):
    """All frames of a shot at 24 fps, 1280 x 720."""
    src = interview(film, n) if n in (1, 3) else (load(f) for f in sorted(glob.glob(f'{FR}/{film}{n}/*.png')))
    raw = b''.join((np.clip(x, 0, 1) * 255).astype(np.uint8).tobytes() for x in src)
    out = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'gray', '-s', '1024x576', '-r', '12', '-i', '-', '-vf',
        f'minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,scale={W}:{H}:flags=lanczos,unsharp=5:5:.5', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'],
        input=raw, stdout=subprocess.PIPE, check=True).stdout
    return np.frombuffer(out, np.uint8).reshape(-1, H, W)


def layer(draw):
    im = Image.new('L', (W, H), 0); draw(ImageDraw.Draw(im)); return np.asarray(im, np.float32) / 255


def grade(x):
    x = np.clip((x - .035) / .8, 0, 1)
    return x + .16 * (x - .5) * (4 * x * (1 - x))


def ease(t):
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


def cut(s):
    film = s['film']
    voice = [sf.read(f'{VOICE}/{film}{i}.wav')[0] for i in range(4)]
    left = film != 'b'                                                             # which side is free for the name
    x0 = 84 if left else 760
    def name(d):
        d.text((x0, 316), s['person'], 255, font('SemiBold', 44)); d.text((x0, 372), s['role'], 205, font('Regular', 25)); d.text((x0, 404), s['company'], 205, font('Regular', 25))
    nm = layer(name)
    ink = 1. if film != 'c' else .04
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'gray', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '22',
        '-pix_fmt', 'yuv420p', f'/tmp/story-{film}.mp4'], stdin=subprocess.PIPE)
    total, starts, cues = 0, [], []
    for n in range(1, 5):
        fr = shot(film, n); dur = len(voice[n - 1]) / SR
        need = LEAD + round(dur * FPS) + (12 if n < 4 else 26)
        fr = fr[:need]; starts.append(total / FPS + LEAD / FPS); cues.append((round(starts[-1], 3), round(starts[-1] + dur + .25, 3)))
        for i, f in enumerate(fr):
            x = grade(f.astype(np.float32) / 255)
            if n == 1:
                a = nm * ease((i - 10) / 14) * .96; x = x * (1 - a) + ink * a
                x = x * ease(i / 10)
            if n == 4: x = x * (1 - ease((i - len(fr) + 12) / 12))
            x = x + rng.normal(0, .006, (H // 2, W // 2)).repeat(2, 0).repeat(2, 1)
            enc.stdin.write((np.clip(x, 0, 1) * 255).astype(np.uint8).tobytes())
            if n == 1 and i == 44: Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8)).save(f'media/story-{film}.jpg', quality=84, optimize=True, progressive=True)
        total += len(fr)
    big = f"{s['was']}  \u2192  {s['now']}"
    def card(d):
        d.text((84, 330), big, 255, font('SemiBold', 150), anchor='ls'); d.text((90, 392), s['unit'], 200, font('Regular', 32), anchor='ls')
    def mark(d):
        d.ellipse((90, 606, 112, 628), outline=255, width=3); d.text((126, 617), s['product'][1], 255, font('SemiBold', 26), anchor='lm')
    c, k = layer(card), layer(mark)
    for i in range(CARD):
        x = c * ease((i - 6) / 14) + k * ease((i - 20) / 14)
        enc.stdin.write((np.clip(x * (1 - ease((i - CARD + 10) / 10)), 0, 1) * 255).astype(np.uint8).tobytes())
    total += CARD
    enc.stdin.close(); assert enc.wait() == 0

    # sound: voice, a quiet pad, and the room
    L = int(total / FPS * SR); t = np.arange(L) / SR; mix = np.zeros(L)
    for a, v in zip(starts, voice):
        i = int(a * SR); mix[i:i + len(v)] += v * .85 / max(.3, np.abs(v).max())
    pad = np.zeros(L); step = L / 4
    for j, ch in enumerate([(110, 164.8, 220, 329.6), (98, 146.8, 246.9, 293.7), (87.3, 130.8, 220, 261.6), (110, 164.8, 246.9, 329.6)]):
        env = np.clip(1 - np.abs(t * SR - step * (j + .5)) / (step * .95), 0, 1) ** .8
        for h, f0 in enumerate(ch):
            for det in (-.35, .35): pad += env * np.sin(2 * np.pi * (f0 + det) * t + h) / (1 + h)
    noise = rng.normal(0, 1, L + 4096); spec = np.fft.rfft(noise); fq = np.fft.rfftfreq(len(noise), 1 / SR)
    spec *= 1 / (1 + (fq / (420 if film == 'c' else 160)) ** 2); room = np.fft.irfft(spec)[:L]; room /= np.abs(room).max()
    if film == 'c': room *= .6 + .4 * np.sin(2 * np.pi * t / 6.5)
    mix = mix + pad / np.abs(pad).max() * .06 + room * (.09 if film == 'c' else .025)
    mix *= np.clip(t / .3, 0, 1) * np.clip((t[-1] - t) / 1.2, 0, 1)
    sf.write(f'/tmp/story-{film}.wav', np.clip(mix, -1, 1), SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'/tmp/story-{film}.mp4', '-i', f'/tmp/story-{film}.wav', '-c:v', 'copy', '-af', 'loudnorm=I=-17:TP=-1.5', '-ar', '48000', '-c:a', 'aac', '-b:a', '96k',
        '-movflags', '+faststart', f'media/story-{film}.mp4'], check=True)
    print(film, round(total / FPS, 1), 's')
    return cues


if __name__ == '__main__':
    p = 'tools/story-cues.json'
    cues = json.load(open(p)) if os.path.exists(p) else {}
    for s in STORIES:
        if len(sys.argv) < 2 or s['film'] in sys.argv[1:]: cues[s['film']] = cut(s)
    json.dump(cues, open(p, 'w'))
