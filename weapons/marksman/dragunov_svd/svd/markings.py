"""Stamps on the receiver. The numbers are invented and no maker's mark is shown."""
from weapon_kit.markings import Decal

from .frame import PREFIX, Y, Z, mm

SIGN = {"left": 1, "right": -1}
BOOST = 1.5
WINDOW = {"left": (800.0, 886.0, 176.0, 212.0), "right": (520.0, 700.0, 196.0, 231.0)}
TEXT = {"left": (("ОС 4183", 857, 198.0, 2.7), ("1984 г.", 857, 204.6, 2.4)),
        "right": (("183", 575, 223.2, 2.6), ("П", 676, 200.0, 3.4))}

_made = {}


def _decal(side):
    s = SIGN[side]
    c0, c1, top, foot = WINDOW[side]
    u0, u1 = sorted((s * Y(c0), s * Y(c1)))
    d = Decal(PREFIX + "_Markings" + side.title(), (u0, Z(foot), u1 - u0, Z(top) - Z(foot)))
    for text, col, row, size in TEXT[side]:
        d.text([text], s * Y(col), Z(row), height=mm(size), spacing=1.1, filled=text == "183")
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
