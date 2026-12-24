from weapon_kit import mesh
from weapon_kit.hk_rifle.marks import SIGN
from weapon_kit.markings import Decal
from weapon_kit.pictograms import pictogram

from . import lower
from .frame import PREFIX, Y, Z, mm

RED_BELOW = Z(224.0)
SPAN = (570.0, 1112.0)
ROWS = (130.0, 316.0)
BOOST = 1.5
# HK's initials, slanted, as strokes: (x, y) with the height 1
HK = (((0.10, 0), (0.24, 1)), ((0.52, 0), (0.66, 1)), ((0.17, 0.5), (0.59, 0.5)),
      ((0.78, 0), (0.92, 1)), ((0.85, 0.5), (1.32, 1)), ((0.88, 0.55), (1.22, 0)))
GRIP_PANEL = ((676, 303), (722, 303), (724, 334), (657, 449), (603, 418))
BACK_LINES = 5


def _box(d, s, c0, c1, r0, r1, **kw):
    # the bullets point at the magazine on both sides, as HK draws them
    pictogram(d, s * Y(c0), s * Y(c1), Z(r1), Z(r0), nose=-s if s > 0 else 1, **kw)


def _logo(d, s, left, base, size):
    """(left, base) is the reading left end, as u and z."""
    for a, b in HK:
        d.shape(mesh.strip([a, b], 0.13), left, base, size, filled=True)


def _decal(side):
    s = SIGN[side]
    u0, u1 = sorted(s * Y(c) for c in SPAN)
    d = Decal(PREFIX + "_Markings" + side.title(), (u0, Z(ROWS[1]), u1 - u0, Z(ROWS[0]) - Z(ROWS[1])))
    _box(d, s, 701, 718, 207, 216, count=1, crossed=True)
    _box(d, s, 671.5, 689, 232.5, 242, count=1)
    _box(d, s, 684, 742, 251, 260, count=4, open_end=True,
         lead=((s * Y(727.5), Z(251)), (s * Y(731.5), Z(243.5))))
    d.shape(mesh.strip([(s * Y(727), Z(216.5)), (s * Y(738), Z(222))], mm(1.0)), 0.0, 0.0, 1.0, filled=True)
    if side == "left":
        _logo(d, s, s * Y(978), Z(174), mm(6.4))
        d.text(["UMP"], s * Y(925), Z(162), height=mm(4.6), spacing=1.05)
        d.text(["Heckler & Koch GmbH", "Made in Germany"], s * Y(898), Z(161), height=mm(2.3), align="LEFT")
        d.text(["161-001337"], s * Y(1077), Z(167.6), height=mm(2.6))
        d.text(["DE   BP"], s * Y(1078), Z(142), height=mm(2.4))
    else:
        d.text(["AE"], s * Y(881), Z(147.5), height=mm(3.2), filled=True)
        _logo(d, s, s * Y(980.5), Z(160.5), mm(6.0))
        d.text([".45", "Auto"], s * Y(987), Z(166), height=mm(3.0), pitch=1.5, filled=True)
    return d


def _panel(side):
    """The grip's checkering, as a height map."""
    s = SIGN[side]
    cols = [c for c, _ in GRIP_PANEL] + [570, 660]
    u0, u1 = sorted((s * Y(min(cols)), s * Y(max(cols))))
    d = Decal(PREFIX + "_Grip" + side.title(), (u0, Z(455), u1 - u0, Z(298) - Z(455)))
    poly = [(s * Y(c), Z(r)) for c, r in GRIP_PANEL]
    if mesh.area(poly) < 0:
        poly.reverse()
    pitch, k = mm(1.5), 0
    lo, hi = min(p[1] for p in poly), max(p[1] for p in poly)
    left, right = min(p[0] for p in poly), max(p[0] for p in poly)
    v = lo
    while v < hi:
        u = left + (pitch / 2 if k % 2 else 0.0)
        while u < right:
            if all((b[0] - a[0]) * (v - a[1]) - (b[1] - a[1]) * (u - a[0]) > 0
                   for a, b in zip(poly, poly[1:] + poly[:1])):
                d.shape(((-0.46, 0), (0, -0.5), (0.46, 0), (0, 0.5)), u, v, pitch * 0.9)
            u += pitch
        v += pitch * 0.6
        k += 1
    for i in range(BACK_LINES):
        t = 1.6 + 1.9 * i
        a, b = (644 + t, 303 + t * 0.5), (579 + t, 408 + t * 0.55)
        d.shape(mesh.strip([(s * Y(a[0]), Z(a[1])), (s * Y(b[0]), Z(b[1]))], mm(0.4)), 0.0, 0.0, 1.0)
    return d


_made = {}


def _once(key, make, side):
    if (key, side) not in _made:
        _made[key, side] = make(side)
    return _made[key, side]


def decal(side):
    return _once("marks", _decal, side)


def panel(side):
    return _once("panel", _panel, side)


def names():
    return [d.name for d in _made.values()]


def on_markings(face):
    c, n = face.calc_center_median(), face.normal
    return (abs(n.x) > 0.9 and abs(c.x) > lower.HALF - mm(1.0) and Y(SPAN[1]) < c.y < Y(SPAN[0])
            and Z(ROWS[1]) < c.z < Z(ROWS[0]))
