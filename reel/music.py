"""Original synthwave/trap-ish soundtrack for the reel, synthesised from scratch.
120 BPM, A minor, 18 s. Hits land on the video's cuts at 3, 6, 9, 12 and 15 s.
Usage: python3 music.py out.wav
"""
import sys, wave
import numpy as np

SR, DUR, BPM = 44100, 18.0, 120
BEAT = 60 / BPM
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(4)
L = np.zeros(N); Rr = np.zeros(N)
CUTS = [3, 6, 9, 12, 15]


def place(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N: return
    seg = sig[: N - i] * gain
    L[i:i + len(seg)] += seg * np.sqrt(0.5 * (1 - pan)) * 1.414
    Rr[i:i + len(seg)] += seg * np.sqrt(0.5 * (1 + pan)) * 1.414


def lowpass(x, fc):
    """One-pole lowpass; fc may be a scalar or per-sample array."""
    fc = np.broadcast_to(np.asarray(fc, float), x.shape)
    a = 1 - np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)):
        acc += a[i] * (x[i] - acc); y[i] = acc
    return y


def env(n, a, d):
    k = np.arange(n) / SR
    return np.minimum(1, k / max(a, 1e-4)) * np.exp(-k / d)


def note_hz(n):  # MIDI -> Hz
    return 440 * 2 ** ((n - 69) / 12)


def saw(f, n, detune=0.0):
    k = np.arange(n) / SR
    out = np.zeros(n)
    for d in (-detune, 0, detune):
        ph = (k * f * (1 + d)) % 1
        out += 2 * ph - 1
    return out / 3

# ---- drums ----
def kick():
    n = int(0.45 * SR); k = np.arange(n) / SR
    f = 45 + 110 * np.exp(-k * 28)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-k * 7)
    s += rng.standard_normal(n) * np.exp(-k * 300) * 0.3
    return np.tanh(s * 1.8)

def clap():
    n = int(0.3 * SR); k = np.arange(n) / SR
    nz = rng.standard_normal(n); nz = nz - lowpass(nz, 1200)
    e = np.exp(-k * 18) + 0.6 * np.exp(-((k - 0.012) % 0.011) * 400) * (k < 0.035)
    return nz * e * 0.6 + np.sin(2 * np.pi * 190 * k) * np.exp(-k * 30) * 0.3

def hat(open_=False):
    n = int((0.18 if open_ else 0.05) * SR); k = np.arange(n) / SR
    nz = rng.standard_normal(n); nz = nz - lowpass(nz, 7000)
    return nz * np.exp(-k * (14 if open_ else 70)) * 0.35

def impact():
    n = int(2.2 * SR); k = np.arange(n) / SR
    boom = np.sin(2 * np.pi * np.cumsum(38 + 80 * np.exp(-k * 9)) / SR) * np.exp(-k * 2.2)
    nz = rng.standard_normal(n); crash = (nz - lowpass(nz, 3000)) * np.exp(-k * 2.8) * 0.35
    return np.tanh(boom * 1.6) * 0.9 + crash

def whoosh(length=0.45):
    n = int(length * SR); k = np.arange(n) / SR
    nz = rng.standard_normal(n)
    sweep = lowpass(nz, 300 + 9000 * (k / length) ** 2)
    return sweep * (k / length) ** 2 * 0.8

def riser(length):
    n = int(length * SR); k = np.arange(n) / SR; p = k / length
    nz = rng.standard_normal(n); nz = lowpass(nz, 400 + 10000 * p ** 2)
    tone = saw(220 * 2 ** (p * 2), n, 0.01) * 0.25
    return (nz * 0.6 + tone) * p ** 2

KICK, CLAP, HAT, OHAT, IMPACT = kick(), clap(), hat(), hat(True), impact()

# ---- harmony: Am - F - C - G, one chord per bar (2 s) ----
CHORDS = [[57, 60, 64], [53, 57, 60], [48, 55, 60], [55, 59, 62]]
ROOTS = [45, 41, 48, 43]
BAR = 4 * BEAT

pad = np.zeros(N)
for b in range(int(DUR / BAR) + 1):
    t0 = b * BAR; n = int(BAR * SR) + int(0.3 * SR)
    seg = sum(saw(note_hz(m), n, 0.006) for m in CHORDS[b % 4]) / 3
    k = np.arange(n) / SR
    seg *= np.minimum(1, k / 0.25) * np.minimum(1, np.maximum(0, (BAR + 0.3 - k) / 0.3))
    i = int(t0 * SR); m = min(n, N - i)
    if m > 0: pad[i:i + m] += seg[:m]
pad = lowpass(pad, 900 + 1500 * np.clip((t - 3) / 12, 0, 1))
pad_gain = np.clip(t / 2.5, 0, 1) * 0.32

bass = np.zeros(N)
for s in range(int(DUR / (BEAT / 2))):
    at = s * BEAT / 2
    if at < 3: continue
    root = ROOTS[int(at // BAR) % 4]
    n = int(BEAT / 2 * SR); k = np.arange(n) / SR
    oct_ = 12 if s % 4 == 3 else 0
    seg = saw(note_hz(root + oct_), n, 0.004) * np.exp(-k * 5) + np.sin(2 * np.pi * note_hz(root - 12) * k) * 0.8
    i = int(at * SR); bass[i:i + n] += seg[: N - i]
bass = lowpass(bass, 500)

arp = np.zeros(N)
for s in range(int(DUR / (BEAT / 4))):
    at = s * BEAT / 4
    if not (6 <= at < 14.5 or 15 <= at < 17.5): continue
    ch = CHORDS[int(at // BAR) % 4]
    m = ch[s % 3] + 12 * (1 + (s // 3) % 2)
    n = int(0.16 * SR); k = np.arange(n) / SR
    ph = (k * note_hz(m)) % 1
    seg = (np.abs(2 * ph - 1) * 2 - 1) * np.exp(-k * 22)
    i = int(at * SR); arp[i:i + n] += seg[: N - i]

# sidechain envelope from the kick pattern
duck = np.ones(N)
for b in range(int(DUR / BEAT)):
    at = b * BEAT
    if at < 3 or 14.5 <= at < 15: continue
    i = int(at * SR); n = int(BEAT * SR); k = np.arange(n) / SR
    duck[i:i + n] = np.minimum(duck[i:i + n], 1 - 0.75 * np.exp(-k * 9)[: N - i])

for sig, g, pan in ((pad * pad_gain, 1, 0), (bass, 0.55, 0), (arp, 0.12, 0)):
    s = sig * duck * g
    if sig is arp:
        place(s, 0, 1, -0.35); place(s, 0.1875, 0.5, 0.45)   # ping-pong delay
    else:
        place(s, 0, 1, pan)

# drums
for b in range(int(DUR / BEAT)):
    at = b * BEAT
    if at < 3 or 14.5 <= at < 15 or at >= 17.5: continue
    place(KICK, at, 0.95)
    if b % 2 == 1: place(CLAP, at, 0.55, 0.1); place(CLAP, at + 0.03, 0.2, -0.3)
for s in range(int(DUR / (BEAT / 4))):
    at = s * BEAT / 4
    if at < 3 or 14.5 <= at < 15 or at >= 17.5: continue
    if s % 2 == 1: place(OHAT if s % 8 == 5 else HAT, at, 0.5, 0.3)
    elif at >= 6 and s % 4 == 2: place(HAT, at, 0.3, -0.3)
# snare roll build into the drop
for j, at in enumerate(np.arange(14.0, 15.0, BEAT / 4).tolist() + np.arange(14.5, 15.0, BEAT / 8).tolist()):
    place(CLAP, at, 0.15 + 0.4 * (at - 14) , 0)

# transitions
place(IMPACT, 0.0, 0.5)
for c in CUTS:
    place(whoosh(), c - 0.45, 0.5, 0)
    place(IMPACT, c, 1.0 if c == 15 else 0.75)
place(riser(3.0), 0.0, 0.25)
place(riser(1.0), 14.0, 0.5)
place(KICK, 17.5, 1.0); place(IMPACT, 17.5, 0.6)

# simple stereo room
for d, g in ((0.031, 0.25), (0.047, 0.2), (0.083, 0.15), (0.127, 0.1)):
    k = int(d * SR)
    L[k:] += Rr[:-k] * g; Rr[k:] += L[:-k] * g * 0.9

mix = np.stack([L, Rr], 1)
fade = np.clip((DUR - t) / 0.6, 0, 1)[:, None]
mix = np.tanh(mix / np.max(np.abs(mix)) * 1.5) * fade
mix /= np.max(np.abs(mix)) / 0.93
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
print('wrote', sys.argv[1])
