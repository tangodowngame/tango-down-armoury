"""Stamped numbers, spot welds and the handguard's moulded lettering, laid on from the sides."""
from weapon_kit.engraving import BOOST, SIGN  # noqa: F401
from weapon_kit.markings import Decal

from . import frame
from .frame import PREFIX, Y, Z, mm

SPANS = {"Receiver": ((60.0, 1070.0), (225.0, 440.0)), "Guard": ((1120.0, 1400.0), (254.0, 282.0))}
SERIAL = ("UE 87 A 031546", 553, 352, 3.6)
GUARD_LINE = (("RIFLE 5.56MM", 1189, 268, 3.0), ("L85A1", 1259, 268, 3.0), ("1005-99-966-5470", 1332, 268, 2.7))
# spot welds: column, row. The left side has its own.
WELDS = {"right": ((84, 286), (105, 288), (86, 341), (105, 341), (85, 383), (488, 330), (497, 372), (554, 374), (695, 331), (1029, 304),
                   (1029, 332), (667, 243), (1047, 254), (160, 232), (780, 335)),
         "left": ((84, 286), (105, 288), (86, 383), (640, 300), (700, 331), (760, 335), (980, 331), (1029, 304), (1029, 332), (420, 300),
                  (240, 355), (180, 380), (600, 245), (667, 243))}

_made = {}


def _receiver(side):
    d, s = _blank("Receiver", side), SIGN[side]
    if side == "right":
        text, col, row, size = SERIAL
        d.text([text], s * Y(col), Z(row) + mm(size) / 2, height=mm(size), spacing=1.25)
    for col, row in WELDS[side]:
        d.ring(s * Y(col), Z(row), mm(2.3), mm(0.42))
    return d


def _guard(side):
    d, s = _blank("Guard", side), SIGN[side]
    if side == "right":
        for text, col, row, size in GUARD_LINE:
            d.text([text], s * Y(col), Z(row) + mm(size) / 2, height=mm(size), spacing=1.15)
    return d


def _blank(part, side):
    s = SIGN[side]
    (c0, c1), (r0, r1) = SPANS[part]
    u0, u1 = sorted((s * Y(c0), s * Y(c1)))
    return Decal("%s_%s%s" % (PREFIX, part, side.title()), (u0, Z(r1), u1 - u0, Z(r0) - Z(r1)))


def decal(part):
    make = {"Receiver": _receiver, "Guard": _guard}[part]

    def of(side):
        if (part, side) not in _made:
            _made[part, side] = make(side)
        return _made[part, side]
    return of


def names():
    return ["%s_%s%s" % (PREFIX, p, s.title()) for p in SPANS for s in SIGN]


def on_serial(face):
    c, n = face.calc_center_median(), face.normal
    return n.x < -0.9 and c.x < -frame.BAND_HALF and Z(400) < c.z < Z(320) and Y(642) < c.y < Y(462)


def on_guard_line(face):
    c, n = face.calc_center_median(), face.normal
    return n.x < -0.9 and c.x < -mm(23) and Z(310) < c.z < Z(222) and Y(1450) < c.y < Y(1120)
