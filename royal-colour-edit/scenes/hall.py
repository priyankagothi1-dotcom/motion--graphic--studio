"""Scene 6 (film 30-38 s): all eight sarees in a two-tier hall. Along the lower row, up, back along the upper row, grand pullback."""
from preview import ss
FPS, DUR, BAYS, SET, KEY, FG_SOFT, T0 = 30, 8.04, 0, 'hall', 5, None, 30.0
T = 2.80
CARDS = [(i, (i - 1.5), -.40, 0) for i in range(4)] + [(i + 4, (i - 1.5), -.40, T) for i in range(4)]
def lin(a, b, t):   # eased ends, constant glide in the middle
    u = min(1, max(0, (t - a) / (b - a))); e = .22
    return (u * u / (2 * e) if u < e else (u - e / 2 if u < 1 - e else 1 - e - (1 - u) ** 2 / (2 * e) + e / 2 - e / 2)) / (1 - e) if u < 1 else 1.
def state(t):
    x = -1.32 + 2.64 * lin(-.25, 2.35, t) - 2.64 * lin(2.45, 4.9, t); up = ss(1.95, 3.1, t); p = ss(4.3, 7.1, t)
    x = x * (1 - p) + .075 * p; y = -4.35 - 8.3 * p - .25 * ss(6.2, 9.2, t); z = (1.16 + T * up) * (1 - p) + 2.98 * p
    return dict(cam=(x, y, z), lens=56 + 1 * p, shift=-.045 * (1 - p), focus=-.40 - y, door=0, fstop=2.4 + 3 * p)
