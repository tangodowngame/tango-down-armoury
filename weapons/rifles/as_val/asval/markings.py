"""The number on the magazine well. It is invented and no maker's mark is shown."""
from weapon_kit.markings import Decal
from weapon_kit.val.sizes import Y, Z

from .frame import PREFIX, mm

SIGN = {"left": 1, "right": -1}
BOOST = 1.6
WINDOW = {"left": (1180.0, 1340.0, 448.0, 484.0), "right": (1190.0, 1350.0, 430.0, 474.0)}
TEXT = {"left": (("1988 г.", 1310, 460.0, 3.0, False),), "right": (("РС-0319", 1268, 444.0, 5.0, True),)}

_made = {}


def _decal(side):
    s = SIGN[side]
    c0, c1, top, foot = WINDOW[side]
    u0, u1 = sorted((s * Y(c0), s * Y(c1)))
    d = Decal(PREFIX + "_Markings" + side.title(), (u0, Z(foot), u1 - u0, Z(top) - Z(foot)))
    for text, col, row, size, filled in TEXT[side]:
        d.text([text], s * Y(col), Z(row), height=mm(size), spacing=1.12, filled=filled)
    return d


def decal(side):
    if side not in _made:
        _made[side] = _decal(side)
    return _made[side]


def names():
    return [PREFIX + "_Markings" + s.title() for s in SIGN]


def on_markings(face):
    c, n = face.calc_center_median(), face.normal
    if abs(n.x) < 0.9 or abs(c.x) < mm(15.5):
        return False
    c0, c1, top, foot = WINDOW["left" if n.x > 0 else "right"]
    return Y(c1) < c.y < Y(c0) and Z(foot) < c.z < Z(top)
