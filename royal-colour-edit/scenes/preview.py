"""Preview shot (10 s): doors open -> bottle green -> pillar wipe -> deep purple -> pillar wipe -> wine maroon.
One unbroken camera move. State is a pure function of time so the renderer and compositor agree exactly."""
from math import pi
BAY = 2.3
FPS, DUR, BAYS = 30, 10.0, 4
KEY = 5         # background key-frame spacing
FG_SOFT = 112   # from here on everything in the FG layer is far out of focus


def ss(a, b, t):
    t = min(1, max(0, (t - a) / (b - a)))
    return t * t * t * (t * (6 * t - 15) + 10)


def state(t):
    d = ss(-.35, 4.3, t)                                      # dolly through the doors
    y = -9.7 + d * 5.05 + .10 * ss(4.2, 10, t)
    x = BAY * (ss(4.35, 6.35, t) + ss(7.15, 9.15, t))         # slider past the colonnade
    x += .09 * (ss(5.4, 8.2, t) - ss(3.2, 5.4, t) + ss(8.2, 10.8, t) - .5)        # never quite still
    y += .30 * (ss(5.7, 7.9, t) - ss(7.4, 9.0, t) + ss(8.7, 11.2, t))            # slow push-in on each saree
    lens = 24 + 33 * ss(.4, 4.5, t)
    z = 1.62 - .40 * ss(0, 4.3, t)
    return dict(cam=(x, y, z), lens=lens, shift=-.045 * ss(1, 4.3, t) + .04 * (1 - ss(.5, 3.6, t)),
                focus=abs(-.38 - y) if t > 2.2 else abs(-.38 - y) * ss(-1, 2.2, t) + 3.6 * (1 - ss(-1, 2.2, t)),
                door=ss(.35, 3.1, t) * 1.72, fstop=2.4)
