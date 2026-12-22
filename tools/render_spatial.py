"""Render media/spatial.mp4: a seamless loop of a glossy blob morphing between
solid, lava, ferrofluid and liquid states over a mirrored kaleidoscope.
Needs numpy and ffmpeg. Run from repo root:
  python3 tools/render_spatial.py            # full video
  python3 tools/render_spatial.py --still 4  # one PNG frame at t=4s
"""
import sys, subprocess, math
import numpy as np

W, H, FPS, T = 1280, 720, 24, 16.0     # T = loop length in seconds
R0 = 0.30 * H                           # base blob radius (px)
CX, CY = W / 2, H / 2
TAU = 2 * math.pi

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
dx, dy = xx - CX, yy - CY
dist = np.hypot(dx, dy)
ang = np.arctan2(dy, dx)

# ---------- kaleidoscope background ----------
rng = np.random.default_rng(11)
K = 70
kr = rng.uniform(0.08, 0.95, K) * H * 0.75       # radius of each dot from centre
ka = rng.uniform(0, TAU / 12, K)                  # angle inside the wedge
ks = rng.uniform(2.5, 14, K)                        # size (sigma, px)
kb = rng.uniform(0.12, 0.55, K)                   # brightness
kw = rng.integers(1, 3, K)                        # orbit speed (whole cycles per loop)
kp = rng.uniform(0, TAU, K)
ko = rng.uniform(10, 60, K)                       # orbit radius (px)
kstreak = rng.random(K) < 0.3                     # some are long streaks

def kaleido(t):
    ph = TAU * t / T
    a = np.mod(ang + ph / 6, TAU / 6)            # 6-fold rotation, rotates 1/6 turn per loop (seamless)
    a = np.where(a > TAU / 12, TAU / 6 - a, a)    # mirror -> 12 wedges
    u, v = dist * np.cos(a), dist * np.sin(a)
    img = np.zeros((H, W), np.float32)
    for i in range(K):
        r = kr[i] + ko[i] * math.sin(kw[i] * ph + kp[i])
        th = ka[i] + 0.08 * math.cos(kw[i] * ph + kp[i])
        px, py = r * math.cos(th), r * math.sin(th)
        if kstreak[i]:
            d2 = ((u - px) / (ks[i] * 3.5)) ** 2 + ((v - py) / (ks[i] * 0.45)) ** 2
        else:
            d2 = ((u - px) ** 2 + (v - py) ** 2) / ks[i] ** 2
        img += kb[i] * np.exp(-0.5 * d2)
    img *= 0.6
    img *= np.clip(1.15 - dist / (0.62 * W), 0, 1) ** 1.4          # vignette
    img *= np.clip((dist - R0 * 0.9) / (R0 * 1.1), 0.12, 1)        # calm zone behind blob
    return img

# ---------- blob shape ----------
def wts(t):
    """Smooth weights for solid, lava, ferro, liquid across the loop."""
    p = (t / T) * 4
    w = []
    for k in range(4):
        d = (p - k + 2) % 4 - 2                    # distance to state centre in [-2,2)
        w.append(0.5 + 0.5 * math.cos(math.pi * min(abs(d) / 1.15, 1)) if abs(d) < 1.15 else 0.0)
    s = sum(w)
    return [x / s for x in w]

def radius(theta, t, w):
    """Smooth body outline (no spikes)."""
    ph = TAU * t / T
    solid = 1 + 0.015 * np.sin(3 * theta + ph)
    lava = (1 + 0.17 * np.sin(2 * theta + 0.6 + ph) + 0.11 * np.sin(3 * theta + 2.1 - 2 * ph)
            + 0.05 * np.sin(5 * theta + 3 * ph))
    ferro = 0.9 + 0.03 * np.sin(4 * theta - ph)
    liquid = 1 + 0.36 * np.clip(np.cos(theta - math.pi / 2), 0, 1) ** 9 + 0.06 * np.sin(2 * theta + ph)
    return w[0] * solid + w[1] * lava + w[2] * ferro + w[3] * liquid

def spikes(theta, t, w):
    """Length of rim spikes (fraction of R0) and their angular profile."""
    ph = TAU * t / T
    sp = 0.5 + 0.5 * np.cos(21 * (theta - ph / 21))
    prof = sp ** 30
    return w[2] ** 2 * 0.42 * prof, prof

# ferrofluid surface spikes: directions on a sphere
NS = 260
gi = np.arange(NS) + 0.5
phi = np.arccos(1 - 2 * gi / NS)
gth = math.pi * (1 + 5 ** 0.5) * gi
SD = np.stack([np.cos(gth) * np.sin(phi), np.sin(gth) * np.sin(phi), np.cos(phi)], 1).astype(np.float32)

def env(rx, ry, rz):
    """Studio environment: soft key box, strip lights, dark floor."""
    sky = 0.012 + 0.05 * np.clip(-ry, 0, 1)
    key = np.exp(-(((rx + 0.45) / 0.22) ** 2 + ((ry + 0.55) / 0.16) ** 2) ** 2) * 2.4
    strip = np.exp(-((rx - 0.62) / 0.05) ** 2) * np.clip(-ry + 0.4, 0, 1) * 0.9
    rim = np.exp(-((ry - 0.05) / 0.18) ** 2) * 0.12
    floor = np.where(ry > 0.2, 0.02, 0)
    return sky + key + strip + rim + floor - floor * 0

def frame(t):
    w = wts(t)
    ph = TAU * t / T
    bob = 10 * math.sin(ph)
    ddx, ddy = dx, dy - bob
    d = np.hypot(ddx, ddy)
    th = np.arctan2(ddy, ddx)
    rb = R0 * radius(th, t, w)
    ext, prof = spikes(th, t, w)
    ext = ext * R0
    rho = d / rb
    inside = rho < 1.02
    core = np.sqrt(np.clip(1 - rho ** 2, 0, 1))
    hz = core * (1 + (rb / R0 - 1) * np.clip(rho, 0, 1) ** 2)        # no cusp at the centre
    # rim spikes: cones standing out from the body edge
    sl = np.clip((d - rb * 0.86) / np.maximum(ext + rb * 0.14, 1e-3), 0, 1)
    spk = np.where(ext > 2.5, (1 - sl) * 0.42 * np.sqrt(np.clip(prof, 0, 1)) * (d > rb * 0.86), 0)
    hz = np.maximum(hz, spk)
    hgt = core
    rr = rb + ext
    # base sphere normal for spike lattice
    nx, ny = ddx / R0, ddy / R0
    nz = np.sqrt(np.clip(1 - nx ** 2 - ny ** 2, 0, 1))
    if w[2] > 0.04:
        c, s = math.cos(ph), math.sin(ph)
        sd = SD @ np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], np.float32).T
        m = inside & (nz > 0)
        dots = (nx[m, None] * sd[:, 0] + ny[m, None] * sd[:, 1] + nz[m, None] * sd[:, 2])
        bump = (np.clip((dots - 0.975) / 0.025, 0, 1) ** 1.6).sum(1)
        hz[m] += w[2] ** 2 * 0.32 * bump * nz[m]
    gy, gx = np.gradient(hz * R0)
    n = np.stack([-gx, -gy, np.ones_like(gx)], 0)
    n /= np.linalg.norm(n, axis=0, keepdims=True)
    # reflection of view (0,0,1)
    rx, ry, rz = 2 * n[2] * n[0], 2 * n[2] * n[1], 2 * n[2] * n[2] - 1
    ndv = np.clip(n[2], 0, 1)
    dark = w[2]                                        # ferrofluid: black glass; others: liquid chrome
    bg = kaleido(t)
    ix = np.clip((CX + 0.27 * W + rx * W * 0.3).astype(np.int32), 0, W - 1)
    iy = np.clip((CY - 0.2 * H + ry * H * 0.55).astype(np.int32), 0, H - 1)
    refl = env(rx, ry, rz) + 1.3 * bg[iy, ix]
    f0 = 0.65 * (1 - dark) + 0.05 * dark
    fres = f0 + (1 - f0) * (1 - ndv) ** 5
    ldir = np.array([-0.5, -0.6, 0.62]); ldir /= np.linalg.norm(ldir)
    lam = np.clip(n[0] * ldir[0] + n[1] * ldir[1] + n[2] * ldir[2], 0, 1)
    diffuse = (0.10 * (1 - dark) + 0.015) * (0.2 + 0.8 * lam)
    col = diffuse * (1 - fres) + refl * fres * (1.0 - 0.25 * dark)
    col += 1.2 * (np.clip(rx * ldir[0] + ry * ldir[1] + rz * ldir[2], 0, 1) ** 160)
    # anti-aliased edge
    edge = np.clip(np.maximum((rb - d), np.where(ext > 2.5, (rb + ext * (1 - 0) - d) * 0 + (spk > 0.004) * 2 - 1, -9)) / 1.2 + 0.5, 0, 1)
    out = bg * (1 - edge) + col * edge
    return np.clip(out, 0, 1)

def to8(img):
    g = np.clip(img, 0, 1) ** (1 / 2.2)
    return (g * 255 + 0.5).astype(np.uint8)

def _render(i):
    return to8(frame(i / FPS))

if __name__ == '__main__':
    if '--still' in sys.argv:
        t = float(sys.argv[sys.argv.index('--still') + 1])
        from PIL import Image
        Image.fromarray(to8(frame(t))).save(f'/tmp/spatial_{t:g}.png')
        sys.exit()
    from multiprocessing import Pool
    from PIL import Image
    n = int(T * FPS)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'gray', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '24', '-pix_fmt', 'yuv420p',
                           '-movflags', '+faststart', 'media/spatial.mp4'], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for i, fr in enumerate(pool.imap(_render, range(n), chunksize=2)):
            ff.stdin.write(fr.tobytes())
            if i == 0:
                Image.fromarray(fr).save('media/spatial.jpg', quality=82)
    ff.stdin.close(); ff.wait()
