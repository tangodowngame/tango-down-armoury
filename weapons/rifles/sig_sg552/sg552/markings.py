"""The selector's red and white settings, the rear sight's white marks, and the serial numbers."""
import math

from weapon_kit import mesh
from weapon_kit.markings import Decal

from .frame import K, PREFIX, Y, Z, mm

SIGN = {"left": 1, "right": -1}
BOOST = 1.6
WINDOW = {"left": (490.0, 745.0, 172.0, 120.0), "right": (485.0, 775.0, 173.0, 34.0)}
SERIAL, SHORT_SERIAL = "A 0123455", "3455"
FIRE = {("left", "white"): (("S", 537.5, 142.2),), ("left", "red"): (("1", 525.4, 136.4), ("3", 512.4, 139.7)),
        ("right", "white"): (("S", 538.4, 167.2), ("1", 506.4, 45.0)), ("right", "red"): (("20", 521.6, 134.6), ("3", 535.0, 138.2), ("1", 540.0, 153.4))}
LETTER = mm(4.5)
ONE = ((-0.02, 0), (0.16, 0), (0.16, 1), (0.02, 1), (-0.22, 0.78), (-0.22, 0.62), (-0.02, 0.74))


def _arrow(d, s, c0, c1, r):
    a, b = (s * Y(c0), Z(r + 1.0)), (s * Y(c1), Z(r + 0.2))
    d.shape(mesh.strip([a, b], mm(0.75)), 0.0, 0.0, 1.0, filled=True)
    k = mm(1.5) * (1 if b[0] > a[0] else -1)
    d.shape([(b[0] + k, b[1] + mm(0.15)), (b[0] - k * 0.3, b[1] + mm(1.0)), (b[0] - k * 0.3, b[1] - mm(1.0))], 0.0, 0.0, 1.0, filled=True)


def _decal(side, colour):
    s = SIGN[side]
    c0, c1, low, high = WINDOW[side]
    u0, u1 = sorted((s * Y(c0), s * Y(c1)))
    d = Decal("%s_Marks_%s_%s" % (PREFIX, side.title(), colour.title()), (u0, Z(low), u1 - u0, Z(high) - Z(low)))
    for text, col, row in FIRE[(side, colour)]:
        size = LETTER * (0.8 if row < 60 else 1.0)
        if text == "1":
            d.shape(ONE, s * Y(col), Z(row) - size / 2, size, filled=True)
        else:
            d.text([text], s * Y(col), Z(row) + size / 2, height=size, filled=True, spacing=1.05)
    if colour == "white":
        if side == "right":
            for c, out in ((526.0, -1), (543.6, 1)):
                ring = [(s * Y(c) + mm(1.75) * math.cos(a), Z(62.4) + mm(1.75) * math.sin(a)) for a in (2 * math.pi * k / 20 for k in range(21))]
                d.shape(mesh.strip(ring, mm(0.85)), 0.0, 0.0, 1.0, filled=True)
                d.dot(s * Y(c + 5.4 * out), Z(62.4), mm(0.8), filled=True)
            _arrow(d, s, 534.2, 531.2, 64.6)
            _arrow(d, s, 535.6, 538.6, 64.6)
        else:
            d.text([SERIAL], Y(700), Z(131.6), height=mm(2.7), spacing=1.1)
            d.text([SHORT_SERIAL], Y(597), Z(130.6), height=mm(2.6), spacing=1.1)
    return d


_made = {}


def decal(side, colour):
    if (side, colour) not in _made:
        _made[side, colour] = _decal(side, colour)
    return _made[side, colour]


def names():
    return ["%s_Marks_%s_%s" % (PREFIX, s.title(), c.title()) for s, c in FIRE]


def on_markings(face):
    c, n = face.calc_center_median(), face.normal
    return abs(n.x) > 0.9 and abs(c.x) > mm(17) and Y(570) < c.y < Y(480) and Z(175) < c.z < Z(126)
