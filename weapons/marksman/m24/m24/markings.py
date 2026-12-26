"""The stamp on the left of the receiver's ring. The number is invented and no maker's mark is shown."""
from weapon_kit.markings import Decal

from .frame import PREFIX, Y, Z, mm

SIGN = {"left": 1, "right": -1}
BOOST = 1.6
WINDOW = {"left": (674.0, 731.0, 115.0, 130.0), "right": (674.0, 696.0, 115.0, 130.0)}
TEXT = {"left": (("7.62 MM  M24", 703, 118.0, 2.6), ("No. 604127", 703, 123.6, 2.6)), "right": ()}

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
    return n.x > 0.7 and c.x > mm(13) and Y(735) < c.y < Y(670)
