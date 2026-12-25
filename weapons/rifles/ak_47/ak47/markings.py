"""Stamps on the receiver: the selector's positions, and an invented number and year."""
from weapon_kit.markings import Decal

from .frame import PREFIX, Y, Z, mm

SIGN = {"left": 1, "right": -1}
BOOST = 1.5
WINDOW = {"left": (1012.0, 1132.0, 102.0, 121.0), "right": (912.0, 940.0, 126.0, 178.0)}
TEXT = {"left": (("1955 г.", 1108, 107.5, 2.7), ("НК 3172", 1052, 107.5, 2.9)),
        "right": (("АВ", 926.5, 137.0, 3.1), ("ОД", 926.5, 158.0, 3.1))}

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
    if abs(n.x) < 0.9 or abs(c.x) < mm(15):
        return False
    c0, c1, top, foot = WINDOW["left" if n.x > 0 else "right"]
    return Y(c1) < c.y < Y(c0) and Z(foot) < c.z < Z(top)
