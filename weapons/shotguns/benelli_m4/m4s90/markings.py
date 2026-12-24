from weapon_kit.hk_rifle.marks import BOOST, SIGN
from weapon_kit.markings import Decal

from . import frame
from .frame import PREFIX, P, Y, Z, mm

MAKER = "BENELLI ARMI - URBINO - MADE IN ITALY"
WARNING = "READ OWNER'S MANUAL BEFORE USING GUN"
SERIAL = "C 500127"
SPAN = (905.0, 1140.0)
ROWS = (180.0, 162.0)
BARREL_SPAN = (1520.0, 1830.0)
BARREL_ROWS = (104.0, 84.0)


def _box(name, side, span, rows):
    s = SIGN[side]
    u0, u1 = sorted(s * Y(c) for c in span)
    window = (u0, Z(rows[0]), u1 - u0, Z(rows[1]) - Z(rows[0]))
    return s, Decal(PREFIX + name + side.title(), window)


def _receiver(side):
    """The right side as the picture has it. No reference shows the left: it carries the
    chambering only."""
    s, d = _box("_Markings", side, SPAN, ROWS)
    if side == "right":
        d.text([MAKER], s * Y(1023), P(1023, 171)[1], height=mm(2.5), spacing=1.12)
    else:
        d.text(["CAL. 12 - 76"], s * Y(1023), P(1023, 171)[1], height=mm(3.0), spacing=1.1)
    return d


def _barrel(side):
    s, d = _box("_BarrelMarks", side, BARREL_SPAN, BARREL_ROWS)
    if side == "right":
        d.text([WARNING], s * Y(1621), P(1621, 90)[1], height=mm(2.0), spacing=1.2)
        d.text([SERIAL], s * Y(1785), P(1785, 87)[1], height=mm(3.0), spacing=1.2)
    return d


_made = {}


def _once(kind, side):
    key = kind.__name__, side
    if key not in _made:
        _made[key] = kind(side)
    return _made[key]


def decal(side):
    return _once(_receiver, side)


def barrel_decal(side):
    return _once(_barrel, side)


def names():
    return [PREFIX + kind + s.title() for kind in ("_Markings", "_BarrelMarks") for s in SIGN]


def on_markings(face):
    c, n = face.calc_center_median(), face.normal
    return (abs(n.x) > 0.9 and abs(c.x) > frame.RECEIVER_HALF - mm(1.0)
            and Y(SPAN[1]) < c.y < Y(SPAN[0]))


__all__ = ["BOOST", "barrel_decal", "decal", "names", "on_markings"]
