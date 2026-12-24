"""The launch tube with its chamber, the plain length hidden in the heat guard and the venturi,
which together make one open bore; the sight rail and the wire sling ring."""
import math

from weapon_kit import mesh

from . import frame, shading
from .frame import BORE_Z, MUZZLE_Y, P, Y, made, mm
from .shapes import lathe_part, plate, turned

TUBE = [
    (467.5, 22.1), (468.4, 22.8), (503.3, 22.8), (504.1, 22.2), (606.3, 22.2), (607.1, 22.8),
    (633.6, 22.8), (634.4, 22.2), (716.4, 22.2), (717.2, 22.8), (753.0, 22.8), (754.2, 22.0),
    (757.0, 22.0), (773.0, 30.3), (774.5, 30.8), (906.6, 30.8), (907.4, 30.2), (907.4, 22.3),
    (920.0, 22.3), (920.0, 20.5), (468.2, 20.5), (467.5, 21.1)]
LINER = [(920.6, 22.3), (1399.4, 22.3), (1399.4, 20.5), (920.6, 20.5)]
VENTURI = [
    (1400.0, 22.3), (1427.0, 22.3), (1433.0, 23.4), (1445.0, 24.2), (1475.0, 26.7),
    (1535.0, 31.8), (1592.0, 36.9), (1612.0, 38.9), (1619.0, 41.0), (1625.0, 45.4),
    (1630.0, 51.8), (1633.6, 57.4), (1635.4, 59.0), (1637.6, 59.4), (1639.0, 58.6),
    (1638.8, 57.0), (1635.6, 51.6), (1631.0, 45.0), (1625.0, 39.8), (1616.0, 36.6), (1592.0, 34.2),
    (1475.0, 24.1), (1440.0, 21.2), (1425.0, 20.5), (1400.0, 20.5)]
NOTCH_HALF, NOTCH_DEPTH = mm(2.7), mm(7.0)
RING_COL, WIRE = 1429.0, mm(1.1)


def _bored(line, segs=40):
    return lambda bm: turned(bm, [(Y(c), mm(r)) for c, r in line], segs, closed=True)


def _tube_cuts(bm):
    mesh.box(bm, (-NOTCH_HALF, MUZZLE_Y - mm(1), BORE_Z + mm(18)),
             (NOTCH_HALF, MUZZLE_Y + NOTCH_DEPTH, BORE_Z + mm(26)))


def _ring(bm):
    y, r = Y(RING_COL), mm(23.0) + WIRE
    loop = [(math.pi / 2 + math.radians(9) + math.radians(342) * k / 28) for k in range(29)]
    ends = [(r * math.cos(a), y, BORE_Z + r * math.sin(a)) for a in loop]
    top = BORE_Z + r + mm(6.5)
    mesh.sweep(bm, [(-mm(1.0), y - mm(1.5), top)] + ends + [(mm(1.0), y + mm(1.5), top)], WIRE, 5)
    mesh.lathe(bm, [(0, mm(1.2)), (mm(0.8), mm(2.4)), (mm(3.4), mm(2.4)), (mm(4.2), mm(1.2))],
               (0, y, top - mm(2.0)), (0, 0, 1), 10)


def _rail(bm):
    """The sight rail on the left of the chamber: a pad on the tube and a slotted plate."""
    pad = [(*P(c, r), mm(k)) for c, r, k in ((763, 148.5, 2), (893, 146.5, 2), (893, 174.5, 2),
                                             (763, 174.5, 2))]
    plate(bm, pad, mm(22.0), mm(31.6))
    face = [(*P(c, r), mm(k)) for c, r, k in ((765, 151.0, 2.5), (889, 151.5, 2.5),
                                              (889, 171.5, 2.5), (765, 171.0, 2.5))]
    plate(bm, face, mm(30.6), mm(36.0), 0.6)
    rib = [(*P(c, r), mm(0.3)) for c, r in ((822.5, 153), (827.5, 153), (827.5, 168.6),
                                            (822.5, 168.6))]
    plate(bm, rib, mm(35.0), mm(37.2), 0.3)


def _rail_cuts(bm):
    turned(bm, [(Y(755), frame.CHAMBER_R - mm(0.7)), (Y(900), frame.CHAMBER_R - mm(0.7))])
    for c0, c1 in ((788, 816), (833, 867)):
        slot = [(*P(c, r), mm(3.9)) for c, r in ((c0, 156), (c1, 156), (c1, 166), (c0, 166))]
        mesh.slab(bm, slot, mm(33.0), mm(45.0), 0, segs=4)


def build():
    lathe_part(made, "Tube", _bored(TUBE), shading.BLACK, sharp=32, cut=_tube_cuts)
    lathe_part(made, "TubeLiner", _bored(LINER), shading.BLACK)
    lathe_part(made, "Venturi", _bored(VENTURI, 56), shading.BLACK)
    lathe_part(made, "SlingRing", _ring, shading.BLACK)
    made("SightRail", _rail, shading.BLACK, 0.3, sharp=32, segments=1, cut=_rail_cuts)
