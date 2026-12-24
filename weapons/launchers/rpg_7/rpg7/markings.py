from weapon_kit.markings import Decal

from . import trigger
from .frame import MUZZLE_Y, PREFIX, Y, mm
from .shapes import crop

SERIAL = ("РПГ-7В", "АН 4172", "1974 г.")
SERIAL_AT = crop(816, 618)

# the stencils are laid round the rocket: v runs up its left side
HEAD, MOTOR = "Head", "Motor"
STENCILS = {HEAD: (Y(300), (("ПГ-7В", 9.0, 9.0, 0), ("5-3-74", 6.0, -6.5, 0))),
            MOTOR: (MUZZLE_Y + mm(80), (("ПГ-7В", 7.0, 6.5, 0), ("12-3-74  Б-1", 5.0, -5.0, 0),
                                        ("ПГ-7П", 7.0, 6.5, 300), ("НБЛ-38  1-74-11", 5.0, -5.0, 300)))}
LENGTH, HIGH = {HEAD: mm(90), MOTOR: mm(470)}, mm(30)

_made = {}


def _housing():
    y, z = SERIAL_AT
    d = Decal(PREFIX + "_Serial", (y - mm(16), z - mm(26), mm(32), mm(30)))
    d.text(SERIAL[:1], y, z, height=mm(4.0))
    d.text(SERIAL[1:], y, z - mm(7.4), height=mm(3.0), pitch=1.7)
    return d


def _stencil(which):
    start, lines = STENCILS[which]
    d = Decal(PREFIX + "_Stencil" + which, (start - mm(45), -HIGH / 2, LENGTH[which], HIGH))
    for text, size, top, along in lines:
        d.text([text], start + mm(along), mm(top) + mm(size) / 2,
               height=mm(size), spacing=1.15)
    return d


MAKE = {"housing": _housing, HEAD: lambda: _stencil(HEAD), MOTOR: lambda: _stencil(MOTOR)}


def decal(which):
    if which not in _made:
        _made[which] = MAKE[which]()
    return _made[which]


def names():
    return [PREFIX + n for n in ("_Serial", "_Stencil" + HEAD, "_Stencil" + MOTOR)]


BOOST = 1.5


def on_markings(face):
    c, n = face.calc_center_median(), face.normal
    y, z = SERIAL_AT
    return n.x > 0.9 and c.x > trigger.HALF - mm(1) and abs(c.y - y) < mm(30) and c.z > z - mm(60)
