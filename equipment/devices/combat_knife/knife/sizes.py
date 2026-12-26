"""The knife's and the sheath's numbers in millimetres.

s runs along the knife from the middle of the grip towards the point, h up to the spine, t out of the
sheath's front. x is s from the front of the guard. Nothing here is measured from a real one."""
import math

import numpy as np

GRIP_END, GUARD_BACK, ROOT, TIP = -54.0, 54.0, 60.0, 238.0
POMMEL_END, POMMEL_R = -64.0, 15.0
BLADE = TIP - ROOT

SPINE, EDGE, RICASSO = 15.0, -15.0, -14.0
HALF = 2.1                                   # half the thickness at the spine
CLIP, CLIP_BENT, POINT = 108.0, 163.0, 1.5   # where the clip starts, where its flat runs out, the point's height
GRIND, RIDGE = -1.0, 0.3
FULLER = (15.0, 100.0, 7.4, 3.1, 0.75)       # from x to x, its middle's height, half width, depth
PLUNGE = (9.0, 18.0)
BEVEL, SHOULDER = 1.3, 0.42                  # the sharpened edge's height, and half the thickness above it

GUARD_LONG, GUARD_BEND = 33.0, 3.0
GROOVES = (-36.0, -18.0, 0.0, 18.0, 36.0)
GROOVE = (1.6, 1.05)                         # half width, depth
WASHER = 3.0

LEATHER, STRIP_HALF = 3.0, 15.0
CAVITY, SEAM = 3.2, 12.0                     # half the room for the blade, and the width of the sewn edge
STITCH_IN, RIVET_IN, STITCH = 3.6, 8.0, 4.6  # from the edge to the thread and the rivets, and the stitch's length
RIVETS_X = (10.0, 44.0, 78.0, 112.0, 142.0, 168.0)
MOUTH = 1.6
# the sheath's outline: pairs of points on the fold and on the sewn edge, x and h
RIBS = ((MOUTH, 19.0, MOUTH, -29.0), (50, 19, 50, -29), (96, 19, 96, -29), (112, 18.3, 112, -28.8), (128, 16.4, 128, -27.9),
        (144, 14.0, 143, -26.0), (160, 11.4, 157, -22.8), (173, 9.0, 169, -18.6), (182, 6.6, 178.5, -13.4),
        (187.5, 3.6, 185.5, -7.6), (189.6, 0.3, 189, -3.0))

# the leather that hangs the sheath: s and t of its middle, up behind the grip, over and down again
HANGER = ((96, -7.75), (84, -7.8), (76, -8.3), (69, -9.9), (62, -12.4), (55, -14.1), (46, -14.6), (10, -14.6), (-20, -14.6), (-38, -14.6),
          (-41.7, -16.1), (-43.25, -19.85), (-41.7, -23.6), (-38, -25.1), (-20, -25.1), (20, -25.1), (52, -24.9), (66, -23.4), (78, -20.0),
          (90, -15.0), (100, -10.4), (107, -8.2), (114, -7.75), (128, -7.75))
HANGER_RIVETS = ((119.5, 7.5), (119.5, -7.5))

STRAP_S, STRAP_HALF, STRAP_THICK = 22.0, 8.0, 2.0
PIVOT = (16.4, -17.0)                        # h and t of the line each half of the strap turns on
STRAP_OPEN = 105.0
STUD_H = -1.0


def smooth(v):
    v = max(0.0, min(1.0, v))
    return v * v * (3 - 2 * v)


def _bezier(*points):
    p = np.array(points, float)
    t = np.linspace(0, 1, 400)[:, None]
    if len(p) == 3:
        c = (1 - t) ** 2 * p[0] + 2 * t * (1 - t) * p[1] + t * t * p[2]
    else:
        c = (1 - t) ** 3 * p[0] + 3 * t * (1 - t) ** 2 * p[1] + 3 * t * t * (1 - t) * p[2] + t ** 3 * p[3]
    return c[:, 0], c[:, 1]


_CLIP = _bezier((CLIP, SPINE), (125, 8.5), (BLADE, POINT))
_BELLY = _bezier((116, EDGE), (160, EDGE), (BLADE, POINT))


def top(x):
    return SPINE if x <= CLIP else float(np.interp(x, *_CLIP))


def edge(x):
    if x <= 116:
        return float(np.interp(x, (10, 12), (RICASSO, EDGE)))
    return float(np.interp(x, *_BELLY))


def flat(x):
    """Half the thickness of the blade's flats."""
    return float(np.interp(x, (CLIP, CLIP_BENT, BLADE), (HALF, 1.45, 0.0)))


def swage(x):
    """The lower line of the false edge."""
    if x <= CLIP:
        return SPINE
    if x >= CLIP_BENT:
        return float(np.interp(x, (CLIP_BENT, BLADE), (RIDGE, POINT)))
    deep = 4.5 * math.sin(math.pi / 2 * min(1.0, (x - CLIP) / 15))
    end = top(CLIP_BENT) - RIDGE
    return top(x) - deep - (end - 4.5) * smooth((x - 123) / (CLIP_BENT - 123))


def grind(x):
    """The line where the flat ends and the grind down to the edge begins."""
    if x >= CLIP_BENT:
        return swage(x)
    if x < PLUNGE[1]:
        p = max(0.0, (x - PLUNGE[0]) / (PLUNGE[1] - PLUNGE[0]))
        low = RICASSO + 0.3
        return low + (GRIND - low) * math.sqrt(1 - (1 - p) ** 2)
    return GRIND + (RIDGE - GRIND) * smooth((x - 112) / (CLIP_BENT - 112))


def grip(s):
    """Half the grip's height and half its thickness, without the grooves."""
    swell = math.cos(math.pi / 2 * s / 62) ** 2
    swell = (swell - math.cos(math.pi / 2 * 54 / 62) ** 2) / (1 - math.cos(math.pi / 2 * 54 / 62) ** 2)
    return 12.8 + 2.5 * swell, 9.3 + 2.4 * swell


def oval(a, b, turn, power=2.2):
    c, s = math.cos(turn), math.sin(turn)
    return (math.copysign(a * abs(c) ** (2 / power), c), math.copysign(b * abs(s) ** (2 / power), s))
