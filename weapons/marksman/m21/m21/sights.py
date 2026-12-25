"""The rear sight: a hooded aperture between the receiver's ears, with its two knobs."""
import math

from weapon_kit import mesh
from weapon_kit.shapes import turned

from . import shading
from .action import EAR_X
from .frame import P, Y, Z, made, mm, pts

AXIS = P(1588, 97)
PEEP = (1545.0, 51.0)
PLATE = [(1549, 124, 0), (1549, 40, 1.5), (1553, 34, 1.0), (1566, 34, 1.0), (1569, 44, 1), (1569, 78, 3), (1592, 84, 3), (1622, 96, 3), (1622, 124, 0)]
HOOD = [(1543, 2.4), (1543, 3.7), (1544, 4.0), (1568, 4.0), (1576, 3.6), (1576, 2.4)]


def _aperture(bm):
    mesh.slab(bm, pts(PLATE), -mm(6.4), mm(6.4), mm(1.0), steps=1)
    # the hood round the peephole
    turned(bm, [(Y(c), mm(r)) for c, r in reversed(HOOD)], Z(PEEP[1]), 20, closed=True)
    turned(bm, [(Y(1562), mm(0.9)), (Y(1562), mm(2.8)), (Y(1556), mm(2.8)), (Y(1556), mm(0.9))], Z(PEEP[1]), 20, closed=True)


def _aperture_cuts(bm):
    turned(bm, [(Y(1580), mm(2.5)), (Y(1540), mm(2.5))], Z(PEEP[1]), 20)


def _knob(bm, side, r, long):
    x = mm(EAR_X[1])
    prof = [(-mm(2.0), mm(4.2)), (mm(0.4), mm(4.2)), (mm(0.4), r - mm(0.5)), (mm(0.9), r), (long - mm(0.7), r), (long, r - mm(0.7)), (long, mm(3.6)),
            (long - mm(0.8), mm(3.2)), (long - mm(0.8), mm(2.4)), (long - mm(0.2), mm(2.2)), (long - mm(0.2), 0.0)]
    mesh.lathe(bm, prof, (side * x, *AXIS), (side, 0, 0), 32)


def _windage(bm):
    _knob(bm, -1, mm(9.4), mm(7.0))


def _elevation(bm):
    _knob(bm, 1, mm(9.9), mm(8.4))


def _slot(side, long):
    def cut(bm):
        x = mm(EAR_X[1]) + long
        a = math.radians(40)
        y, z = AXIS
        d, w = (math.cos(a) * mm(2.0), math.sin(a) * mm(2.0)), (-math.sin(a) * mm(0.35), math.cos(a) * mm(0.35))
        line = [(y + d[0] * i + w[0] * j, z + d[1] * i + w[1] * j) for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
        mesh.prism(bm, line, *sorted((side * (x - mm(0.9)), side * (x + mm(2)))))
    return cut


def build():
    steel = shading.STEEL
    made("RearAperture", _aperture, steel, 0.2, (0.0, *P(1560, 97)), 179, sharp=40, segments=1, cut=_aperture_cuts)
    for name, build_, side, long in (("WindageKnob", _windage, -1, mm(7.0)), ("ElevationKnob", _elevation, 1, mm(8.4))):
        made(name, build_, shading.KNOB, 0.2, (side * mm(EAR_X[1]), *AXIS), 179, sharp=34, segments=1, cut=_slot(side, long))
