"""Stamps on the receiver. The number is invented and no maker's mark is shown."""
from weapon_kit.markings import Decal

from .frame import PREFIX, Y, Z, mm

SIGN = {"left": 1, "right": -1}
BOOST = 1.5
WINDOW = {"left": (500.0, 700.0, 138.0, 158.0), "right": (630.0, 706.0, 139.0, 156.0)}
TEXT = {"left": (("7.62 x 51 MM  NATO", 610, 144.0, 3.6),), "right": (("AW 04167", 668, 142.6, 4.0),)}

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
    return abs(n.x) > 0.9 and abs(c.x) > mm(16) and c.z > Z(168)
