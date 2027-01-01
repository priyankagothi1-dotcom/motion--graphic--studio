"""Scenes 1-2 (film 0-13.3 s). Identical to preview.py for the first 10 s so those frames are reused."""
from preview import *
import preview as _p
DUR, T0 = 13.34, 0.0
CARDS = [(i, i * BAY, -.38, 0) for i in range(4)]
def state(t):
    q = _p.state(min(t, 10.)) if t <= 10 else _p.state(10.)
    if t > 10:
        x, y, z = q['cam']; r = _p
        # undo the clamp: keep drifting exactly as preview.state would have, then travel on to peacock blue
        x = BAY * (2 + ss(10.0, 11.95, t)) + .09 * (1 - 1 + ss(8.2, 10.8, t) + 0 - .5) + .05 * ss(11.3, 14, t)
        y = -9.7 + 5.05 + .10 + .30 * (ss(8.7, 11.2, t) - ss(10.3, 11.9, t) + ss(11.4, 13.9, t))
        q = dict(q, cam=(x, y, z), focus=abs(-.38 - y))
    return q
