import math

from weapon_kit import mesh
from weapon_kit.decal import Decal as PanelDecal
from weapon_kit.engraving import SIGN
from weapon_kit.markings import Decal, _text_tris

from . import frame
from .frame import PREFIX, P, Y, Z, mm, spline

# (text, column of its middle, row of its top, height, spacing, how much narrower)
LEFT = (("CZ  75  B", 791, 147, mm(4.1), 1.0, 1.01), ("CAL. 9 LUGER", 1012, 158, mm(2.2), 1.0, 0.95),
        ("MADE IN", 835, 266, mm(1.9), 1.12, 1.4), ("CZECH REPUBLIC", 835, 293, mm(1.9), 1.12, 1.4))
RIGHT = (("K 4172", 760, 160, mm(2.4), 1.1, 0.9), ("K 4172", 860, 262, mm(2.4), 1.1, 0.9),
         ("CAL. 9 LUGER", 905, 306, mm(1.9), 1.05, 0.9))
BADGE, BADGE_R = (639, 166), mm(3.2)
# the marks that line up when the slide is drawn back to take the pistol apart
WITNESS = (((1690, 178), (1690, 206)), ((1736, 216), (1735, 240)))
COLS, ROWS = (560.0, 1780.0), (330.0, 110.0)

FIELD = spline(((1386, 507), (1420, 514), (1460, 524), (1505, 529), (1550, 526), (1585, 516), (1615, 501), (1636, 484),
                (1652, 476), (1667, 484), (1681, 502))) + \
    spline(((1686, 535), (1688, 570), (1694, 605), (1712, 648), (1745, 706), (1772, 755), (1798, 808), (1820, 866), (1855, 968),
            (1889, 1073), (1912, 1152), (1922, 1200), (1924, 1250), (1917, 1309))) + \
    spline(((1870, 1301.5), (1810, 1294), (1750, 1289), (1700, 1289), (1650, 1294), (1600, 1307))) + \
    spline(((1600, 1270), (1601, 1230), (1597, 1186), (1582, 1138), (1550, 1050), (1516, 952), (1485, 858), (1452, 755), (1422, 660),
            (1396, 572), (1386, 530)))
DISC, DISC_R = (1762, 1187), mm(5.1)

_made = {}


def _ring(u, v, r, width, n=40):
    pts = [(u + r * math.cos(2 * math.pi * k / n), v + r * math.sin(2 * math.pi * k / n)) for k in range(n + 1)]
    return [mesh.strip([a, b], width) for a, b in zip(pts, pts[1:])]


def _side(side):
    s = SIGN[side]
    u0, u1 = sorted(s * Y(c) for c in COLS)
    d = Decal(PREFIX + "_Marks" + side.title(), (u0, Z(ROWS[0]), u1 - u0, Z(ROWS[1]) - Z(ROWS[0])))
    for text, col, row, size, spacing, narrow in LEFT if side == "left" else RIGHT:
        y, z = P(col, row)
        for t in _text_tris(text, size, 0.0, z - size, spacing=spacing):
            t[:, 0] = t[:, 0] * narrow + s * y
            d.tris.append(t)
    if side == "left":
        y, z = P(*BADGE)
        for quad in _ring(y, z, BADGE_R, mm(0.32)):
            d.shape(quad, 0.0, 0.0, 1.0)
        for line in WITNESS:
            d.shape(mesh.strip([P(*p) for p in line], mm(0.25)), 0.0, 0.0, 1.0)
    return d


def decal(side):
    if side not in _made:
        _made[side] = _side(side)
    return _made[side]


def _circle(u, v, r, n=40):
    return [(u + r * math.cos(2 * math.pi * k / n), v + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def _panel(side):
    """The chequered field ("white"), the plain disc and the screw's well in it ("red")."""
    s = SIGN[side]
    field = [(s * y, z) for y, z in (P(*p) for p in FIELD)]
    us, vs, m = [p[0] for p in field], [p[1] for p in field], mm(2)
    d = PanelDecal(PREFIX + "_Panel" + side.title(), (min(us) - m, min(vs) - m, max(us) - min(us) + 2 * m,
                                                      max(vs) - min(vs) + 2 * m))
    d.shape(field, cut=False, paint="white")
    y, z = P(*DISC)
    d.shape(_circle(s * y, z, DISC_R), cut=False, paint="red")
    for quad in _ring(s * y, z, DISC_R - mm(0.15), mm(0.45)) + _ring(s * y, z, DISC_R - mm(0.95), mm(0.18)):
        d.shape(quad)
    y, z = frame.SCREW
    d.shape(_circle(s * y, z, frame.SCREW_R + mm(0.35)), cut=False, paint="red")
    return d


def panel(side):
    key = "panel_" + side
    if key not in _made:
        _made[key] = _panel(side)
    return _made[key]


def names():
    return [PREFIX + n + s for n in ("_Marks", "_Panel") for s in ("Left", "Right")]
