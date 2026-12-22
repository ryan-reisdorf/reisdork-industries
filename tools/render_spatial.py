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
    img *= 0.42
    img *= np.clip(1.15 - dist / (0.62 * W), 0, 1) ** 1.4          # vignette
    img *= np.clip((dist - R0 * 0.95) / (R0 * 1.4), 0.03, 1) ** 1.3        # calm zone behind blob
    return img

# ---------- blob shape ----------
def wts(t):
    """Smooth weights for solid, lava, ferro, liquid across the loop."""
    p = (t / T) * 4
    w = []
    for k in range(4):
        d = (p - k + 2) % 4 - 2                    # distance to state centre in [-2,2)
        x = min(abs(d) / 1.45, 1.0)
        w.append((0.5 + 0.5 * math.cos(math.pi * x)) ** 1.5)       # wide, soft overlap between states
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
    tr = 1 - max(w)                                                # 0 in a pure state, peaks mid-transition
    ripple = tr * (0.05 * np.sin(5 * theta - 4 * ph) + 0.03 * np.sin(8 * theta + 6 * ph))
    return w[0] * solid + w[1] * lava + w[2] * ferro + w[3] * liquid + ripple

# ferrofluid surface spikes: directions on a sphere
NS = 150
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

def cones(t, wf, ox, oy, bob, zb, nb, al):
    """Ferrofluid: ray-traced cones standing on the body (orthographic view down -z)."""
    ph = TAU * t / T
    c, s = math.cos(ph), math.sin(ph)
    sd = SD @ np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], np.float32).T
    th = np.arctan2(sd[:, 1], sd[:, 0])
    for k in np.nonzero(sd[:, 2] > -0.45)[0]:
        a = sd[k].astype(np.float64)
        rk = R0 * float(radius(np.array([th[k]]), t, WK)[0])
        g = min(max((wf - 0.35 * (a[1] + 1) / 2) / 0.65, 0.0), 1.0)    # spikes rise in a sweep from the top
        g = g * g * (3 - 2 * g)
        hk = rk * g * (0.40 + 0.06 * math.sin(7 * k + ph))
        if hk < 1.5:
            continue
        rbase = 0.22 * rk
        B = a * rk * 0.90
        P = a * (rk + hk)
        Lc = np.linalg.norm(P - B)
        c2 = Lc ** 2 / (Lc ** 2 + rbase ** 2)                      # cos^2 of half-angle
        x0 = int(max(0, math.floor(CX + min(B[0], P[0]) - rbase - ox - 2)))
        x1 = int(min(W, math.ceil(CX + max(B[0], P[0]) + rbase - ox + 2)))
        y0 = int(max(0, math.floor(CY + bob + min(B[1], P[1]) - rbase - oy - 2)))
        y1 = int(min(H, math.ceil(CY + bob + max(B[1], P[1]) + rbase - oy + 2)))
        if x0 >= x1 or y0 >= y1:
            continue
        X = xx[y0:y1, x0:x1] + ox - CX
        Y = yy[y0:y1, x0:x1] + oy - CY - bob
        vx, vy = X - P[0], Y - P[1]
        da = vx * a[0] + vy * a[1]
        qa = a[2] ** 2 - c2
        qb = 2 * da * a[2]
        qc = da ** 2 - c2 * (vx ** 2 + vy ** 2)
        if abs(qa) < 1e-6:
            qa = -1e-6
        disc = qb ** 2 - 4 * qa * qc
        ok = disc >= 0
        sq = np.sqrt(np.where(ok, disc, 0))
        best = np.full(X.shape, -np.inf, np.float32)
        for u in ((-qb + sq) / (2 * qa), (-qb - sq) / (2 * qa)):
            sproj = -(da + u * a[2])                                 # distance from apex along the axis
            good = ok & (sproj >= 0) & (sproj <= Lc)
            best = np.where(good & (u > best), u, best)
        z = (P[2] + best).astype(np.float32)
        zs = zb[y0:y1, x0:x1]
        hc = np.isfinite(best)
        if not hc.any():
            continue
        both = hc & np.isfinite(zs)
        kf = 0.07 * rk                                               # fillet: smooth union with the body
        hh = np.clip(0.5 + 0.5 * (z - np.where(both, zs, 0)) / kf, 0, 1)
        with np.errstate(invalid='ignore'):
            sm = zs + (z - zs) * hh + kf * hh * (1 - hh)
        zs[:] = np.where(both, sm, np.where(hc, np.maximum(z, np.where(np.isfinite(zs), zs, -np.inf)), zs))
        al[y0:y1, x0:x1][hc] = 1.0
    # normals from the combined depth where it is continuous; analytic body normals elsewhere
    fin = np.isfinite(zb)
    zf = np.where(fin, zb, -1e6)
    def onesided(ax):
        f = np.roll(zf, -1, ax) - zf
        b = zf - np.roll(zf, 1, ax)
        return np.where(np.abs(f) < np.abs(b), f, b)                # edge-aware: never difference across a step
    gx, gy = onesided(1), onesided(0)
    okn = fin & (np.abs(gx) < 1e3) & (np.abs(gy) < 1e3)
    ng = np.stack([-gx, -gy, np.ones_like(gx)], 0)
    ng /= np.linalg.norm(ng, axis=0, keepdims=True)
    nb[:] = np.where(okn, ng, nb)

WK = None

def shade(n, t, bg, dark):
    rx, ry, rz = 2 * n[2] * n[0], 2 * n[2] * n[1], 2 * n[2] * n[2] - 1
    ndv = np.clip(n[2], 0, 1)
    ix = np.clip((CX + 0.27 * W + rx * W * 0.3).astype(np.int32), 0, W - 1)
    iy = np.clip((CY - 0.2 * H + ry * H * 0.55).astype(np.int32), 0, H - 1)
    refl = env(rx, ry, rz) + 1.9 * bg[iy, ix]
    f0 = 0.65 * (1 - dark) + 0.06 * dark
    fres = f0 + (1 - f0) * (1 - ndv) ** 5
    ldir = np.array([-0.5, -0.6, 0.62]); ldir /= np.linalg.norm(ldir)
    lam = np.clip(n[0] * ldir[0] + n[1] * ldir[1] + n[2] * ldir[2], 0, 1)
    diffuse = (0.10 * (1 - dark) + 0.012) * (0.2 + 0.8 * lam)
    col = diffuse * (1 - fres) + refl * fres * (1.0 - 0.5 * dark)
    col += (1.2 + 0.6 * dark) * (np.clip(rx * ldir[0] + ry * ldir[1] + rz * ldir[2], 0, 1) ** 160)
    col += 0.6 * (1 - 0.65 * dark) * (1 - ndv) ** 6                          # white rim light separates the silhouette
    return col

def frame(t):
    global WK
    w = wts(t)
    WK = w
    ph = TAU * t / T
    bob = 10 * math.sin(ph)
    bg = kaleido(t)
    wf = w[2] ** 1.5
    offs = [(-0.25, -0.25), (0.25, -0.25), (-0.25, 0.25), (0.25, 0.25)] if wf > 0.01 else [(0.0, 0.0)]
    out = np.zeros((H, W), np.float32)
    for ox, oy in offs:
        ddx, ddy = dx + ox, dy + oy - bob
        d = np.hypot(ddx, ddy)
        th = np.arctan2(ddy, ddx)
        rb = R0 * radius(th, t, w)
        rho = d / rb
        core = np.sqrt(np.clip(1 - rho ** 2, 0, 1))
        hz = core * (1 + (rb / R0 - 1) * np.clip(rho, 0, 1) ** 2) * R0     # no cusp at the centre
        gy, gx = np.gradient(hz)
        n = np.stack([-gx, -gy, np.ones_like(gx)], 0)
        n /= np.linalg.norm(n, axis=0, keepdims=True)
        al = np.clip((rb - d) / 1.2 + 0.5, 0, 1)
        if wf > 0.01:
            zb = np.where(d < rb, hz, -np.inf).astype(np.float32)
            cones(t, wf, ox, oy, bob, zb, n, al)
        col = shade(n, t, bg, w[2])
        out += bg * (1 - al) + col * al
    return np.clip(out / len(offs), 0, 1)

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
