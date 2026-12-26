"""The black plastic handguards with their steel ends, and the pistol grip."""
import math

from weapon_kit import mesh
from weapon_kit.ak import furniture as ak
from weapon_kit.shapes import across, crease, lerp_line, smooth, turned

from . import shading
from .frame import BORE_Z, GAS_Z, P, Y, Z, line, made, mm, pts, sections

# column, foot row, top row, half width, foot radius
LOWER = [(959.2, 161, 90, 20.4, 12.5), (962.6, 166.6, 89, 21.4, 14), (967, 171.6, 89, 21.7, 14.4), (973, 175.4, 89, 21.9, 14.5),
         (979.6, 177.2, 88.9, 22.0, 14.5), (986.6, 177.5, 88.8, 22.0, 14.5), (994, 175.8, 88.6, 22.0, 14.5),
         (1001.6, 172, 88.5, 22.0, 14.5), (1010, 167.6, 88.4, 21.9, 14.5), (1019, 163.8, 88.3, 21.8, 14.5),
         (1030, 160.9, 88.1, 21.8, 14.5), (1044, 158.7, 88, 21.7, 14.5), (1064, 157.4, 87.8, 21.6, 14.5), (1180, 153.4, 86.8, 21.0, 14.5),
         (1238, 151.2, 86.2, 20.6, 14.5), (1248, 150.8, 86.2, 20.4, 14.5), (1250.6, 149.4, 87.2, 19.6, 13.8)]
STATIONS = (959.2, 963.6, 973, 979.6, 986.6, 994, 1001.6, 1010, 1019, 1030, 1044, 1064, 1067, 1070, 1074, 1078, 1180, 1190, 1226, 1230, 1235,
            1248, 1250.6)
# the hand's hollow: how deep, its ends, and the row of the ledge over it
HOLLOW = 2.4
HOLLOW_ENDS = ((1064, 1078), (1226, 1235))
LEDGE = [(1064, 121), (1078, 119.4), (1180, 113.6), (1190, 119.4), (1250, 119.4)]
TOP_R = 1.8
# grooves: first column, last column, row of the middle, height in rows, depth in mm
GROOVES = [(964.6, 1186, 98.4, 4.6, 1.2), (964.6, 1186, 106.6, 4.6, 1.2), (964.6, 1054, 114.8, 5.0, 1.8), (964.6, 1054, 123.2, 5.0, 1.8),
           (964.6, 1054, 131.6, 5.0, 1.8), (964.6, 1054, 140.0, 5.0, 1.8), (964.6, 1024, 148.4, 4.0, 1.5)]
# the pockets between the short upright ribs
POCKETS = [(1191, 1199.6), (1202.6, 1211.2), (1214.2, 1222.8), (1225.8, 1233.6)]
POCKET_ROWS, POCKET_DEEP = (95.6, 117.4), 1.4

UPPER = [(1061.4, 79.4, 35, 15.4, 2, 13.4), (1064.4, 80, 33, 16.6, 2, 14.8), (1078, 80, 32, 17.2, 2, 15.4), (1150, 80, 32, 17.3, 2, 15.5),
         (1205, 80, 33.4, 16.9, 2, 15.2), (1238, 80, 35.4, 16.2, 2, 14.5), (1248.6, 80, 37.4, 15.4, 2, 13.7), (1251, 79.4, 39.4, 14.2, 2, 12.5)]
FERRULES = ([(1049.6, 80, 35.6, 14.6, 2, 13.0), (1051.4, 81.4, 33, 16.4, 2, 14.8), (1060.4, 81.4, 33, 16.4, 2, 14.8),
             (1062.4, 80, 35.6, 14.6, 2, 13.0)],
            [(1250, 80.4, 39.6, 13.8, 2, 12.4), (1252, 82.4, 36.4, 15.8, 2, 14.2), (1262, 82.4, 36.4, 15.8, 2, 14.2),
             (1265, 80.4, 40.4, 13.4, 2, 12.0)])
TUBE_END = [(1050, 10.2), (1049, 12.0), (1043.4, 12.0), (1041, 11.2)]
CAP = [(1249.8, 148.6, 87.6, 19.4, 13.4, 3.4), (1251.6, 150.8, 85.0, 21.0, 14.8, 4), (1267, 150.4, 84.8, 20.9, 14.8, 4),
       (1269, 148.6, 87.0, 19.6, 13.6, 3.4)]
CLAMP = [(1268, 100, 0), (1268, 88, 1), (1281, 88, 1.6), (1284.6, 92, 1.6), (1284.6, 100, 0)]

# front strap, back strap, half width
GRIP = [((600, 185.4), (497.4, 187), 14.0), ((601, 193), (497.2, 194), 14.2), ((601.2, 199), (497.4, 200.4), 14.2),
        ((601.2, 201.4), (498, 203), 13.4), ((601.2, 212), (503, 212), 13.4), ((601, 223), (506, 221), 13.4),
        ((598.6, 229.6), (506.6, 227.4), 13.4), ((588.6, 232.4), (506, 233), 13.4), ((582.4, 240), (504.2, 240), 13.4),
        ((577.4, 252), (500.6, 252), 13.5), ((566.4, 285), (491.4, 285), 13.9), ((555, 319), (481.4, 317), 14.4),
        ((548, 341), (473.6, 338), 14.7), ((546.4, 350), (471, 347), 14.8), ((548.6, 359), (470.6, 355), 14.8),
        ((549.4, 367), (473.4, 363), 14.4), ((546.6, 374.4), (480.4, 369.4), 13.4), ((540.6, 379.4), (492, 374.2), 11.4),
        ((532, 382), (506, 378.6), 7.6), ((526, 382.4), (514, 381.2), 3.4)]
MOUNT = [(500, 180, 0), (601, 178, 0), (601, 187.4, 0.8), (500, 189, 0.8)]


def _at(col):
    """The lower half's foot, top, half width and foot radius at a column."""
    return [lerp_line([(r[0], r[k]) for r in LOWER], col) for k in (1, 2, 3, 4)]


def _ledge(col):
    return lerp_line(LEDGE, col)


def _hollow(col):
    (a, b), (c, d) = HOLLOW_ENDS
    return HOLLOW * smooth((col - a) / (b - a)) * smooth((d - col) / (d - c))


def _side(col):
    """(half width, height) up the lower half's right side, the middle of its foot first, in metres."""
    foot, top, half, r = _at(col)
    half, r, z0, z1 = mm(half), mm(r), Z(foot), Z(top)
    deep = mm(_hollow(col))
    out = []
    for k in range(7):
        a = math.radians(-90 + 90 * k / 6)
        fade = smooth((k - 1) / 3)
        out.append((half - r + r * math.cos(a) - deep * fade, z0 + r + r * math.sin(a)))
    ledge = max(Z(_ledge(col)), out[-1][1] + mm(0.8))
    e = mm(TOP_R)
    out += [(half - deep, ledge), (half, ledge + mm(0.9)), (half, z1 - e), (half - e * 0.3, z1 - e * 0.3), (half - e, z1)]
    return out


def _lower(bm):
    rings = []
    for col in STATIONS:
        side = _side(col)
        rings.append([(x, Y(col), z) for x, z in side + [(-x, z) for x, z in reversed(side)]])
    mesh.loft(bm, rings)


def _width(col, z):
    side = _side(col)
    for (x0, a), (x1, b) in zip(side, side[1:]):
        if a <= z <= b and b > a:
            return x0 + (x1 - x0) * (z - a) / (b - a)
    return side[-1][0]


def _sunk(bm, s, cols, rows, deep):
    """Cutter that sinks a rectangle to an even depth below the side it lies on."""
    rings = []
    z1, z0 = Z(rows[0]), Z(rows[1])
    for col in cols:
        inner = [(_width(col, z) - mm(deep), z) for z in (z0, z1)]
        ring = [(inner[0][0], z0), (mm(30), z0), (mm(30), z1), (inner[1][0], z1)]
        rings.append([(s * x, Y(col), z) for x, z in ring])
    mesh.loft(bm, rings)


def _lower_cuts(bm):
    for s in (1, -1):
        for c0, c1, row, high, deep in GROOVES:
            cols = [c0, 1010, 1040, c1] if c1 < 1060 and c1 > 1040 else [c0, 1010, c1] if c1 < 1060 else [c0, 1010, 1064, c1]
            _sunk(bm, s, cols, (row - high / 2, row + high / 2), deep)
        for c0, c1 in POCKETS:
            _sunk(bm, s, (c0, c1), POCKET_ROWS, POCKET_DEEP)


def _lower_channel(bm):
    """The barrel lies in the open top, so that light shows between the halves."""
    mesh.box(bm, (-mm(13.0), Y(1244), Z(97)), (mm(13.0), Y(966), Z(70)))


def _guard(table):
    return lambda bm: ak.guard(bm, sections(table), 8)


def _ferrules(bm):
    for table in FERRULES:
        ak.guard(bm, sections(table), 5)
    turned(bm, line(TUBE_END), GAS_Z, 24)


def _cap(bm):
    """The steel cap on the lower half, and the clamp and pin that hold it to the barrel."""
    ak.guard(bm, sections(CAP), 5)
    turned(bm, line([(1287.2, 9.2), (1285.8, 10.2), (1266, 10.2)]), BORE_Z, 24)
    mesh.slab(bm, pts(CLAMP), -mm(6.6), mm(6.6), mm(1.0), steps=1)
    across(bm, P(1277, 94), mm(2.4), -mm(8.4), mm(8.4), 12, mm(0.5))


def _grip(bm):
    ak.grip(bm, [(P(*f), P(*b), mm(h)) for f, b, h in GRIP], square=3.3, count=24)


def build():
    plastic, steel = shading.PLASTIC, shading.STEEL
    made("HandguardLower", _lower, plastic, 0.3, angle=179, sharp=36, segments=1, first=(_lower_channel,), cut=_lower_cuts)
    crease(made("HandguardUpper", _guard(UPPER), plastic, 0.3, angle=179, segments=1), 45)
    crease(made("UpperFerrules", _ferrules, steel, 0.2, angle=179, segments=1), 35)
    crease(made("HandguardCap", _cap, steel, 0.2, angle=179, segments=1), 35)
    crease(made("Grip", _grip, shading.GRIP, 0.3, angle=179, segments=1), 50)
    made("GripMount", lambda bm: mesh.slab(bm, pts(MOUNT), -mm(12.6), mm(12.6), mm(0.8), steps=1), steel, 0.3, segments=1)
