"""Scene 4 (film 18.7-25 s): through one archway to lavender, past her and through the second to deep teal."""
from preview import ss
FPS, DUR, BAYS, SET, KEY, FG_SOFT, T0 = 30, 6.34, 0, 'arches', 4, -1, 18.7
CARDS = [(7, .75, 4.22, 0), (6, -.55, 0., 0)]          # far to near
def state(t):
    a, b = ss(-.6, 2.1, t), ss(2.75, 5.0, t)
    x = .10 - .40 * a + 1.04 * ss(2.6, 4.3, t) + .03 * ss(4, 7, t); y = -6.5 + 2.2 * a + .12 * ss(1.5, 3.2, t) + 4.05 * b + .22 * ss(4.6, 7.2, t)
    f0, f1 = -y, 4.22 - y; r = ss(2.55, 3.5, t)
    return dict(cam=(x, y, 1.21), lens=46 + 10 * a, shift=-.045, focus=f0 * (1 - r) + f1 * r, door=0, fstop=2.4)
