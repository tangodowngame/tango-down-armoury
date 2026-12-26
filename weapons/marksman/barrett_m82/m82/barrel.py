"""The fluted barrel with its spring yoke, and the arrowhead muzzle brake that slides back with it."""
import math

from mathutils import Matrix

from weapon_kit import mesh, shapes
from weapon_kit.maker import TURNED

from . import frame, shading
from .frame import BORE_Z, BRAKE_COL, Y, Z, made, mm

R, FLUTES, DEEP = 13.7, 8, 3.0
FLUTED = (1375.0, 1844.0)
BORE = 6.35
END_COL = 1875.0  # inside the brake, just short of its first chamber
YOKE = [(16.4, 132.5), (22.8, 150.0), (22.8, 164.5), (17.0, 185.0)]
YOKE_COLS = (1046.5, 1063.5)
SPRING_COLS, SPRING_X, SPRING_ROW, SPRING_R = (1066.0, 1310.0), 12.8, 179.0, 4.9

# the brake from above, half of it: (column, distance from the middle in mm, corner radius in mm)
PLAN = [(1993.0, 0.0, 0), (1993.0, 15.0, 3.0), (1966.0, 26.5, 5.0), (1869.5, 36.5, 3.0), (1865.0, 31.0, 4.0), (1873.0, 0.0, 0)]
TALL = 20.4
CHAMBERS = [(1878.5, 1916.0), (1923.5, 1961.0)]
SWEEP, CHAMBER = 25.0, 15.6  # how far forward the chambers run by the middle, in columns; half their height in mm


def _ring(col, r, depth=0.0, wide=15.5):
    """Forty points round the barrel, five to a flute; `wide` is half the flute's width there in degrees."""
    out = []
    for i in range(FLUTES):
        for turn in (-15.5, -8.0, 0.0, 8.0, 15.5):
            a, k = math.radians(22.5 + 45.0 * i + turn), mm(r - depth * max(0.0, 1.0 - (turn / wide) ** 2) ** 0.5)
            out.append((k * math.cos(a), Y(col), BORE_Z + k * math.sin(a)))
    return out


def _barrel(bm):
    breech = 455.0 - frame.BREECH_Y / frame.px(1)
    rings = [_ring(breech, 15.4), _ring(breech + 1.5, 16.4), _ring(1040, 16.4), _ring(1042, 14.2), _ring(1330, 14.0), _ring(1374.0, 13.9)]
    # a flute's end is the scoop its cutter leaves
    tip = ((0.0, 0.01, 1.0), (3.0, 0.42, 6.0), (7.0, 0.70, 10.5), (12.0, 0.90, 14.0), (19.0, 1.0, 15.5))
    rings += [_ring(FLUTED[0] + t, R, DEEP * d, w) for t, d, w in tip]
    rings += [_ring(FLUTED[1] - t, R - 0.3, DEEP * d, w) for t, d, w in reversed(tip)]
    rings += [_ring(BRAKE_COL - 1.6, R - 0.3), _ring(BRAKE_COL - 1.0, R - 1.0), _ring(END_COL - 1, R - 1.0), _ring(END_COL, R - 1.8)]
    mesh.loft(bm, rings)
    side = [(mm(x), Z(r)) for x, r in YOKE]
    mesh.extrude_y(bm, side + [(-x, z) for x, z in reversed(side)], Y(YOKE_COLS[1]), Y(YOKE_COLS[0]))


def _bore(bm):
    mesh.cylinder(bm, (0, Y(END_COL + 4), BORE_Z), (0, Y(END_COL) + mm(90), BORE_Z), mm(BORE), 24)


def _springs(bm):
    for side in (1, -1):
        shapes.turned(bm, [(Y(SPRING_COLS[1]), mm(SPRING_R)), (Y(SPRING_COLS[0]), mm(SPRING_R))], Z(SPRING_ROW), 12, x=side * mm(SPRING_X))


UPRIGHT = Matrix(((0, 0, 1, 0), (0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 0, 1)))


def _flat(bm, plan, half, r, **kw):
    """A plate lying level, from (y, x, radius) points seen from above."""
    with mesh.transformed(bm, Matrix.Translation((0, 0, BORE_Z)) @ UPRIGHT):
        mesh.slab(bm, plan, -half, half, r, **kw)


def _brake(bm):
    right = [(Y(c), mm(x), mm(r)) for c, x, r in PLAN]
    _flat(bm, right + [(y, -x, r) for y, x, r in reversed(right[1:-1])], mm(TALL), mm(3.4), steps=3, segs=3)
    shapes.turned(bm, [(Y(1998.5), mm(10.2)), (Y(1997.6), mm(11.2)), (Y(1990), mm(11.6))], BORE_Z, 32)
    shapes.turned(bm, [(Y(1872), mm(16.4)), (Y(1859.2), mm(16.4)), (Y(BRAKE_COL), mm(15.4))], BORE_Z, 32)


def _brake_bore(bm):
    mesh.cylinder(bm, (0, Y(2010), BORE_Z), (0, Y(1895), BORE_Z), mm(8.2), 24)


def _seat(bm):
    mesh.cylinder(bm, (0, Y(1882), BORE_Z), (0, Y(1850), BORE_Z), mm(12.75), 32)


def _chambers(bm):
    out = 50.0
    for a, b in CHAMBERS:
        lean = SWEEP / 33.0 * (out - 33.0)
        plan = [(a - lean, out), (b - lean, out), (b + SWEEP, 0.0), (b - lean, -out), (a - lean, -out), (a + SWEEP, 0.0)]
        _flat(bm, [(Y(c), mm(x), mm(1.0) if x else 0.0) for c, x in plan], mm(CHAMBER), mm(4.2), steps=2, segs=1)


def build():
    barrel = made("Barrel", _barrel, shading.BARREL, 0.3, (0.0, frame.BREECH_Y, BORE_Z), TURNED, sharp=38, segments=1, cut=_bore)
    made("MuzzleBrake", _brake, shading.BRAKE, 0.45, (0.0, Y(BRAKE_COL), BORE_Z), segments=1, first=(_brake_bore, _seat), cut=_chambers, parent=barrel)
    shapes.crease(made("BarrelSprings", _springs, shading.SPRING, 0.2, angle=TURNED, segments=1), 40)
