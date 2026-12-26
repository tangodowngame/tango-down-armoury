"""The shell, its rubber trim, the window's bolted frame, the pads, the strap's anchors, the bolts and the label."""
import math

import bmesh

from . import frame as F
from .shapes import Piece, bolt, merge, path, rrect, turns


def _rings(rows, n):
    return [(rrect(hw, hh, r, n), d) for hw, hh, r, d in rows]


def _slanted(u, v):
    return lambda a, b: (u + a * F.BAR[0] + b * F.FORE[0], v + a * F.BAR[1] + b * F.FORE[1])


def shell(side, hi):
    """One face of the shell, open where the window's frame covers the hole."""
    grow = 14.0
    hw, hh, mid = F.HALF_U - grow, F.HEIGHT / 2 - grow, F.HEIGHT / 2
    p = Piece().loft(_rings([(hw, hh, F.CORNER - grow, side * F.FACE)], 12 if hi else 4), F.shifted(0.0, mid), caps=(False, True))
    F.cut_columns(p.bm)
    for v in (F.WINDOW_V - F.HOLE[1], F.WINDOW_V + F.HOLE[1]):
        bmesh.ops.bisect_plane(p.bm, geom=p.bm.verts[:] + p.bm.edges[:] + p.bm.faces[:], dist=0.05,
                               plane_co=(0, 0, v), plane_no=(0, 0, 1))
    inside = [f for f in p.bm.faces if abs(f.calc_center_median().x) < F.HOLE[0]
              and abs(f.calc_center_median().z - F.WINDOW_V) < F.HOLE[1]]
    bmesh.ops.delete(p.bm, geom=inside, context="FACES")
    return p.outward((0, side, 0))


def trim(hi):
    w, e, f = F.TRIM_WIDTH, F.EDGE, F.FACE
    if hi:
        lip = [(w, f - 1.0), (w, f + 1.4), (w - 0.6, e - 0.7), (w - 1.8, e)]
        edge = [(4.5 * (1 - math.sin(t)), e - 5.0 * (1 - math.cos(t))) for t in (math.pi / 2 * k / 6 for k in range(7))]
        half = lip + edge
        profile = half + [(i, -d) for i, d in reversed(half)]
    else:
        half = [(w, f - 1.0), (w - 1.5, e), (4.0, e), (0.0, e - 5.0)]
        profile = half + [(i, -d) for i, d in reversed(half)]
    n = 12 if hi else 5
    rings = [(rrect(F.HALF_U - i, F.HEIGHT / 2 - i, F.CORNER - i, n), d) for i, d in profile]
    middle = n // 2
    splits = [(n + 1) * k + middle for k in range(4)]
    return Piece().loft(rings, F.shifted(0.0, F.HEIGHT / 2), caps=(False, False), splits=splits, whole=True).outward((0, 0, 1))


def window_frame(side, hi):
    (ow, oh), (iw, ih), t = F.FRAME_OUTER, F.FRAME_INNER, F.FRAME_TOP
    low = F.GLASS_HALF - 1.5
    if hi:
        rows = [(ow, oh, 20, F.FACE - 1), (ow, oh, 20, t - 1.8), (ow - 0.5, oh - 0.5, 19.5, t - 0.5), (ow - 1.8, oh - 1.8, 18.5, t),
                (iw + 5.5, ih + 5.5, 15.5, t), (iw + 4.4, ih + 4.4, 14.4, t - 0.4), (iw + 0.7, ih + 0.7, 10.7, t - 3.4),
                (iw, ih, 10, t - 4.2), (iw, ih, 10, low)]
    else:
        rows = [(ow, oh, 20, F.FACE - 1), (ow - 0.7, oh - 0.7, 19.3, t), (iw + 4.8, ih + 4.8, 14.8, t), (iw, ih, 10, low)]
    rings = [(rrect(hw, hh, r, 10 if hi else 4), side * d) for hw, hh, r, d in rows]
    return Piece().loft(rings, F.shifted(0.0, F.WINDOW_V), caps=(False, False)).outward((0, 0, 1))


def frame_bolts(side, hi):
    at = F.shifted(0.0, F.WINDOW_V)
    return merge([bolt(at, u, v, side * (F.FRAME_TOP - 1.0), side * (F.FRAME_TOP + 3.4), 5.6, 20 if hi else 9, side,
                       rows=5 if hi else 1) for u, v in F.FRAME_BOLTS])


def fitting_bolts():
    """Where the handle and the strap are bolted through: (place, a, b)."""
    return [(F.at_hand, s * F.LEG_A, t * F.FOOT_BOLT_B) for s in (-1, 1) for t in (-1, 1)] + \
           [(F.at_strap, s * F.ANCHOR_A, t * F.ANCHOR_BOLT_B) for s in (-1, 1) for t in (-1, 1)]


def covers(hi):
    """Domed heads on the front, one for each bolt of the handle and the strap."""
    return merge([bolt(place, a, b, F.FACE - 1.0, F.FACE + 4.4, 12.5, 28 if hi else 9, 1, dome=True, rows=6 if hi else 1)
                  for place, a, b in fitting_bolts()])


def pad(place, a, b, half, r, top, hi):
    """A foam pad with a soft edge, bonded to the back."""
    hw, hh = half
    base = -(F.FACE - 1.0)
    if hi:
        rows = [(hw, hh, r, base)] + [(hw - 6 * (1 - math.cos(t)), hh - 6 * (1 - math.cos(t)), r - 6 * (1 - math.cos(t)),
                                       top + 6 * (1 - math.sin(t))) for t in (math.pi / 2 * k / 6 for k in range(7))]
    else:
        rows = [(hw, hh, r, base), (hw - 0.6, hh - 0.6, r - 0.6, top + 4.5), (hw - 5.0, hh - 5.0, r - 5.0, top)]
    u, v = place(a, b)
    return Piece().loft(_rings(rows, 10 if hi else 4), _slanted(u, v), local=True).outward((0, -1, 0))


def forearm_pad(hi):
    b0, b1 = F.PAD_B
    return pad(F.at_hand, 0.0, (b0 + b1) / 2, (F.PAD_HALF_A, (b1 - b0) / 2), 26.0, F.PAD_TOP, hi)


def knuckle_pad(hi):
    return pad(F.at_hand, 0.0, 0.0, (52.0, 46.0), 16.0, F.KNUCKLE_TOP, hi)


def anchor(side, hi):
    """A steel footplate with a raised bar for the webbing."""
    base, top = -(F.FACE - 1.0), -(F.FACE + 3.5)
    rows = [(12.0, 49.0, 9.0, base), (12.0, 49.0, 9.0, top + 0.6), (11.4, 48.4, 8.4, top)] if hi \
        else [(12.0, 49.0, 9.0, base), (11.6, 48.6, 8.6, top)]
    u, v = F.at_strap(side * F.ANCHOR_A, 0.0)
    plate = Piece().loft(_rings(rows, 8 if hi else 2), _slanted(u, v)).outward((0, -1, 0))
    d = F.ANCHOR_D
    line = path([(-30.0, top + 1.5), (-30.0, d), (30.0, d), (30.0, top + 1.5)], [(7.0, 8 if hi else 2)] * 2)
    n = 16 if hi else 6
    ring = [(2.7 * math.cos(2 * math.pi * k / n), 2.7 * math.sin(2 * math.pi * k / n)) for k in range(n)]
    along = lambda x, y: _slanted(u, v)(y, x)
    bar = Piece().sweep([(x, z, t, 1.0) for (x, z), t in zip(line, turns(line))], along, lambda _: ring, seam=n // 4)
    return merge([plate, bar.outward((0, -1, 0))])


def anchor_bolts(hi):
    base = -(F.FACE + 2.5)
    return merge([bolt(F.at_strap, s * F.ANCHOR_A, t * F.ANCHOR_BOLT_B, base, base - 4.6, 6.2, 20 if hi else 10, -1,
                       rows=5 if hi else 1) for s in (-1, 1) for t in (-1, 1)])


def label(hi):
    u, v, hw, hh = F.LABEL
    top = -(F.FACE + 1.5)
    rows = [(hw, hh, 4.0, -(F.FACE - 1.0)), (hw, hh, 4.0, top)]
    return Piece().loft(_rings(rows, 6 if hi else 1), F.shifted(u, v)).outward((0, -1, 0))
