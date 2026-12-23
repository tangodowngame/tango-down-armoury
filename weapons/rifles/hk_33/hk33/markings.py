from weapon_kit import mesh
from weapon_kit.hk_rifle.marks import BOOST, SIGN
from weapon_kit.markings import Decal

from . import lower
from .frame import PREFIX, Y, Z, mm

LINES = ("HK 33", "Kal. 5,56 mm x 45")
SERIAL = "B 001234"
PANEL_COL = 434.0
FIRE = {"left": (("0", 563.5, 79), ("1", 568, 101), ("25", 554, 111.4)),
        "right": (("0", 542.4, 86.6), ("1", 545.2, 93.2), ("25", 540.4, 100.8))}
LETTER = {"left": mm(4.8), "right": mm(3.4)}
RED_BELOW = Z(89.7)
SPAN = {"left": (408.0, 600.0), "right": (470.0, 600.0)}
# lines moulded into the housing's sides, and the right side's ring round the selector's axle
GROOVES = {"left": (((482, 104.5), (529, 80.5)), ((567.5, 76), (567.5, 90), (571, 96), (595, 96))),
           "right": (((545, 77), (508, 92), (480, 104.5)), ((564, 76), (564, 96)))}
GROOVE = mm(0.7)
# the font's 1 is a plain bar; HK's has a flag
ONE = ((-0.02, 0), (0.16, 0), (0.16, 1), (0.02, 1), (-0.22, 0.78), (-0.22, 0.62), (-0.02, 0.74))
RING = (534.5, 93.0, mm(12.5))


def _decal(side):
    s = SIGN[side]
    u0, u1 = sorted(s * Y(c) for c in SPAN[side])
    d = Decal(PREFIX + "_Markings" + side.title(), (u0, Z(118.0), u1 - u0, Z(74.0) - Z(118.0)))
    size = LETTER[side]
    for text, col, row in FIRE[side]:
        if text == "1":
            d.shape(ONE, s * Y(col), Z(row) - size / 2, size, filled=True)
        else:
            d.text([text], s * Y(col), Z(row) + size / 2, height=size, filled=True)
    for line in GROOVES[side]:
        d.shape(mesh.strip([(s * Y(c), Z(r)) for c, r in line], GROOVE), 0.0, 0.0, 1.0)
    if side == "left":
        u = Y(PANEL_COL)
        d.text([LINES[0]], u, Z(80.0), height=mm(3.0))
        d.text([LINES[1]], u, Z(84.4), height=mm(2.4))
        d.text([SERIAL], Y(432), Z(89.0), height=mm(2.8), spacing=1.1)
    else:
        d.ring(s * Y(RING[0]), Z(RING[1]), RING[2], GROOVE)
    return d


_made = {}


def decal(side):
    if side not in _made:
        _made[side] = _decal(side)
    return _made[side]


def names():
    return [PREFIX + "_Markings" + s.title() for s in SPAN]


def on_markings(face):
    c, n = face.calc_center_median(), face.normal
    side = "left" if n.x > 0 else "right"
    c0, c1 = SPAN[side]
    return (abs(n.x) > 0.9 and abs(c.x) > lower.HALF - mm(1.0) and Y(c0) < c.y < Y(c1)
            and Z(118) < c.z < Z(74))
