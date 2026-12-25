"""The black plastic grips, one screw each, hollowed at the top for the thumb."""
from weapon_kit import mesh
from weapon_kit.pistol import TURNED

from . import frame, relief, shading
from .frame import made, mm, spline

BACK = mm(12.55)
CROWN = 16.3
# the outline, clockwise from the front of the top: (col, row, rounding's reach in mm, drop in mm)
TOP = ((1400, 455, 0.9, 1.2), (1425, 444, 0.8, 1.0), (1530, 442.5, 0.8, 1.0), (1638, 443, 0.8, 1.0), (1662, 449, 1.0, 1.4), (1681, 462, 1.2, 1.8),
       (1694, 482, 1.4, 2.0))
BACK_EDGE = ((1701, 510, 1.5, 2.2), (1703, 550, 1.5, 2.2), (1707, 588, 1.5, 2.2), (1718, 624, 1.5, 2.2), (1738, 662, 1.5, 2.2),
             (1764, 705, 1.5, 2.2), (1790, 750, 1.5, 2.2), (1815, 802, 1.5, 2.2), (1838, 860, 1.5, 2.2), (1874, 965, 1.5, 2.2),
             (1908, 1070, 1.5, 2.2), (1932, 1152, 1.5, 2.2), (1942, 1200, 1.5, 2.2), (1944, 1245, 1.5, 2.2), (1940, 1290, 1.5, 2.2),
             (1931, 1318, 1.5, 2.2), (1915, 1333, 1.6, 2.4))
FOOT = ((1880, 1337, 1.8, 2.6), (1760, 1338, 1.8, 2.8), (1604, 1337, 1.8, 2.6), (1581, 1333, 2.1, 2.6))
FRONT_EDGE = ((1577, 1308, 1.5, 2.2), (1577, 1275, 1.5, 2.2), (1579, 1230, 1.5, 2.2), (1576, 1190, 1.5, 2.2),
              (1562, 1142, 1.5, 2.2), (1530, 1053, 1.5, 2.2), (1496, 955, 1.5, 2.2), (1466, 862, 1.5, 2.2), (1433, 758, 1.5, 2.2),
              (1403, 664, 1.5, 2.2), (1378, 577, 1.5, 2.2), (1368, 535, 1.5, 2.2), (1367, 508, 1.4, 2.1), (1374, 482, 1.2, 1.8))

# the ridge below the thumb's hollow and the one above the foot
THUMB = ((1392, 492), (1420, 499), (1455, 506), (1500, 510), (1540, 509), (1575, 502), (1605, 490), (1626, 477), (1642, 465))
HEEL = ((1602, 1307), (1650, 1294), (1700, 1289), (1760, 1289), (1820, 1294), (1870, 1301), (1912, 1310))


def _middle(row):
    return 1535 + (row - 480) * (1762 - 1535) / (1300 - 480)


def crown(col, row):
    """Half the pistol's width over the grips, in mm."""
    off = (col - _middle(row)) / 170
    return CROWN - 1.3 * min(1.3, off * off)


def _edge():
    pts = []
    for c, r, reach, drop in [*TOP, *BACK_EDGE, *FOOT, *FRONT_EDGE]:
        x = crown(c, r) - 1.9 * max(0.0, min(1.0, (508 - r) / 50)) - (0.9 if r > 1325 else 0.0)
        pts.append((c, r, x, reach, min(drop, x - 12.85)))
    return relief.Edge(relief.inset(pts), 2)


def _lines():
    thumb = spline(THUMB)
    lines = [[(c, r, crown(c, r) - max(0.0, (c - 1600) * 0.03)) for c, r in thumb],
             [(c, r - 9, crown(c, r) - 1.0) for c, r in thumb[1:-3]],
             [(c, r - 24, crown(c, r) - 1.75) for c, r in thumb[4:-6]],
             [(c, r, crown(c, r)) for c, r in HEEL],
             [(c, r + 16, crown(c, r) - 0.55) for c, r in HEEL[1:-1]]]
    for row in (560, 660, 770, 880, 990, 1100, 1210):
        mid = _middle(row)
        lines += [[(c, row, crown(c, row))] for c in (mid - 105, mid - 55, mid, mid + 55, mid + 105)]
    return lines


def _panel(side):
    return lambda bm: relief.surface(bm, [_edge()], _lines(), side, BACK)


def _screws(bm):
    y, z = frame.SCREW
    x = mm(crown(1770, 893)) + mm(0.15)
    for side in (1, -1):
        mesh.lathe(bm, [(0.0, frame.SCREW_R), (mm(1.0), frame.SCREW_R), (mm(1.4), frame.SCREW_R - mm(0.5)), (mm(1.4), 0.0)],
                   (side * (x - mm(1.4)), y, z), (side, 0, 0), 14)


def _wells(bm):
    y, z = frame.SCREW
    x = mm(crown(1770, 893))
    for side in (1, -1):
        mesh.cylinder(bm, (side * (x - mm(1.1)), y, z), (side * (x + mm(3)), y, z), frame.SCREW_R + mm(0.14), 16)


def build():
    for side, name in ((1, "GripLeft"), (-1, "GripRight")):
        made(name, _panel(side), shading.GRIP, 0.3, segments=1, sharp=40, cut=_wells)
    made("GripScrews", _screws, shading.STEEL, 0.15, angle=TURNED, segments=1)
