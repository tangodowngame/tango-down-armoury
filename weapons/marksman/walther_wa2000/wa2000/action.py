"""The bright bolt that shows in the ejection port, and the cocking handle with a knob on each side."""
from weapon_kit import mesh, shapes

from . import frame, receiver, shading
from .frame import BORE_Z, P, PLATE, Y, Z, made, mm, pts

BODY, NOSE, FACE = 205.0, 271.0, 342.5
BODY_R, NOSE_R = 7.3, 5.4
SLIDE = (599.0, 757.0, 196.0, 209.6)
STEM, KNOB = (741.0, 201.0), (739.0, 193.4)
KNOB_R, KNOB_X = 8.6, (21.7, 33.5)


def _bolt(bm):
    line = [(FACE, 0.0), (FACE, 3.4), (FACE - 1.4, 3.6), (FACE - 1.4, 4.7), (FACE - 2.6, NOSE_R), (NOSE + 1.4, NOSE_R), (NOSE, NOSE_R + 0.5), (NOSE, BODY_R - 0.5), (NOSE - 1.0, BODY_R),
            (BODY + 1, BODY_R), (BODY, BODY_R - 0.6), (BODY, 0.0)]
    shapes.turned(bm, [(Y(c), mm(r)) for c, r in line], BORE_Z, 28)
    # the lug that guides it, against the left side plate
    mesh.box(bm, (0.0, Y(NOSE - 9), Z(188.6)), (mm(13.3), Y(BODY + 6), Z(181.4)))


def _bolt_cuts(bm):
    # the flat along the nose, and the extractor's pin
    mesh.box(bm, (-mm(20), Y(FACE + 5), Z(188.0)), (-mm(4.5), Y(NOSE + 7), Z(184.2)))
    mesh.cylinder(bm, (-mm(4.0), *P(276.0, 183.0)), (-mm(9), *P(276.0, 183.0)), mm(1.1), 10)


def _handle(bm):
    c0, c1, r0, r1 = SLIDE
    floor = PLATE - receiver.SLOT_DEEP
    for side in (1, -1):
        shapes.side_slab(bm, side, pts([(c0, r0, 4.1), (c1, r0, 4.1), (c1, r1, 4.1), (c0, r1, 4.1)]), mm(floor + 0.3), mm(PLATE - 1.3), mm(0.4), segs=4)
        mesh.cylinder(bm, (side * mm(PLATE - 2.5), *P(*STEM)), (side * mm(KNOB_X[0] + 1), *P(*STEM)), mm(4.7), 20)
        a, b = KNOB_X
        n, r = b - a, KNOB_R
        mesh.lathe(bm, [(0, mm(r - 1.4)), (mm(0.9), mm(r - 0.3)), (mm(1.8), mm(r)), (mm(n - 1.4), mm(r)), (mm(n - 0.4), mm(r - 0.4)), (mm(n), mm(r - 1.4)), (mm(n), mm(4.4)), (mm(n - 1.2), mm(4.1)),
                        (mm(n - 1.2), mm(2.7)), (mm(n - 4.0), mm(2.5)), (mm(n - 4.0), 0.0)], (side * mm(a), *P(*KNOB)), (side, 0, 0), 28)


def build():
    made("Bolt", _bolt, shading.BOLT, 0.2, (0.0, Y(FACE), BORE_Z), 179, sharp=34, segments=1, cut=_bolt_cuts)
    shapes.crease(made("CockingHandle", _handle, shading.STEEL, 0.2, (0.0, *P(*STEM)), 179, segments=1), 34)
