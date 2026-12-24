from weapon_kit.hk_rifle.marks import BOOST, SIGN
from weapon_kit.markings import Decal

from . import frame
from .frame import PREFIX, Y, Z, mm

MODEL = "SPAS 12"
MAKER = ("L. FRANCHI S.p.A.", "BRESCIA - MADE IN ITALY")
SERIAL = "AB 04127"
SPAN = (394.0, 545.0)
ROWS = (101.0, 80.0)


def _decal(side):
    """The right side as the picture has it. No reference shows the left: it carries the proof
    line only."""
    s = SIGN[side]
    u0, u1 = sorted(s * Y(c) for c in SPAN)
    d = Decal(PREFIX + "_Markings" + side.title(),
              (u0, Z(ROWS[0]), u1 - u0, Z(ROWS[1]) - Z(ROWS[0])))
    if side == "right":
        d.text([MODEL], s * Y(426), Z(84.4), height=mm(5.2), spacing=1.1)
        d.text(MAKER, s * Y(489.5), Z(84.4), height=mm(2.4), spacing=1.1)
        d.text([SERIAL], s * Y(424), Z(96.6), height=mm(2.0), spacing=1.2)
    else:
        d.text(["CAL. 12 - 70"], s * Y(480), Z(86), height=mm(2.6), spacing=1.1)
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
    return (abs(n.x) > 0.9 and abs(c.x) > frame.RECEIVER_HALF - mm(1.0)
            and Y(SPAN[1]) < c.y < Y(SPAN[0]))


__all__ = ["BOOST", "decal", "names", "on_markings"]
