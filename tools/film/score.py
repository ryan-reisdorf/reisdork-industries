"""Score for the launch film: pads, a sparse pluck line and low hits on the cuts. Writes a WAV."""
import sys, wave
import numpy as np

SR = 48000
rng = np.random.default_rng(5)


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def lowpass(x, fc):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / (1 + (f / fc) ** 4) ** .5, len(x))


def pad(notes, dur, bright):
    n = int((dur + 2.5) * SR)
    t = np.arange(n) / SR
    out = np.zeros((2, n))
    for m in notes:
        for d, side in ((-.06, 0), (.05, 1), (.0, 2)):
            f = hz(m + d)
            w = sum(np.sin(2*np.pi*f*k*t + rng.uniform(0, 6.28)) / k**1.25 for k in range(1, 9))
            for c in (0, 1):
                out[c] += w * (1 if side in (c, 2) else .25)
    env = np.clip(t / 1.6, 0, 1) ** 1.5 * np.clip((dur + 2.5 - t) / 2.5, 0, 1) ** 1.5
    return np.stack([lowpass(o, bright) for o in out]) * env / len(notes)


def pluck(m, vel):
    t = np.arange(int(2.2 * SR)) / SR
    f = hz(m)
    y = sum(a * np.sin(2*np.pi*f*k*(1 + .0004*k*k)*t) * np.exp(-t * (2.2 + 1.7*k)) for k, a in ((1, 1), (2, .42), (3, .16), (4, .08), (6, .03)))
    return y * np.clip(t / .004, 0, 1) * vel


def hit(vel):
    t = np.arange(int(3.5 * SR)) / SR
    y = np.sin(2*np.pi*(36*t + 22*(1 - np.exp(-t*9))/9)) * np.exp(-t * 1.7)
    return (y + lowpass(rng.normal(0, 1, len(t)), 320) * np.exp(-t*7) * .8) * vel * np.clip(t / .003, 0, 1)


def riser(dur, vel):
    n = int(dur * SR)
    x = rng.normal(0, 1, n)
    e = np.linspace(0, 1, n) ** 3
    return (lowpass(x, 900) * (1-e) + lowpass(x, 3500) * e) * e * vel


def score(cuts, total, path):
    """cuts: [(start, length, chord root group)]"""
    N = int((total + 4) * SR)
    dry, wet = np.zeros((2, N)), np.zeros((2, N))

    def put(buf, y, at, pan=.5):
        i = int(at * SR)
        if y.ndim == 1:
            y = np.stack([y * np.cos(pan*np.pi/2), y * np.sin(pan*np.pi/2)]) * 1.41
        k = min(y.shape[1], N - i)
        if k > 0:
            buf[:, i:i+k] += y[:, :k]

    chords = [(38, 57, 62, 64), (38, 57, 62, 66), (35, 57, 62, 66), (43, 59, 62, 66), (45, 57, 61, 64),
              (35, 54, 62, 66), (40, 55, 59, 62), (43, 59, 62, 69), (38, 57, 62, 66)]
    for i, (s, l) in enumerate(cuts):
        ch = chords[i]
        y = pad(ch, l, [500, 800, 950, 1000, 1200, 1300, 480, 1700, 1000][i]) * [.5, .7, .75, .8, .85, .9, .9, 1.1, .8][i]
        put(dry, y * .3, max(0, s - .4))
        put(wet, y * .3, max(0, s - .4))
        if i:
            h = hit(.9 if i in (1, 6, 7, 8) else .55)
            put(dry, h, s)
            put(wet, h * .4, s)
        if 1 <= i <= 5 or i in (7, 8):
            tones = [ch[1]+12, ch[3]+12, ch[2]+24, ch[3]+12, ch[2]+12, ch[1]+24, ch[3]+12, ch[2]+24]
            step = .5 if i in (1, 8) else .25
            for k in range(int(l / step)):
                if i == 8 and k % 2:
                    continue
                v = (.34 if k % 4 == 0 else .20) * (1 + .1*i) * (1 - .8*k*step/l if i == 8 else 1)
                p = pluck(tones[(k*(1 if step == .25 else 2)) % 8], v)
                pan = .5 + .28 * np.sin(k * 1.3)
                put(dry, p * .7, s + k*step, pan)
                put(wet, p, s + k*step, 1 - pan)
    put(dry, riser(1.6, .5), cuts[1][0] - 1.6)
    put(wet, riser(3.0, .7), cuts[7][0] - 3.0)
    # hall: decaying stereo noise
    n = int(3.2 * SR)
    t = np.arange(n) / SR
    L = 2 ** int(np.ceil(np.log2(N + n)))
    for c in (0, 1):
        ir = lowpass(rng.normal(0, 1, n), 4200) * np.exp(-t * 2.1) * np.clip(t / .02, 0, 1)
        ir /= np.sqrt((ir ** 2).sum())
        dry[c] += .55 * np.fft.irfft(np.fft.rfft(wet[c], L) * np.fft.rfft(ir, L), L)[:N]
    y = dry[:, :int(total * SR)]
    y *= np.clip((total - np.arange(y.shape[1]) / SR) / 2.5, 0, 1)
    y = np.tanh(y / np.percentile(np.abs(y), 99.8) * .8)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((y.T * 32000).astype('<i2').tobytes())
