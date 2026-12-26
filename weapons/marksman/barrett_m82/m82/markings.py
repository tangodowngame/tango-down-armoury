"""What is stamped on the left of the magazine's housing, and the safety's two letters. The number is
invented and no maker's mark is shown."""
from weapon_kit.markings import Decal

from . import frame
from .frame import PREFIX, Y, Z, mm

SIGN = {"left": 1, "right": -1}
BOOST = 1.4
WINDOW = {"left": (440.0, 850.0, 180.0, 262.0), "right": (440.0, 470.0, 205.0, 225.0)}
TEXT = {"left": (("CAL .50   M82A1", 660, 196.0, 5.0), ("SER 20418", 660, 206.5, 5.0), ("F", 500.5, 228.0, 3.2), ("S", 473.5, 197.5, 3.2)), "right": ()}

_made = {}


def _decal(side):
    s = SIGN[side]
    c0, c1, top, foot = WINDOW[side]
    u0, u1 = sorted((s * Y(c0), s * Y(c1)))
    d = Decal(PREFIX + "_Markings" + side.title(), (u0, Z(foot), u1 - u0, Z(top) - Z(foot)))
    for text, col, row, size in TEXT[side]:
        d.text([text], s * Y(col), Z(row), height=mm(size), spacing=1.15)
    return d


def decal(side):
    if side not in _made:
        _made[side] = _decal(side)
    return _made[side]


def names():
    return [PREFIX + "_Markings" + s.title() for s in SIGN]


def on_markings(face):
    c, n = face.calc_center_median(), face.normal
    return n.x > 0.7 and c.x > mm(15) and Y(850) < c.y < Y(440) and Z(262) < c.z < Z(178) and c.x < mm(frame.WELL_HALF + 1)
