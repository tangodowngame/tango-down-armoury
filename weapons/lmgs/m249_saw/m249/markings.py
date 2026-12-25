"""The receiver's stampings, read off K; the serial numbers are invented."""
from weapon_kit.engraving import BOOST, SIGN  # noqa: F401
from weapon_kit.markings import Decal

from .frame import K, PREFIX, mm

WINDOW = (880.0, 1290.0, 630.0, 800.0)  # columns, then rows
LINES = {"right": (("U S MACHINE GUN", 641, 1104, 3.5), ("5.56MM M249", 664, 1086, 3.5),
                   ("S/N 104726", 687, 1086, 3.5)),
         "left": (("M249", 657, 1120, 6.0), ("104726", 692, 1120, 4.2))}
HOUSING = ("SAW 5.56", 766, 985, 3.4)


def _decal(side):
    s = SIGN[side]
    c0, c1, top, foot = WINDOW
    u0, u1 = sorted((s * K.Y(c0), s * K.Y(c1)))
    d = Decal(PREFIX + "_Markings" + side.title(), (u0, K.Z(foot), u1 - u0, K.Z(top) - K.Z(foot)))
    lines = LINES[side] + ((HOUSING,) if side == "right" else ())
    for text, row, col, size in lines:
        d.text([text], s * K.Y(col), K.Z(row) + mm(size) / 2, height=mm(size), spacing=1.1)
    return d


_made = {}


def decal(side):
    if side not in _made:
        _made[side] = _decal(side)
    return _made[side]


def names():
    return [PREFIX + "_Markings" + s.title() for s in SIGN]


def on_markings(face):
    c, n = face.calc_center_median(), face.normal
    c0, c1, top, foot = WINDOW
    return (abs(n.x) > 0.9 and abs(c.x) > mm(17.0) and K.Y(c1) < c.y < K.Y(c0) and K.Z(foot) < c.z < K.Z(top))
