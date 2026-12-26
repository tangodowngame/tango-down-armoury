"""Stamps on the receiver: the selector's positions, and an invented number and year."""
from weapon_kit.markings import Decal

from .frame import PREFIX, Y, Z, mm

SIGN = {"left": 1, "right": -1}
BOOST = 1.5
# column and row windows: the number stands on the trunnion's swell, the letters behind the selector's tab
WINDOW = {"left": (935.0, 1016.0, 79.0, 100.0), "right": (1055.0, 1078.0, 95.0, 131.0)}
TEXT = {"left": (("НК 3172", 975, 83.6, 2.5), ("1965 г.", 978, 94.6, 2.3)),
        "right": (("АВ", 1066, 104.0, 3.3), ("ОД", 1066, 121.0, 3.3))}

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
    return Y(c0) < c.y < Y(c1) and Z(foot) < c.z < Z(top)
