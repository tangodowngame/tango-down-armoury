"""Stamps: the selector's two firing positions, and an invented serial number on the rear sight's block."""
from weapon_kit.markings import Decal

from .frame import PREFIX, Y, Z, mm

SIGN = {"left": 1, "right": -1}
BOOST = 1.5
WINDOW = {"left": (1142.0, 1202.0, 40.0, 72.0), "right": (686.0, 806.0, 126.0, 157.0)}
TEXT = {"left": (("41873 k", 1172, 55.0, 2.7), ("she  61", 1172, 43.6, 2.3)),
        "right": (("30", 792, 141.6, 3.4), ("1", 697, 145.0, 3.4))}

_made = {}


def _decal(side):
    s = SIGN[side]
    c0, c1, top, foot = WINDOW[side]
    u0, u1 = sorted((s * Y(c0), s * Y(c1)))
    d = Decal(PREFIX + "_Markings" + side.title(), (u0, Z(foot), u1 - u0, Z(top) - Z(foot)))
    for text, col, row, size in TEXT[side]:
        d.text([text], s * Y(col), Z(row), height=mm(size), spacing=1.1)
    return d


def decal(side):
    if side not in _made:
        _made[side] = _decal(side)
    return _made[side]


def names():
    return [PREFIX + "_Markings" + s.title() for s in SIGN]


def on_markings(face):
    c, n = face.calc_center_median(), face.normal
    if abs(n.x) < 0.9 or abs(c.x) < mm(12.5):
        return False
    c0, c1, top, foot = WINDOW["left" if n.x > 0 else "right"]
    return Y(c1) < c.y < Y(c0) and Z(foot) < c.z < Z(top)
