from weapon_kit.hk_rifle.marks import BOOST, SIGN
from weapon_kit.markings import Decal

from . import lower
from .frame import Y, Z, mm

LINES = ("HK  G3A3", "Kal. 7,62 mm x 51")
SERIAL = "A 012345"
PANEL_COL = 1064.0
FIRE = {"left": (("S", 1350, 169), ("E", 1353, 198), ("F", 1341, 234)),
        "right": (("S", 1318, 174), ("E", 1322, 192), ("F", 1311, 210))}
LETTER = {"left": mm(6.0), "right": mm(5.0)}
RED_BELOW = Z(184.0)
SPAN = {"left": (1000.0, 1362.0), "right": (1290.0, 1332.0)}


def _decal(side):
    s = SIGN[side]
    u0, u1 = sorted(s * Y(c) for c in SPAN[side])
    d = Decal("G3A3_Markings" + side.title(), (u0, Z(252.0), u1 - u0, Z(154.0) - Z(252.0)))
    for text, col, row in FIRE[side]:
        d.text([text], s * Y(col), Z(row) + LETTER[side] / 2, height=LETTER[side], filled=True)
    if side == "left":
        u = Y(PANEL_COL)
        d.text([LINES[0]], u, Z(168.5), height=mm(3.4))
        d.text([LINES[1]], u, Z(178.5), height=mm(2.8))
        d.text([SERIAL], Y(1062), Z(188.0), height=mm(3.2), spacing=1.1)
    return d


_made = {}


def decal(side):
    if side not in _made:
        _made[side] = _decal(side)
    return _made[side]


def names():
    return ["G3A3_Markings" + s.title() for s in SPAN]


def on_markings(face):
    c, n = face.calc_center_median(), face.normal
    left = n.x > 0.9 and c.x > lower.HALF - mm(0.4) and Y(1000) < c.y < Y(1370)
    right = n.x < -0.9 and c.x < -lower.HALF + mm(0.4) and Y(1160) < c.y < Y(1370)
    return (left or right) and Z(252) < c.z < Z(156)
