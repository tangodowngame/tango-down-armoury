from weapon_kit import mesh
from weapon_kit.engraving import BOOST, SIGN  # noqa: F401
from weapon_kit.markings import Decal

from . import frame
from .frame import PREFIX, P, Y, Z, mm

PLATE_LINES = (("FA-MAS 5.56-F1", 537, 371, 3.9), ("SP  1", 519, 384, 4.4))
# white numbers: text, column, row, height in mm, turned on its side
NUMBERS = {"right": (("0", 331, 407, 3.0, False), ("3", 252, 429, 3.4, False),
                     ("1", 1092, 338, 4.6, True)),
           "left": (("0", 331, 407, 3.0, False), ("3", 252, 429, 3.4, False),
                    ("R", 1092, 338, 4.2, True))}
# the left side's closed port cover, engraved as the line round it
COVER = [(676, 212), (676, 262), (560, 300), (556, 336), (486, 336), (478, 312), (455, 296),
         (373, 268), (373, 212)]
GROOVE = mm(0.8)
SPAN = (140.0, 1130.0)
ROWS = (205.0, 450.0)


def _decal(side):
    s = SIGN[side]
    u0, u1 = sorted(s * Y(c) for c in SPAN)
    d = Decal(PREFIX + "_Markings" + side.title(), (u0, Z(ROWS[1]), u1 - u0, Z(ROWS[0]) - Z(ROWS[1])))
    for text, col, row, size in PLATE_LINES if side == "right" else ():
        d.text([text], s * Y(col), Z(row) + mm(size) / 2, height=mm(size), spacing=1.25)
    for text, col, row, size, turned in NUMBERS[side]:
        _number(d, text, s * Y(col), Z(row), mm(size), turned)
    if side == "left":
        d.shape(mesh.strip([P(*p) for p in COVER], GROOVE), 0.0, 0.0, 1.0)
    return d


def _number(d, text, u, v, size, turned):
    before = len(d.tris)
    d.text([text], u, v + size / 2, height=size, filled=True)
    if turned:
        for t in d.tris[before:]:  # the filled list holds the same arrays, so they turn too
            x, y = t[:, 0] - u, t[:, 1] - v
            t[:, 0], t[:, 1] = u + y, v - x


_made = {}


def decal(side):
    if side not in _made:
        _made[side] = _decal(side)
    return _made[side]


def names():
    return [PREFIX + "_Markings" + s.title() for s in SIGN]


def on_plate(face):
    c, n = face.calc_center_median(), face.normal
    return abs(n.x) > 0.9 and abs(c.x) > frame.PLATE_HALF - mm(1.0)
