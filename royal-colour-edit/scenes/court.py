"""Scene 3 (film 12.7-19.3 s): sunlit courtyard. Lime by the jharokha, through an ivory curtain, mustard under the arch."""
from preview import ss
FPS, DUR, BAYS, SET, KEY, FG_SOFT, T0 = 30, 6.64, 0, 'court', 5, -1, 12.7
CARDS = [(4, .33, -.55, 0), (5, 2.7, -.38, 0)]
def state(t):
    m = ss(2.5, 4.15, t); x = -.20 + .16 * ss(-1, 3., t) + 2.72 * m + .06 * ss(3.8, 7.2, t)
    y = -4.62 + .26 * ss(-.5, 2.9, t) - .16 * ss(2.3, 3.6, t) + .26 * ss(3.7, 7., t); cy = -.55 + .17 * m
    return dict(cam=(x, y, 1.20), lens=51.5 + 4.5 * m, shift=-.045, focus=cy - y, door=0, fstop=2.4)
