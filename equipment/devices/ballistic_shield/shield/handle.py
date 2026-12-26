"""The carrying handle: two bolted feet, their legs, and a bar with a ribbed rubber grip."""
import math

from . import frame as F
from .shapes import Piece, bolt, merge, path, rrect, turns

GRIP = 52.0
LEG = (14.0, 8.5)
BARE = (15.0, 12.0)


def _oval(n):
    def section(scale):
        hb, out = scale
        pts = []
        for k in range(n):
            t = 2 * math.pi * k / n
            c, s = math.cos(t), math.sin(t)
            p = 2.0 / 2.5
            pts.append((hb * math.copysign(abs(c) ** p, c), out * math.copysign(abs(s) ** p, s)))
        return pts
    return section


def _stations(points, scales):
    return [(a, d, t, s) for (a, d), t, s in zip(points, turns(points), scales)]


def bar(hi):
    """From one foot to the other, thickening as it turns into the grip."""
    foot = -(F.FACE + 3.0)
    corner = path([(-F.LEG_A, foot), (-F.LEG_A, F.BAR_D), (0.0, F.BAR_D)], [(24.0, 14 if hi else 6)])[:-1]
    left = corner + [(-GRIP + 1.0, F.BAR_D)]
    n = len(left)
    size = []
    for k in range(n):
        t = 0.0 if k < 2 else min(1.0, (k - 1) / (n - 2))
        t = t * t * (3 - 2 * t)
        size.append((LEG[0] + (BARE[0] - LEG[0]) * t, LEG[1] + (BARE[1] - LEG[1]) * t))
    size[0] = (LEG[0] + 2.0, LEG[1] + 2.0)
    section = _oval(28 if hi else 14)
    parts = []
    for side in (-1, 1):
        points = [(a * -side, d) for a, d in left]
        parts.append(Piece().sweep(_stations(points, size), F.at_hand, section, seam=0).outward((0, -1, 0)))
    return merge(parts)


def grip(hi):
    full = F.GRIP_HALF
    if hi:
        rows = [(-GRIP, 0.80), (-GRIP, 0.90), (-GRIP + 0.8, 0.97), (-GRIP + 2.5, 1.0), (-GRIP + 7.0, 1.0)]
        a = -GRIP + 8.0
        while a < GRIP - 8.0:
            rows += [(a, 1.0), (a + 0.7, 0.93), (a + 2.0, 0.93), (a + 2.7, 1.0)]
            a += 8.0
        rows += [(GRIP - 7.0, 1.0), (GRIP - 2.5, 1.0), (GRIP - 0.8, 0.97), (GRIP, 0.90), (GRIP, 0.80)]
    else:
        rows = [(-GRIP, 0.80), (-GRIP + 0.6, 0.98), (-GRIP + 9.0, 1.0), (GRIP - 9.0, 1.0), (GRIP - 0.6, 0.98), (GRIP, 0.80)]
    stations = [(a, F.BAR_D, 0.0, (full[0] * k, full[1] * k)) for a, k in rows]
    return Piece().sweep(stations, F.at_hand, _oval(32 if hi else 14)).outward((0, -1, 0))


def feet(hi):
    base, top = -(F.FACE - 1.0), -(F.FACE + 5.0)
    hw, hh = F.FOOT
    rows = [(hw, hh, 11.0, base), (hw, hh, 11.0, top + 1.2), (hw - 0.4, hh - 0.4, 10.6, top + 0.4), (hw - 1.2, hh - 1.2, 9.8, top)] \
        if hi else [(hw, hh, 11.0, base), (hw - 0.6, hh - 0.6, 10.4, top)]
    parts = []
    for side in (-1, 1):
        turned = lambda x, y, side=side: F.at_hand(side * F.LEG_A + x, y)
        parts.append(Piece().loft([(rrect(w, h, r, 8 if hi else 3), d) for w, h, r, d in rows], turned).outward((0, -1, 0)))
    return merge(parts)


def bolts(hi):
    base = -(F.FACE + 4.0)
    return merge([bolt(F.at_hand, s * F.LEG_A, t * F.FOOT_BOLT_B, base, base - 4.6, 6.2, 20 if hi else 10, -1,
                       rows=5 if hi else 1) for s in (-1, 1) for t in (-1, 1)])
