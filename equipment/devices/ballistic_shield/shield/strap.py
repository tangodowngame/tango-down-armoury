"""The forearm strap: one length of webbing round both anchor bars, doubled back through a sliding buckle."""
import math

import bmesh
from mathutils import Vector

from . import frame as F
from .shapes import Piece, merge, rrect, turns

THICK = 2.4
LAYER = 3.9
WRAP = 4.6
BUCKLE = 15.0
BUCKLE_AT = 62.0
BUCKLE_LIFT = 3.6
# Where the box of stitching lies along the webbing, in mm from its sewn end.
SEWN = (5.0, 33.0)


def _arch(n):
    """The loop over the forearm as one smooth curve: from outside the left bar to inside the right one."""
    base, top = F.ANCHOR_D, F.STRAP_TOP
    out = []
    for k in range(n + 1):
        t = math.pi * (1 - k / n)
        c, s = math.cos(t), math.sin(t)
        p = 2 / 2.35
        a = F.ANCHOR_A + (WRAP if c < 0 else -WRAP)
        out.append((a * math.copysign(abs(c) ** p, c) + 3.0 * s * c, base + (top - base) * abs(s) ** p))
    return out


def _resample(points, steps):
    """Points spaced along a path at the given distances from its start."""
    out, k, run = [], 0, 0.0
    for want in steps:
        while k < len(points) - 2 and run + math.dist(points[k], points[k + 1]) < want:
            run += math.dist(points[k], points[k + 1])
            k += 1
        t = (want - run) / math.dist(points[k], points[k + 1])
        out.append(tuple(Vector(points[k]).lerp(Vector(points[k + 1]), t)))
    return out


def _beside(point, turn, offset):
    return point[0] - math.sin(turn) * offset, point[1] + math.cos(turn) * offset


def _length(points):
    return sum(math.dist(p, q) for p, q in zip(points, points[1:]))


def _off(s):
    """How far the second layer lies from the first: the bar's width at the bar, then flat against it."""
    return LAYER + (2 * WRAP - LAYER) * math.exp(-(s / 14.0) ** 2)


def line(hi):
    """The webbing's middle line, and where the buckle sits on it."""
    fine = _arch(400)
    whole = _length(fine)
    n = 60 if hi else 14
    arch = _resample(fine, [whole * k / n for k in range(n + 1)])
    # The sewn end: up inside the arch from the left bar.
    marks = [4.0 * k for k in range(1, 12)] if hi else [6.0, 20.0, 44.0]
    run = _resample(fine, marks)
    sewn = [_beside(p, t, _off(s)) for p, t, s in zip(run, turns(run), marks)][::-1]
    # The free end: back up outside the arch from the right bar, over the buckle's middle and away.
    back = fine[::-1]
    marks = [2.0 * k for k in range(2, 67)] if hi else [8.0, 28.0, 50.0, 57.0, 62.0, 67.0, 74.0, 92.0, 112.0, 132.0]
    run = _resample(back, marks)
    lift = lambda s: BUCKLE_LIFT * 1.95 * math.exp(-((s - BUCKLE_AT) / 5.0) ** 2) + max(0.0, s - 84.0) ** 2 * 0.011
    free = [_beside(p, t, _off(s) + lift(s)) for p, t, s in zip(run, turns(run), marks)]
    seat = _resample(back, [BUCKLE_AT - 1.0, BUCKLE_AT, BUCKLE_AT + 1.0])
    return dict(sewn=sewn, arch=arch, free=free, seat=(seat[1], turns(seat)[1]))


def _section(_):
    return [(F.WEB_HALF, THICK / 2), (-F.WEB_HALF, THICK / 2), (-F.WEB_HALF, -THICK / 2), (F.WEB_HALF, -THICK / 2)]


def webbing(hi):
    w = line(hi)
    a, d = F.ANCHOR_A, F.ANCHOR_D
    n = 10 if hi else 3
    # Under the left bar from the inside to the outside, and under the right one likewise.
    left = [(-a + WRAP * math.cos(t), d + WRAP * math.sin(t)) for t in (math.pi * k / n for k in range(n + 1))]
    right = [(a - WRAP * math.cos(t), d + WRAP * math.sin(t)) for t in (math.pi * k / n for k in range(n + 1))]
    points = w["sewn"] + left[:-1] + w["arch"][:-1] + right + w["free"]
    stations = [(x, y, t, 1.0) for (x, y), t in zip(points, turns(points))]
    return Piece().sweep(stations, F.at_strap, _section, seam=0, ends=(True, True)).outward((0, -1, 0))


def buckle(hi):
    """A sliding bar buckle, square to the webbing where it sits."""
    (a, d), turn = line(hi)["seat"]
    across, normal = Vector((math.cos(turn), math.sin(turn))), Vector((-math.sin(turn), math.cos(turn)))
    lift = LAYER + BUCKLE_LIFT
    t = 1.9

    def lay(piece):
        """Built with its thickness along Y and its length along X, then stood on the webbing."""
        for v in piece.bm.verts:
            x, y, z = v.co
            at = Vector((a, d)) + across * x + normal * (lift + y)
            u, h = F.at_strap(at.x, z)
            v.co = (u, at.y, h)
            v[piece.loc] = (x, z, y)
        return piece

    ow, oh, iw, ih = BUCKLE, F.WEB_HALF + 6.5, BUCKLE - 4.6, F.WEB_HALF + 1.6
    if hi:
        rows = [(iw, ih, 1.5, -t), (ow - 0.8, oh - 0.8, 4.2, -t), (ow, oh, 5.0, -t + 0.8), (ow, oh, 5.0, t - 0.8),
                (ow - 0.8, oh - 0.8, 4.2, t), (iw + 0.7, ih + 0.7, 2.0, t), (iw, ih, 1.5, t - 0.7), (iw, ih, 1.5, -t)]
    else:
        rows = [(iw, ih, 1.5, -t), (ow, oh, 5.0, -t), (ow, oh, 5.0, t), (iw, ih, 1.5, t), (iw, ih, 1.5, -t)]
    ring = Piece().loft([(rrect(w, h, r, 6 if hi else 2), y) for w, h, r, y in rows], caps=(False, False))
    bmesh.ops.remove_doubles(ring.bm, verts=ring.bm.verts[:], dist=0.001)
    middle = Piece()
    r = 2.0
    k = 12 if hi else 5
    section = [(r * math.cos(2 * math.pi * i / k), r * math.sin(2 * math.pi * i / k)) for i in range(k)]
    middle.sweep([(-(ih + 1.0), 0.0, 0.0, 1.0), (ih + 1.0, 0.0, 0.0, 1.0)], lambda x, b: (b, x), lambda _: section)
    return merge([lay(ring).outward((0, -1, 0)), lay(middle).outward((0, -1, 0))])
