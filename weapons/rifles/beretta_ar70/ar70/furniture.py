"""The black plastic: the raked grip and the fixed stock with its rubber butt pad."""
import math

from weapon_kit import mesh
from weapon_kit.shapes import crease, lerp_line, side_slab, smooth

from . import frame, shading
from .frame import FIXED, P, Y, Z, capsule, made, mm, pts

# front strap, back strap, half width in mm
NECK = [((661, 133), (732, 133), 15.4), ((662.4, 143), (727, 141.4), 15.2), ((664.6, 150.4), (722.8, 147), 15.0), ((667.6, 159.6), (720.6, 154.6), 14.8),
        ((670.4, 167.4), (720.6, 161), 14.6), ((677.0, 172.4), (723.4, 166.2), 14.5)]
BLADE_TOP, BLADE_FOOT = ((683.6, 175.4), (727.4, 171.0)), ((711.2, 226.4), (760.6, 208.4))
FOOT = [((712.8, 229.4), (763.2, 210.6), 16.2), ((712.8, 230.6), (767.6, 211.4), 18.4), ((714.6, 235.6), (769.0, 214.4), 18.8), ((717.4, 237.6), (767.4, 217.8), 18.0)]
GROOVES, GROOVE_FROM, GROOVE_TO = 9, 0.0, 0.90
GROOVE = mm(1.7)
RING = 26


def _ring(front, back, half, dent=0.0):
    (y0, z0), (y1, z1) = P(*front), P(*back)
    out = []
    for k in range(RING):
        a = 2 * math.pi * k / RING
        c, s = math.cos(a), math.sin(a)
        u = 0.5 * (1 - math.copysign(abs(c) ** (2 / 2.7), c))
        w = mm(half) * (0.95 + 0.10 * u)
        x = math.copysign(abs(s) ** (2 / 2.7), s) * w
        # the grooves run out before the front and back straps
        x -= math.copysign(dent * smooth((u - 0.10) / 0.16) * smooth((0.94 - u) / 0.12), s) if abs(s) > 1e-6 else 0.0
        out.append((x, y0 + (y1 - y0) * u, z0 + (z1 - z0) * u))
    return out


def _blade(t, dent=0.0):
    (f0, b0), (f1, b1) = BLADE_TOP, BLADE_FOOT
    front, back = (tuple(p + (q - p) * t for p, q in zip(a, b)) for a, b in ((f0, f1), (b0, b1)))
    return _ring(front, back, lerp_line([(0.0, 14.5), (0.3, 14.4), (0.7, 14.9), (1.0, 15.6)], t), dent)


def _grip(bm):
    rings = [_ring(*s) for s in NECK]
    step = (GROOVE_TO - GROOVE_FROM) / GROOVES
    for k in range(GROOVES):
        t = GROOVE_FROM + step * k
        rings += [_blade(t), _blade(t + step * 0.10, GROOVE), _blade(t + step * 0.50, GROOVE * 0.1)]
    rings += [_blade(GROOVE_TO), _blade(1.0)] + [_ring(*s) for s in FOOT]
    mesh.loft(bm, rings)


# column, top row, the row the side turns under at, bottom row, half width in mm, the comb's roundness in rows
STOCK = [(746.5, 71.0, 119, 133.6, 21.0, 20), (760, 71.0, 119, 133.6, 21.0, 20), (768, 72.4, 119, 133.6, 20.8, 20), (776, 75.6, 119, 133.7, 20.4, 20),
         (784, 79.4, 119, 134.8, 20.0, 20), (792, 82.6, 119.6, 136.8, 19.6, 20), (801, 84.0, 121.4, 139.3, 19.3, 20), (850, 84.7, 135, 153.4, 18.8, 20),
         (925, 85.3, 156, 175.6, 18.8, 21), (980, 85.6, 171, 191.2, 19.4, 22), (990, 84.8, 173.6, 194.2, 19.6, 22), (998, 81.8, 175.6, 196.6, 19.8, 23),
         (1005, 79.6, 177, 198.0, 20.0, 23), (1017.4, 79.4, 178, 198.4, 20.2, 23)]
SEAM = ((79, 1016.6), (130, 1020.6), (198.6, 1021.4))
BUTT = ((79, 1029.0), (82, 1031.4), (90, 1032.6), (110, 1030.4), (135, 1030.4), (160, 1032.6), (180, 1036.4), (190, 1037.5), (196, 1036.0), (198.6, 1033.4))
SLING = (987.6, 997.4, 111.4, 157.4)


def _half(top, brk, bottom, half, comb):
    """Half the section from the bottom up, (x in mm, row): an underside that turns up
    into the side, a side that leans in a little and a round comb."""
    turn, out = bottom - brk + 9.0, []
    for k in range(8):
        a = math.pi / 2 * k / 7
        out.append((half * math.sin(a) ** 1.08, bottom - turn * (1 - math.cos(a) ** 1.12)))
    side = top + comb
    out += [(half - 0.2, brk - 9.0 + (side - brk + 9.0) * 0.5), (half - 0.8, side)]
    for k in range(1, 7):
        a = math.pi / 2 * k / 6
        out.append(((half - 0.8) * math.cos(a) ** 0.92 if k < 6 else 0.0, side - comb * math.sin(a) ** 0.92))
    return out


def _stock_ring(col, top, brk, bottom, half, comb, inset=0.0, at=None):
    """`at` gives the column at each row, for the ends that are not upright."""
    k = 1 - inset / half
    mid = (top + bottom) / 2
    line = [(x * k, mid + (r - mid) * (1 - inset / frame.px(1) / 1000 / (bottom - mid))) for x, r in _half(top, brk, bottom, half, comb)]
    whole = line + [(-x, r) for x, r in reversed(line) if x > 1e-9]
    return [(mm(x), Y(lerp_line(at, r) + col if at else col), Z(r)) for x, r in whole]


def _stock(bm):
    rings = [_stock_ring(*s) for s in STOCK[:-1]]
    rings.append(_stock_ring(-0.5, *STOCK[-1][1:], at=SEAM))
    mesh.loft(bm, rings)


def _stock_cuts(bm):
    c0, c1, r0, r1 = SLING
    r = (Y(c1) - Y(c0)) * 499
    side_slab(bm, 1, pts((c0, r0, r), (c1, r0, r), (c1, r1, r), (c0, r1, r)), mm(13.6), mm(30), segs=5)


def _bar(bm):
    """The bar a sling is passed round, across the slot in the stock's left side."""
    mesh.cylinder(bm, (mm(17.4), Y(993.4), Z(159)), (mm(17.4), Y(993.4), Z(109.6)), mm(2.0), 12)


def _pad(bm):
    end = STOCK[-1][1:]
    rings = [_stock_ring(-3.0, *end, inset=1.6, at=SEAM), _stock_ring(0.0, *end, inset=1.1, at=SEAM), _stock_ring(0.9, *end, inset=0.0, at=SEAM),
             _stock_ring(-3.6, *end, inset=0.0, at=BUTT), _stock_ring(-1.0, *end, inset=1.0, at=BUTT), _stock_ring(0.0, *end, inset=3.4, at=BUTT)]
    hollow = _stock_ring(0.0, *end, inset=3.4, at=BUTT)
    rings.append([(x * 0.45, y - mm(2.4), z) for x, y, z in hollow])
    mesh.loft(bm, rings)


def build():
    crease(made("Grip", _grip, shading.GUARD, 0.1, angle=179, segments=1), 36)
    fixed = made.into(FIXED)
    fixed("Stock", _stock, shading.POLYMER, 0.3, segments=1, angle=62, cut=_stock_cuts)
    fixed("SlingBar", _bar, shading.POLYMER, 0.2, segments=1, angle=179)
    fixed("ButtPad", _pad, shading.RUBBER, 0.3, segments=1, angle=62)
