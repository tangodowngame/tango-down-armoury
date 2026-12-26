"""The belt feed's bare steel parts: the lips that lead the belt in, the cover the belt rides over,
which swings down on its lower pin, and the wheel and pawls seen through the housing."""
import math

from weapon_kit import mesh
from weapon_kit.hk_rifle import TURNED
from weapon_kit.shapes import crease, side_slab

from . import frame, shading
from .frame import BORE_Z, FEED_HALF, K, RAMP_R, RAMP_X, ROUND_Z, made, mm, pts

Y, Z = K.Y, K.Z
SKIN = mm(1.6)
FACE = RAMP_R - mm(7.2)  # the ramp's own radius: a round and its link lie on it
HINGE = (mm(27.0), Z(640))
CENTRE = (RAMP_X, ROUND_Z - RAMP_R)


def _curl(col, half, a0, a1, segs=8, r=mm(8.0)):
    """Plan (x, y) of a sheet lip rolled round an upright line at `col`."""
    c = (FEED_HALF + mm(3.4), Y(col))
    ends = [math.radians(a0 + (a1 - a0) * k / segs) for k in range(segs + 1)]
    outer = [(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in ends]
    inner = [(c[0] + (r - SKIN) * math.cos(a), c[1] + (r - SKIN) * math.sin(a)) for a in ends]
    return outer, inner


def _lip(bm, col, near, top, foot, foot_far):
    """An upright rolled lip: `near` is +1 if the belt runs behind it, -1 if in front."""
    outer, inner = _curl(col, 0, 118 * near, -112 * near)
    n = len(outer)
    low = [foot + (foot_far - foot) * max(0.0, 1 - k / (n * 0.55)) for k in range(n)]
    rings = []
    for k in range(n):
        o, i = outer[k], inner[k]
        rings.append([(*o, Z(low[k])), (*o, Z(top)), (*i, Z(top)), (*i, Z(low[k]))])
    mesh.loft(bm, rings)
    # its foot on the housing
    side_slab(bm, 1, pts([(col - 26, top + 6, 1), (col + 26, top + 6, 1), (col + 26, foot - 6, 1), (col - 26, foot - 6, 1)]), FEED_HALF - mm(1), FEED_HALF + mm(2.4), mm(0.6))


def _roll(bm, c0, c1, r0, r1, x):
    """A lip rolled along the gun, over or under the belt's way in."""
    zc, r = (Z(r0) + Z(r1)) / 2, (Z(r0) - Z(r1)) / 2
    a = [math.radians(-100 + 200 * k / 8) for k in range(9)]
    line = [(x + r * 1.15 * math.cos(t), zc + r * math.sin(t)) for t in a]
    ring = [(FEED_HALF - mm(1.2), line[0][1])] + line + [(FEED_HALF - mm(1.2), line[-1][1])]
    with mesh.transformed(bm, mesh.SWAP_XY):
        mesh.slab(bm, ring, Y(c0), Y(c1), mm(0.6), steps=1)


def _lips(bm):
    _lip(bm, 1980, 1, 432, 540, 566)
    _lip(bm, 2342, -1, 426, 544, 556)
    _roll(bm, 2021, 2296, 409, 446, FEED_HALF + mm(1.0))
    _roll(bm, 2091, 2306, 655, 690, FEED_HALF + mm(1.6))


def _cover(bm):
    """A deep pressed cover: the ramp on top, a flat face, and a folded foot on its pin."""
    x, z = CENTRE
    arc = [(x + FACE * math.sin(a), z + FACE * math.cos(a)) for a in (math.radians(9 * k) for k in range(11))]
    foot = Z(651)
    face = x + FACE
    line = [(-mm(7), z + FACE - mm(3.0)), (-mm(7), z + FACE)] + arc + [(face, foot + mm(5)), (face - mm(1.5), foot + mm(1.5)), (face - mm(5), foot),
                                                                    (FEED_HALF + mm(1.2), foot), (FEED_HALF + mm(1.2), z + FACE - mm(9)), (FEED_HALF - mm(3), z + FACE - mm(3.0))]
    with mesh.transformed(bm, mesh.SWAP_XY):
        mesh.slab(bm, line, Y(2017), Y(2303), mm(1.4), steps=2)
    # its pin, with the latch in front and the knob behind
    y = HINGE
    mesh.cylinder(bm, (y[0], Y(1998), y[1]), (y[0], Y(2322), y[1]), mm(2.0), 10)
    side_slab(bm, 1, pts([(1984, 600, 3), (2020, 600, 0), (2020, 630, 0), (1984, 630, 3)]), mm(20.4), mm(25.0), mm(1.0))
    side_slab(bm, 1, pts([(2300, 612, 0), (2322, 610, 1), (2334, 624, 2), (2332, 650, 2), (2318, 652, 2), (2300, 640, 0)]), mm(20.6), mm(28.5), mm(1.2))


def _cover_cuts(bm):
    side_slab(bm, 1, pts([(1991, 611, 0.6), (2013, 611, 0.6), (2013, 620, 0.6), (1991, 620, 0.6)]), mm(23.4), mm(28), 0.0)
    face = RAMP_X + FACE
    for row in (629, 639):
        side_slab(bm, 1, pts([(2107, row, 0.4), (2330, row, 0), (2330, row + 5, 0), (2107, row + 5, 0.4)]), face - mm(1.3), face + mm(3), 0.0)


def _wheel(bm):
    """The star wheel's drum with its end collars, the pawls either side and the lever in front."""
    x, z, y0 = -mm(12.0), Z(484), Y(2156)
    at = lambda c: Y(c) - y0
    mesh.lathe(bm, [(0, 0), (0, mm(3.4)), (mm(0.8), mm(4.2)), (at(2174), mm(4.2)), (at(2175), mm(3.6)), (at(2246), mm(3.6)), (at(2247), mm(4.2)), (at(2256), mm(4.2)),
                    (at(2256), mm(1.6)), (at(2296), mm(1.6)), (at(2296), 0)], (x, y0, z), (0, 1, 0), 12)
    for c0, c1, r0 in ((2138, 2153, 450), (2271, 2286, 463)):
        mesh.slab(bm, pts([(c0, r0, 0.8), (c1, r0, 0.8), (c1, 511, 0), (c0, 511, 0)]), -mm(14.4), -mm(9.6), mm(0.5), steps=1)
    mesh.slab(bm, pts([(2014, 452, 1), (2090, 452, 2), (2136, 466, 2), (2136, 486, 1), (2014, 490, 1)]), -mm(14.4), -mm(11.4), mm(0.7), steps=1)
    mesh.slab(bm, pts([(1994, 500, 0), (2304, 500, 0), (2304, 520, 0), (1994, 520, 0)]), -mm(15.8), -mm(8.4), mm(0.6), steps=1)


def build():
    bare = shading.FEED
    crease(made("FeedLips", _lips, bare, 0.25, angle=TURNED), 40)
    made("FeedCover", _cover, bare, 0.3, (HINGE[0], Y(2155), HINGE[1]), segments=1, cut=_cover_cuts, sharp=36.0)
    crease(made("FeedWheel", _wheel, bare, 0.25, angle=TURNED), 40)
