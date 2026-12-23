import bisect
import math

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame, shading
from .frame import P, Y, Z, mm
from .settle import settle

FORE_FRONT, FORE_REAR = 333.0, 994.0
FORE_TOP, FORE_BELT = 88.0, 153.0
FORE_FLOOR = [(333, 168.5), (400, 171), (500, 174.5), (600, 178.5), (700, 182.5), (800, 186),
              (870, 187.5), (994, 187.5)]
FORE_HALF = [(333, 22.0), (420, 22.6), (800, 24.4), (860, 25.2), (994, 25.5)]
GROOVE = (790.0, 828.0)
GROOVE_DEPTH = 5.0
FORE_COLS = (337, 345, 440, 640, 790, 800, 809, 818, 828, 870, 986)
FORE_STEPS = (3, 1, 1, 1, 3)
CLIP = (846.0, 125.0)
VENTS = (378.0, 428.0)
BOLTS = (460.0, 492.0, 524.0, 868.0)

TOP = [(1541, 69), (1550, 73.5), (1562, 84), (1575, 95.5), (1588, 103.5), (1600, 108.5),
       (1625, 114), (1650, 116), (1966, 115.5)]
FLOOR = [(1541, 198), (1565, 198.5), (1585, 203), (1600, 207.5), (1625, 217.8), (1937, 332),
         (1966, 332.5)]
# half widths: under the crown, at the belly, over the toe line
HALVES = [(1541, 13.0, 18.2, 15.5), (1560, 12.8, 17.8, 14.8), (1585, 12.8, 17.0, 13.8),
          (1620, 13.6, 16.6, 13.2), (1700, 14.6, 17.4, 13.4), (1850, 15.8, 19.2, 14.4),
          (1966, 16.6, 20.4, 15.2)]
COLS = (1544, 1550, 1558, 1566, 1575, 1585, 1596, 1610, 1628, 1650, 1700, 1850, 1937, 1964)
STOCK_STEPS = (5, 3, 4)
SEAM = [(112, 1950), (130, 1954), (150, 1955.5), (180, 1954), (230, 1950), (290, 1947),
        (336, 1943)]
HEEL = [(112, 1968), (114, 1975), (117, 1981), (121, 1990), (127, 1997), (134, 1998.5), (150, 1994.5),
        (175, 1989), (200, 1986), (225, 1984), (250, 1983), (275, 1983.5), (300, 1985),
        (315, 1986), (328, 1983), (332, 1978), (335, 1970)]
BOW = mm(3.6)
PAD_GROW = mm(1.35)
SLING = (1742.0, 1815.0, 177.0, 229.0)
SLING_BAR = 1795.0
RIVETS = ((1916.0, 188.0), (1911.0, 254.0))


def _at(points, x, k=1):
    xs = [p[0] for p in points]
    i = max(1, min(len(points) - 1, bisect.bisect_left(xs, x)))
    a, b = points[i - 1], points[i]
    return a[k] + (b[k] - a[k]) * min(1.0, max(0.0, (x - a[0]) / (b[0] - a[0])))


def _ring(col, side, steps):
    """A closed ring from the right-hand corners, bottom to top, mirrored to the left."""
    poly = side + [(-x, z, r) for x, z, r in reversed(side)]
    loop = mesh.fillet(poly, 0.0, steps=list(steps) + list(reversed(steps)))
    return [(x, Y(col), z) for x, z in loop]


def _fore_side(col, inset=0.0):
    top, floor, belt = Z(FORE_TOP) - inset, Z(_at(FORE_FLOOR, col)) + inset, Z(FORE_BELT)
    w = mm(_at(FORE_HALF, col)) - inset
    t = min(1.0, max(0.0, (col - GROOVE[0]) / (GROOVE[1] - GROOVE[0])))
    cut = mm(0.25) + mm(GROOVE_DEPTH) * (1 - t * t * (3 - 2 * t))
    low = w - cut
    return [(low - mm(1.6), floor, mm(9)), (low, belt - mm(4.5), mm(2.5)),
            (w, belt, mm(2.5)), (w + mm(0.4), (belt + top) / 2, mm(60)),
            (w - mm(1.6), top, mm(5.5))]


def _handguard(bm):
    rings = [_ring(FORE_FRONT, _fore_side(FORE_FRONT, mm(2.6)), FORE_STEPS),
             _ring(FORE_FRONT + 0.8, _fore_side(FORE_FRONT, mm(1.2)), FORE_STEPS)]
    rings += [_ring(c, _fore_side(c), FORE_STEPS) for c in FORE_COLS]
    rings += [_ring(FORE_REAR - 2, _fore_side(FORE_REAR, mm(0.6)), FORE_STEPS),
              _ring(FORE_REAR, _fore_side(FORE_REAR, mm(2.0)), FORE_STEPS)]
    mesh.loft(bm, rings)


def _handguard_cuts(bm):
    c, r = CLIP
    x = mm(_at(FORE_HALF, c))
    seat = [(*P(c - 20, r - 17), mm(1)), (*P(c + 20, r - 17), mm(1)), (*P(c + 20, r + 17), mm(1)),
            (*P(c - 20, r + 17), mm(1))]
    mesh.slab(bm, seat, x - mm(2.6), x + mm(6), mm(0.4), steps=1)
    floor = Z(_at(FORE_FLOOR, VENTS[0]))
    y0, y1 = Y(VENTS[0]), Y(VENTS[1])
    slot = [(-mm(3), y0, mm(2.9)), (mm(3), y0, mm(2.9)), (mm(3), y1, mm(2.9)),
            (-mm(3), y1, mm(2.9))]
    with mesh.transformed(bm, _LAY):
        mesh.prism(bm, mesh.fillet(slot, 0.0, 4), floor - mm(8), floor + mm(4))
    for col in BOLTS:
        z = Z(_at(FORE_FLOOR, col))
        mesh.cylinder(bm, (0, Y(col), z - mm(3)), (0, Y(col), z + mm(3)), mm(3.0), 14)


_LAY = mesh.Matrix(((0, 1, 0, 0), (0, 0, 1, 0), (1, 0, 0, 0), (0, 0, 0, 1)))


def _clip(bm):
    """The sling stud's spring plate let into the forend's left side."""
    c, r = CLIP
    x = mm(_at(FORE_HALF, c))
    plate = [(*P(c - 16, r - 15), mm(1)), (*P(c + 6, r - 15), mm(3)), (*P(c + 14, r), mm(4)),
             (*P(c + 6, r + 15), mm(3)), (*P(c - 16, r + 15), mm(1))]
    mesh.slab(bm, plate, x - mm(3.4), x + mm(0.6), mm(0.7), steps=1)
    y, z = P(c - 3, r - 2)
    mesh.lathe(bm, [(0, 0), (0, mm(5.0)), (mm(4.4), mm(5.0)), (mm(5.0), mm(4.4)),
                    (mm(5.0), mm(3.2)), (mm(3.0), mm(2.8)), (mm(3.0), 0)],
               (x - mm(0.5), y, z), (1, 0, 0), 14)


def _stock_side(col, grow=0.0):
    top, floor = Z(_at(TOP, col)) + grow, Z(_at(FLOOR, col)) - grow
    ht, hb, hf = (mm(_at(HALVES, col, k)) + grow for k in (1, 2, 3))
    belly = top - (top - floor) * 0.40
    return [(hf, floor, mm(11)), (hb, belly, mm(45)), (ht, top, mm(13.5))]


def _stock(bm):
    rings = [_ring(COLS[0] - 8.0, _stock_side(COLS[0], -mm(1.8)), STOCK_STEPS),
             _ring(COLS[0] - 2.0, _stock_side(COLS[0], -mm(0.6)), STOCK_STEPS)]
    rings += [_ring(c, _stock_side(c), STOCK_STEPS) for c in COLS]
    mesh.loft(bm, rings)


def half_at(col, z, grow=0.0):
    pts = sorted((pz, x) for x, _, pz in _ring(col, _stock_side(col, grow), STOCK_STEPS) if x > 0)
    return _at(pts, z)


def _stock_cuts(bm):
    """The left-hand sling opening: a shallow seat round a deep square pocket."""
    c0, c1, r0, r1 = SLING
    x = half_at((c0 + c1) / 2, Z(r0))
    seat = [(*P(c0, r0 - 6), mm(1.5)), (*P(c1 + 6, r0 - 6), mm(1.5)), (*P(c1 + 6, r1 + 7), mm(1.5)),
            (*P(c0, r1 + 7), mm(1.5))]
    mesh.slab(bm, seat, x - mm(3.0), x + mm(8), mm(0.8), steps=1)
    pocket = [(*P(c0, r0), mm(1.5)), (*P(c1, r0), mm(1.5)), (*P(c1, r1), mm(1.5)),
              (*P(c0, r1), mm(1.5))]
    mesh.slab(bm, pocket, x - mm(17), x + mm(6), mm(1.0), steps=1)
    for col, row in RIVETS:
        y, z = P(col, row)
        for side in (1, -1):
            mesh.cylinder(bm, (side * mm(8), y, z), (side * mm(30), y, z), mm(6.6), 14)


def _butt(bm):
    """Level rings up the pad: the heel's hollow in side view comes from HEEL, the hollow
    across it from BOW."""
    col = COLS[-1]
    top, floor = Z(_at(TOP, col)) + PAD_GROW, Z(_at(FLOOR, col)) - PAD_GROW
    zs = [floor + mm(d) for d in (0.0, 0.5, 1.6, 3.4, 6.0, 9.5)]
    n = 9
    zs += [floor + mm(9.5) + (top - floor - mm(20)) * k / n for k in range(1, n)]
    zs += [top - mm(d) for d in (10.5, 7.5, 5.0, 3.0, 1.5, 0.5, 0.0)]
    rings = []
    for i, z in enumerate(zs):
        row = frame.GRIP_ROW - z / frame.px(1)
        h = max(mm(2.0), half_at(col, min(max(z, floor + mm(0.02)), top - mm(0.02)), PAD_GROW))
        front, rear = Y(_at(SEAM, row)), Y(_at(HEEL, row)) + mm(0.9)
        r = min(mm(4.5), h * 0.6)
        across = []
        for k in range(4):
            a = math.pi / 2 * k / 3
            across.append((h - r + r * math.cos(a), rear - r + r * math.sin(a)))
        across.append(((h - r) * 0.5, rear))
        right = [(h, front)] + across
        ring = right + [(0.0, rear)] + [(-x, y) for x, y in reversed(right)]
        rings.append([(x, y - (BOW * (1 - min(1.0, abs(x) / h) ** 2) * min(1.0, h / mm(14))
                               if y > rear - r * 1.01 else 0.0), z) for x, y in ring])
    mesh.loft(bm, rings)


def _fittings(bm):
    c0, c1, r0, r1 = SLING
    x = half_at((c0 + c1) / 2, Z(r0)) - mm(7.5)
    mesh.cylinder(bm, (x, Y(SLING_BAR), Z(r0 - 4)), (x, Y(SLING_BAR), Z(r1 + 4)), mm(1.7), 10)
    for col, row in RIVETS:
        y, z = P(col, row)
        x = half_at(col, z)
        for side in (1, -1):
            mesh.lathe(bm, [(-mm(9), 0), (-mm(9), mm(5.6)), (-mm(1.5), mm(5.6)),
                            (-mm(1.5), mm(8.2)), (mm(1.0), mm(8.2)), (mm(1.8), mm(7.4)),
                            (mm(1.8), mm(5.6)), (mm(0.6), mm(4.7)), (-mm(8), mm(4.5)),
                            (-mm(8), 0)],
                       (side * x, y, z), (side, 0, 0), 12)


def _made(name, build, material, width, angle=frame.BEVEL_ANGLE, **kw):
    ob = finish(part("G3A3_" + name, "Base", build, material), mm(width), angle=angle, **kw)
    return settle(ob) if "cut" in kw else ob


def build():
    _made("Handguard", _handguard, shading.FURNITURE, 0.6, segments=1, cut=_handguard_cuts)
    _made("SlingStud", _clip, shading.STEEL, 0.3, segments=1)
    _made("Stock", _stock, shading.FURNITURE, 0.6, segments=1, cut=_stock_cuts)
    _made("ButtPlate", _butt, shading.BUTT, 0.2, segments=1)
    _made("StockFittings", _fittings, shading.STEEL, 0.25, angle=frame.TURNED)
