"""The flat-topped upper receiver and the lower with its long, straight magazine well, both sized for 7.62."""
from mathutils import Matrix
from weapon_kit import mesh, rail
from weapon_kit.shapes import crease, side_slab

from . import frame, shading
from .frame import BORE_Z, P, SEAM, UPPER_HALF, WELL_HALF, Y, Z, made, mm, pts, up

CAVITY = mm(14.0)
RAIL_COLS = (1250.0, 2054.0)
HANDLE_COL = 1245.0
# half of the upper's section: x and height over the bore
SECTION = [(18.0, SEAM + 0.15), (18.0, 13.0), (17.2, 16.0), (12.6, 25.2), (10.4, 27.4)]
PORT = [(1662, 402, 4), (1974, 402, 4), (1974, 486, 0), (1662, 486, 0)]
COVER = [(1643.5, 394, 5), (1991.5, 394, 5), (1991.5, 497.5, 0.5), (1643.5, 497.5, 0.5)]
POCKET = mm(1.7)
REAR_CUT = [(1160, 370), (1181.5, 370), (1181.5, 450), (1300, 532), (1300, 560), (1160, 560)]
TONGUE = mm(15.4)  # how far out the lips lie that reach into the lower, so that no light shows through the seam


def _ring(y, points):
    side = [(mm(x), y, up(z)) for x, z in points]
    return side + [(-x, y, z) for x, y, z in reversed(side)]


def _upper(bm):
    rear, front = Y(1181), Y(frame.RECEIVER_FRONT)
    mesh.loft(bm, [_ring(front, SECTION), _ring(rear, SECTION)])
    for s in (1, -1):
        x0, x1 = sorted((s * mm(14.3), s * TONGUE))
        mesh.box(bm, (x0, Y(2050), up(SEAM - 1.6)), (x1, Y(1290), up(SEAM + 2)))
    _shoulder(bm)
    _deflector(bm)


def _rail(bm):
    with mesh.transformed(bm, Matrix.Translation((0, 0, up(frame.RAIL_TOP)))):
        rail.rail(bm, Y(RAIL_COLS[1]), Y(RAIL_COLS[0]), -mm(5.9), plain=(mm(1), mm(2)))


def _tunnel(bm):
    """The handle's shaft and latch run under the rail."""
    mesh.box(bm, (-mm(6.7), Y(1806), up(12.0)), (mm(6.7), Y(HANDLE_COL - 40), up(28.6)))


def _clear(bm):
    """A cutter that touches nothing: the cut only merges the flat faces between the slots."""
    mesh.box(bm, (mm(200), 0, 0), (mm(201), mm(1), mm(1)))


def _shoulder(bm):
    """The rear swells below a line level with the bore, and stops in a ramp behind the port."""
    for s in (1, -1):
        out, inn = s * (UPPER_HALF + mm(1.3)), s * (UPPER_HALF - mm(1))
        top, foot = [(1352, 452), (1606, 452), (1626, 486), (1640, 530)], [(1352, 531.0), (1638, 531.0)]
        inner = [(1342, 440), (1600, 440), (1632, 484), (1644, 531.0), (1342, 531.0)]
        outer = [(1356, 454), (1594, 454), (1616, 488), (1628, 531.0), (1356, 531.0)]
        mesh.loft(bm, [[(inn, *P(*p)) for p in inner], [(s * (UPPER_HALF - mm(0.05)), *P(*p)) for p in inner],
                       [(out, *P(*p)) for p in outer]])


def _deflector(bm):
    """The wedge behind the port that throws the cases forward."""
    s = -1
    foot = [(1550, 356), (1640.5, 352), (1640.5, 432), (1602, 447), (1560, 446)]
    brow = [(1580, 368), (1637, 366), (1637, 422), (1598, 408), (1580, 398)]
    mesh.loft(bm, [[(s * mm(15), *P(*p)) for p in foot], [(s * (UPPER_HALF + mm(0.4)), *P(*p)) for p in foot],
                   [(s * (UPPER_HALF + mm(7.2)), *P(*p)) for p in brow]])


def _upper_cuts(bm):
    line = [P(*p) for p in REAR_CUT]
    for s in (1, -1):
        mesh.prism(bm, line, *sorted((s * TONGUE, s * mm(30))))
    mesh.prism(bm, [(y + (mm(1.3) if c > 1170 else 0), z) for (y, z), (c, _) in zip(line, REAR_CUT)], -TONGUE, TONGUE)
    # room for the handle: its T behind, its shaft and latch in a tunnel under the rail
    mesh.box(bm, (-mm(30), Y(HANDLE_COL), up(18.9)), (mm(30), Y(1100), up(60)))
    _tunnel(bm)
    mesh.box(bm, (-mm(14.2), Y(1300), up(21.0)), (mm(14.2), Y(HANDLE_COL - 4), up(26.1)))
    mesh.lathe(bm, [(0, CAVITY), (Y(1100) - Y(2040), CAVITY)], (0, Y(2040), BORE_Z), (0, 1, 0), 32)
    mesh.box(bm, (-mm(12.9), Y(2008), up(-30)), (mm(12.9), Y(1684), up(-7)))
    mesh.slab(bm, pts(PORT), -mm(26), -mm(5), 0)


def _pocket(bm):
    mesh.slab(bm, pts(COVER), -mm(26), -(UPPER_HALF - POCKET), 0, segs=4)


# the lower
BODY = [(1138, 379, 4), (1180, 379, 1), (1180, 450, 1), (1299, 532.7, 0.5), (2040, 529.3, 1.5), (2055, 541, 5), (2055, 574, 6), (2038, 589, 4), (2018, 594, 3),
        (2018, 716, 1), (1690, 776, 2), (1674, 783, 1), (1664, 772, 1), (1666, 758, 3), (1682, 728, 7), (1680, 694, 9), (1656, 668, 7), (1528, 667, 6), (1501, 684, 8),
        (1487, 710, 9), (1488, 742, 9), (1502, 766, 4), (1516, 782, 1.5), (1508, 791, 1.5), (1449, 791.5, 1.5), (1449, 667.6, 0), (1303, 667.6, 0),
        (1298, 638, 4), (1272, 606, 8), (1236, 592, 8), (1156, 590.5, 3), (1138, 578, 3)]
HUMP = [(1138.6, 380, 4), (1179.4, 380, 1), (1179.4, 450.6, 1), (1298.4, 533.2, 0.5), (1352, 533.0, 0), (1344, 590, 10), (1296, 612, 14), (1262, 596, 10), (1156, 589.5, 3),
        (1138.6, 577, 3)]
WELL = [(1628, 534.4, 2), (2026, 534.4, 2), (2022.5, 592, 2), (2022.5, 716, 1), (1690, 774, 1), (1688, 700, 9), (1674, 662, 8), (1632, 640, 8)]
LIP = [(1683, 762, 1), (2034, 700.5, 1), (2036, 725, 1.5), (1685, 789, 1.5)]
MOUTH = [(1688.5, 500), (2012.5, 500), (2012.5, 800), (1688.5, 800)]
MOUTH_HALF = mm(13.1)
RIB_COLS, RIB_ROW = (1630.0, 1996.0), 555.5


def _lower(bm):
    mesh.slab(bm, pts(BODY), -frame.LOWER_HALF, frame.LOWER_HALF, mm(1.6), steps=1, segs=5)
    mesh.slab(bm, pts(HUMP), -frame.HUMP_HALF, frame.HUMP_HALF, mm(2.2), steps=1, segs=3)
    mesh.slab(bm, pts(WELL), -WELL_HALF, WELL_HALF, mm(1.4), steps=1, segs=3)
    mesh.slab(bm, pts(LIP), -mm(20.4), mm(20.4), mm(1.8), steps=1, segs=2)
    c0, c1 = RIB_COLS
    for s in (1, -1):
        start = Y(c0 if s < 0 else 1672.0)  # it stops short of the bolt catch on the left
        line = [(0, mm(0.6)), (mm(0.7), mm(2.3)), (mm(2.4), mm(3.2)), (start - Y(c1), mm(3.2))]
        mesh.lathe(bm, line, (s * mm(17.3), start, Z(RIB_ROW, 1800)), (0, -1, 0), 10)
    _fences(bm)


def _fences(bm):
    """The guard round the magazine's button on the right, and the shelf under the bolt catch on the left."""
    fence = [(1632, 575, 0), (1628, 612, 3), (1634, 640, 5), (1656, 652, 5), (1692, 650, 5), (1701, 634, 4), (1701, 604, 0)]
    side_slab(bm, -1, mesh.strip(mesh.fillet(pts(fence), 0.0, 2, closed=False), mm(2.2)), WELL_HALF - mm(3), WELL_HALF + mm(1.7), mm(0.7))
    side_slab(bm, 1, pts([(1690, 600, 2), (1800, 600, 2), (1800, 610, 2), (1690, 610, 2)]), WELL_HALF - mm(2), WELL_HALF + mm(1.9), mm(0.7))


BUTTON = (1662.0, 610.0)


def _lower_cuts(bm):
    mesh.prism(bm, [P(*p) for p in MOUTH], -MOUTH_HALF, MOUTH_HALF)
    mesh.lathe(bm, [(0, CAVITY + mm(1.2)), (mm(80), CAVITY + mm(1.2))], (0, Y(1360), BORE_Z), (0, 1, 0), 32)
    mesh.box(bm, (-mm(4.4), Y(1564), Z(690)), (mm(4.4), Y(1500), Z(590)))
    c, r = BUTTON
    mesh.slab(bm, pts([(c - 19, r - 25, 4), (c + 19, r - 25, 4), (c + 19, r + 25, 4), (c - 19, r + 25, 4)]), -mm(30), -(WELL_HALF - mm(2.6)), 0)


# (col, row, radius, how far it stands out on the right, on the left)
PINS = ((1323, 557, 6.2, 1.5, 0.0), (2028, 556, 6.2, 1.5, 0.0), (1607, 593, 1.7, 0.5, 0.5), (1523, 627, 1.9, 0.5, 0.5), (1482.5, 777, 1.7, 0.4, 0.4),
        (1671, 777, 1.7, 0.4, 0.4))


def _pins(bm):
    for c, r, k, right, left in PINS:
        half = frame.HUMP_HALF if c < 1400 else WELL_HALF if c > 1900 else frame.LOWER_HALF
        at = P(c, r)
        for s, high in ((-1, right), (1, left)):
            if high:
                n = 16 if k > 3 else 8
                mesh.lathe(bm, [(-mm(1), mm(k)), (mm(high - 0.4), mm(k)), (mm(high), mm(k - 0.6)), (mm(high + 0.12), 0.0)], (s * half, *at), (s, 0, 0), n)
        if not left:  # the pins' far ends are smaller and dished
            mesh.lathe(bm, [(-mm(3), mm(3.9)), (mm(1.0), mm(3.9)), (mm(1.4), mm(3.5)), (mm(1.4), mm(1.9)), (mm(1.1), mm(1.6)), (mm(1.1), 0.0)], (half, *at), (1, 0, 0), 14)


GUARD = [(1490, 779, 2), (1640, 779.5, 0), (1668, 768, 3), (1680, 776, 2), (1672, 789, 2.5), (1640, 789.5, 0), (1490, 789.5, 2)]


def _guard(bm):
    mesh.slab(bm, pts(GUARD), -mm(7.4), mm(7.4), mm(1.0), steps=2)


def build():
    upper = made("Upper", _upper, shading.RECEIVER, 0.35, angle=179, sharp=28, segments=1, first=(_upper_cuts,), cut=_pocket)
    made("UpperRail", _rail, shading.RECEIVER, 0.2, angle=179, sharp=30, segments=1, parent=upper, cut=_clear)
    lower = made("Lower", _lower, shading.RECEIVER, 0.3, angle=179, sharp=50, segments=1, cut=_lower_cuts)
    crease(made("Pins", _pins, shading.STEEL, 0.2, angle=179, segments=1, parent=lower), 34)
    made("TriggerGuard", _guard, shading.RECEIVER, 0.2, angle=60, segments=1, parent=lower)
    return upper, lower
