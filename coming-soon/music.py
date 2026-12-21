"""Original soundtrack for the Nothing More coming-soon reel, synthesised from scratch
(royalty-free). Warm and playful: kalimba, soft kick, snaps, shaker, pad and bass.
100 BPM, D major, I-vi-IV-V, 14.4 s. Scene cuts land on the bar lines (2.4, 4.8, 7.2, 9.6 s).
Usage: python3 music.py out.wav
"""
import sys, wave
import numpy as np

SR, DUR, BPM = 44100, 14.4, 100
BEAT = 60 / BPM
BAR = 4 * BEAT
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(7)
L = np.zeros(N); Rr = np.zeros(N)


def place(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N or i + len(sig) <= 0: return
    seg = sig[: N - i] * gain
    L[i:i + len(seg)] += seg * np.sqrt(0.5 * (1 - pan)) * 1.414
    Rr[i:i + len(seg)] += seg * np.sqrt(0.5 * (1 + pan)) * 1.414


def lowpass(x, fc):
    """Two cascaded one-pole lowpasses via FFT-free recursion (scalar cutoff)."""
    a = 1 - np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)):
        acc += a * (x[i] - acc); y[i] = acc
    return y


def hz(m): return 440 * 2 ** ((m - 69) / 12)
def k_(n): return np.arange(n) / SR


# ---- instruments ----
def kalimba(m, length=1.2):
    n = int(length * SR); k = k_(n); f = hz(m)
    s = np.sin(2 * np.pi * f * k) * np.exp(-k * 4.5)
    s += 0.35 * np.sin(2 * np.pi * f * 5.4 * k) * np.exp(-k * 22)      # tine overtone
    s += 0.15 * np.sin(2 * np.pi * f * 2 * k) * np.exp(-k * 9)
    s *= np.minimum(1, k / 0.002)
    return s

def marimba(m, length=0.8):
    n = int(length * SR); k = k_(n); f = hz(m)
    s = np.sin(2 * np.pi * f * k) * np.exp(-k * 7) + 0.25 * np.sin(2 * np.pi * f * 4 * k) * np.exp(-k * 30)
    return s * np.minimum(1, k / 0.002)

def kick():
    n = int(0.35 * SR); k = k_(n)
    f = 48 + 70 * np.exp(-k * 35)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-k * 9) * 0.9

def snap():
    n = int(0.18 * SR); k = k_(n)
    nz = rng.standard_normal(n); nz = nz - lowpass(nz, 1800)
    return nz * (np.exp(-k * 40) + 0.3 * np.exp(-k * 12)) * 0.5

def shaker():
    n = int(0.09 * SR); k = k_(n)
    nz = rng.standard_normal(n); nz = nz - lowpass(nz, 6000)
    return nz * np.minimum(1, k / 0.015) * np.exp(-k * 45) * 0.25

def whoosh(length=0.5):
    n = int(length * SR); k = k_(n); p = k / length
    nz = rng.standard_normal(n)
    lo = lowpass(nz, 900); hi = nz - lowpass(nz, 2500)
    return (lo * (1 - p) + hi * p * 0.5) * np.sin(np.pi * p) ** 2 * 0.9

def plip(f0=520):
    """Liquid drop: a fast upward pitch sweep."""
    n = int(0.22 * SR); k = k_(n)
    f = f0 * (1 + 2.2 * (1 - np.exp(-k * 30)))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-k * 22) * np.minimum(1, k / 0.002)

def pop():
    n = int(0.12 * SR); k = k_(n)
    f = 260 + 500 * np.exp(-k * 60)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-k * 35)

def ting(f=2400):
    n = int(1.2 * SR); k = k_(n)
    return (np.sin(2 * np.pi * f * k) + 0.5 * np.sin(2 * np.pi * f * 2.76 * k)) * np.exp(-k * 5) * 0.3

def swell(length=1.0):
    n = int(length * SR); k = k_(n); p = k / length
    nz = lowpass(rng.standard_normal(n), 3000)
    return nz * p ** 3 * 0.5

def bloom():
    """Soft impact for the logo: sub thump + airy noise tail."""
    n = int(2.4 * SR); k = k_(n)
    sub = np.sin(2 * np.pi * np.cumsum(40 + 50 * np.exp(-k * 10)) / SR) * np.exp(-k * 2.5)
    nz = rng.standard_normal(n); air = (nz - lowpass(nz, 4000)) * np.exp(-k * 3) * 0.12
    return sub * 0.8 + air


# ---- harmony: D - Bm - G - A ----
CHORDS = [[62, 66, 69], [59, 62, 66], [55, 59, 62], [57, 61, 64]]
ROOTS = [38, 35, 43, 45]
bars = int(np.ceil(DUR / BAR))

pad = np.zeros(N)
for b in range(bars):
    n = int((BAR + 0.4) * SR); k = k_(n)
    seg = sum(np.sin(2 * np.pi * hz(m) * k) + 0.3 * np.sin(2 * np.pi * hz(m) * 2.003 * k) for m in CHORDS[b % 4]) / 3
    seg *= np.minimum(1, k / 0.35) * np.clip((BAR + 0.4 - k) / 0.4, 0, 1)
    i = int(b * BAR * SR); m = min(n, N - i)
    if m > 0: pad[i:i + m] += seg[:m]
place(pad, 0, 0.12)

# bass: root on beats 1 and 3 (from bar 2), soft sine
for b in range(1, bars):
    for beat in (0, 2, 3.5):
        at = b * BAR + beat * BEAT
        if at >= DUR - 0.2 or 9.0 <= at < 9.6: continue
        n = int(0.5 * SR); k = k_(n)
        s = np.sin(2 * np.pi * hz(ROOTS[b % 4]) * k) * np.minimum(1, k / 0.01) * np.exp(-k * 3)
        place(s, at, 0.55)

# kalimba melody: a bouncy pattern over each chord, an octave lift in the logo section
PATTERN = [0, 2, 1, 2, 0, 1, 2, 1]   # chord tone index per 8th note
for b in range(bars):
    ch = CHORDS[b % 4]
    for e in range(8):
        at = b * BAR + e * BEAT / 2
        if at >= DUR - 0.3 or 9.1 <= at < 9.6: continue
        if b == 0 and e < 2: continue
        m = ch[PATTERN[e]] + 12 + (12 if b >= 4 and e % 4 == 3 else 0)
        place(kalimba(m), at, 0.32 if e % 2 == 0 else 0.22, -0.3 if e % 2 else 0.3)

# drums: kick on 1 and 3, snaps on 2 and 4, shaker 8ths; drop out just before the logo
for b in range(bars):
    for beat in range(4):
        at = b * BAR + beat * BEAT
        if at >= DUR - 0.5 or 9.0 <= at < 9.6: continue
        if beat in (0, 2) and at >= BAR * 0.5: place(kick(), at, 0.9)
        if beat in (1, 3) and at >= BAR: place(snap(), at, 0.55, 0.15)
    for e in range(8):
        at = b * BAR + e * BEAT / 2
        if at < BAR or at >= DUR - 0.5 or 9.0 <= at < 9.6: continue
        place(shaker(), at + 0.012, 0.8 if e % 2 else 0.5, 0.4)

# ---- sound design synced to the picture ----
for c in (2.4, 4.8, 7.2):
    place(whoosh(0.45), c - 0.4, 0.5)
place(swell(1.0), 8.6, 0.6)
place(whoosh(0.6), 9.1, 0.6)
place(kalimba(62 - 12, 1.2), 0.0, 0.25)
place(plip(560), 2.4 + 0.7, 0.55, -0.1)          # oil drop hits the pool
place(plip(700), 2.4 + 1.75, 0.4, 0.15)
place(pop(), 4.82, 0.5)                          # jar pops in
place(ting(2600), 4.8 + 0.4, 0.35, 0.3)          # lid lifts off
place(pop(), 7.22, 0.5)                          # bottle pops in
place(bloom(), 9.6, 0.9)                         # logo
for j, m in enumerate([74, 78, 81, 86]):         # sparkle as the leaf appears
    place(marimba(m, 1.0), 9.75 + j * 0.07, 0.25, -0.4 + j * 0.25)
place(ting(3200), 10.7, 0.25, -0.2)              # tagline
place(pop(), 11.45, 0.35); place(pop(), 11.7, 0.35)
place(kalimba(74, 2.5), 11.7, 0.3); place(kalimba(78, 2.5), 11.7, 0.25); place(kalimba(81, 2.5), 11.7, 0.2)
place(kalimba(62, 2.5), DUR - 2.4, 0.3)

# small stereo room
for d, g in ((0.029, 0.22), (0.043, 0.18), (0.071, 0.12), (0.113, 0.08)):
    n = int(d * SR)
    L[n:] += Rr[:-n] * g; Rr[n:] += L[:-n] * g * 0.9

mix = np.stack([L, Rr], 1)
fade_in = np.clip(t / 0.05, 0, 1)[:, None]
fade_out = np.clip((DUR - t) / 0.8, 0, 1)[:, None]
mix = np.tanh(mix / np.max(np.abs(mix)) * 1.3) * fade_in * fade_out
mix /= np.max(np.abs(mix)) / 0.93
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
print('wrote', sys.argv[1])
