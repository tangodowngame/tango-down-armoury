"""The selector's settings, white, on both sides, and an invented number on the left."""
from weapon_kit.markings import Decal

from .frame import PREFIX, Y, Z, mm

SIGN = {"left": 1, "right": -1}
BOOST = 1.5
WINDOW = {"left": (344.0, 470.0, 78.0, 108.0), "right": (494.0, 507.0, 73.6, 116.0)}
# text, column, row, height in mm, filled with white
TEXT = {"left": (("GALIL", 436.0, 82.6, 3.2, False), ("5.56 mm", 436.0, 88.4, 2.8, False), ("30 41877", 436.0, 94.2, 2.8, False),
                 ("R", 372.0, 104.6, 2.7, True), ("A", 364.2, 104.6, 2.7, True), ("S", 356.4, 104.6, 2.7, True)),
        "right": (("S", 500.8, 77.2, 3.5, True), ("A", 500.4, 97.6, 3.5, True), ("R", 500.0, 109.8, 3.5, True))}

_made = {}


def _decal(side):
    s = SIGN[side]
    c0, c1, top, foot = WINDOW[side]
    u0, u1 = sorted((s * Y(c0), s * Y(c1)))
    d = Decal(PREFIX + "_Markings" + side.title(), (u0, Z(foot), u1 - u0, Z(top) - Z(foot)))
    for text, col, row, size, filled in TEXT[side]:
        d.text([text], s * Y(col), Z(row) + mm(size) / 2, height=mm(size), spacing=1.12, filled=filled)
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
