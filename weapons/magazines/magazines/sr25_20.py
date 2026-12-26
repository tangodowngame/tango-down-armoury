"""The SR-25's 20-round magazine: a straight pressed steel box for 7.62 mm NATO, its floor sloping up to the front.

Its sides are read from a square side picture at the rifle's own scale. The width, the lips and the part
inside the well are judged from the round.

Origin: the back edge, on the middle plane, level with the bottom of the upper receiver. The muzzle is
towards -Y.
"""
import math

from mathutils import Matrix

from weapon_kit import mesh, wear
from weapon_kit.maker import Maker
from weapon_kit.shapes import crease

from . import round762

mm = mesh.mm_

SET, PREFIX, COLLECTION, FINISH = "SR25Mag20", "SR25MAG", "Mag_SR25_20", "SR25Grey"
DEPTH, HALF = 78.1, 12.3
MOUTH, LIPS = -6.0, 4.6                       # the top of the box and of its lips
FOOT_BACK, FOOT_FRONT = -136.8, -123.4
RIB_FOOT = 13.0                               # the two short grooves stop this far above the floor
# half the section, back to front: half width and distance from the back edge. The grooves in the second
# list run out near the floor; the wide one in front of them runs all the way.
BACK = [(8.6, 0.0), (11.0, 0.4), (HALF, 1.7), (HALF, 7.0), (11.2, 8.4), (HALF, 9.4)]
SHORT = [(HALF, 25.6), (11.1, 26.9), (HALF, 28.1), (HALF, 41.6), (11.1, 42.9), (HALF, 44.1)]
FRONT = [(HALF, 55.8), (10.4, 57.6), (10.4, 60.0), (HALF, 62.2), (HALF, 73.9), (10.8, 76.5), (8.2, DEPTH)]
LIP_OUT, LIP_IN = 10.9, 5.0
_R = round762.DIAMETER / 2 * 1000
FIRST = (2.4, LIPS - 0.7 - _R)
_NEXT_X = -(HALF - 0.9) + _R
NEXT = (_NEXT_X, FIRST[1] - math.sqrt((2 * _R) ** 2 - (FIRST[0] - _NEXT_X) ** 2))


def _floor(d):
    return FOOT_BACK + (FOOT_FRONT - FOOT_BACK) * d / DEPTH


def _ring(height, grow=0.0, grooves=True):
    side = []
    for part in (BACK, SHORT, FRONT):
        for x, d in part:
            if part is SHORT and not grooves:
                x = HALF
            z = height(d) if callable(height) else height
            side.append((mm(x + grow), -mm(d + grow * (1 if d > DEPTH / 2 else -1)), mm(z)))
    return side + [(-x, y, z) for x, y, z in reversed(side)]


def _body(bm):
    mesh.loft(bm, [_ring(MOUTH), _ring(lambda d: _floor(d) + RIB_FOOT + 1.6), _ring(lambda d: _floor(d) + RIB_FOOT, grooves=False), _ring(lambda d: _floor(d) + 2.6), _ring(lambda d: _floor(d) + 1.5, -1.3, False)])
    # the floor plate's rolled edge, broken where its tabs lock
    mesh.loft(bm, [_ring(lambda d, k=k: _floor(d) + k, g, False) for k, g in ((2.2, -0.5), (1.6, 0.5), (0.5, 0.5), (0.0, 0.0))])
    for d0, d1 in ((1.5, 13.0), (62.0, 71.0)):
        foot = [(-mm(d0), mm(_floor(d0) + 0.4), 0), (-mm(d1), mm(_floor(d1) + 0.4), 0), (-mm(d1), mm(_floor(d1) - 1.3), mm(0.5)), (-mm(d0), mm(_floor(d0) - 1.3), mm(0.5))]
        mesh.slab(bm, foot, -mm(9.0), mm(9.0), 0)
    lips = [(-mm(1.6), mm(MOUTH - 1), 0), (-mm(1.6), mm(LIPS), mm(1.5)), (-mm(43), mm(LIPS), mm(4)), (-mm(52), mm(MOUTH - 1), 0)]
    for s in (1, -1):
        mesh.slab(bm, lips, *sorted((s * mm(LIP_IN), s * mm(LIP_OUT))), mm(1.5), steps=2)


def _rounds(bm):
    for (x, z), arc, sides in ((FIRST, (-130.0, 130.0), 12), (NEXT, (-60.0, 60.0), 6)):
        round762.build(bm, (mm(x), -mm(1.7), mm(z)), (0, -1, 0), (0, 0, 1), 0, 1, sides=sides, arc=arc)


def paint(g, co, m, col, rough, w):
    m["rub"] = wear.edges(g, co, m, mm(0.7), 0.55)
    return col, rough, g.math("MULTIPLY", m["rub"], 0.6), None


def place(at, mat, prefix=PREFIX, collection=COLLECTION):
    """`at` is the matrix of the origin."""
    make = Maker(prefix, collection)
    body = crease(make("Mag20", _body, mat(FINISH), 0.1, angle=179, segments=1), 26)
    crease(make("Rounds", _rounds, [mat("Brass"), mat("Copper")], 0.1, angle=179, segments=1, parent=body), 40)
    body.location = Matrix(at).to_translation()
    return body
