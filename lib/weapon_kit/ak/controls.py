"""Selector lever, trigger and guard, magazine catch and bolt carrier."""
import math

from .. import mesh
from ..mesh import mm_ as mm
from ..shapes import across, oval, side_slab, stud
from . import placed, traced

_AXIS = (682, 131)
_REAR = [(682 + 24 * math.cos(math.radians(a)), 131 + 24 * math.sin(math.radians(a)))
         for a in (258, 236, 214, 192, 170, 148, 126, 104, 86)]
PLATE = traced(_AXIS, _REAR + [
    (850, 117.5, 0), (898, 108.5, 1), (899, 101.6, 0.3), (913, 101.3, 0.6), (913, 85, 1), (881, 84.5, 0),
    (748, 83.8, 3), (722.5, 108, 3)])
PANEL = traced(_AXIS, [
    (684, 117.5, 0), (724, 117.5, 3), (749.5, 91.8, 3), (869.5, 91.8, 1.6), (869.5, 111.8, 0.5),
    (850, 115.6, 0), (803.5, 126, 0.5), (799, 121.6, 0.8), (684, 147.5, 0)])
PAD = traced(_AXIS, [(872.5, 93, 2.2), (897.5, 93, 2.2), (897.5, 106.5, 1.5), (872.5, 111.3, 1)])
PAD_HOLE = traced(_AXIS, [(884, 99.5)])[0]
TAB = traced(_AXIS, [(852, 114.0, 0.4), (893, 105.4, 0.4), (893.6, 110.3, 0.4), (852.8, 119.4, 0.4)])

TRIGGER = traced((735, 178), [
    (712, 188), (712, 202, 1), (727.5, 210.5, 5), (734, 224, 9), (742, 239.5, 10), (754, 250, 8),
    (766.5, 254, 0.8), (768.5, 250.2, 0.7), (757, 243.5, 9), (747.8, 231, 10), (743.4, 216, 10),
    (747, 205.5, 5), (757, 196.5, 2), (757, 188)])
CATCH = traced((851.5, 233), [
    (842, 247, 0), (862, 242, 0), (861.5, 258, 2), (854, 282.5, 0.7), (848.2, 282.8, 0.7), (850.6, 264, 3)])


def selector(bm, pivot, x):
    """The pressed safety lever on the right, up at safe: x is its inner face."""
    side_slab(bm, -1, placed(PLATE, pivot), x, x + mm(1.3), mm(0.3))
    side_slab(bm, -1, placed(PANEL, pivot), x + mm(0.6), x + mm(2.5), mm(0.7), 2)
    side_slab(bm, -1, placed(PAD, pivot), x + mm(0.6), x + mm(2.5), mm(0.6))
    side_slab(bm, -1, placed(TAB, pivot), x + mm(0.6), x + mm(7.6), mm(0.5))


def selector_cuts(bm, pivot, x):
    across(bm, (pivot[0] + PAD_HOLE[0], pivot[1] + PAD_HOLE[1]), mm(1.2), -x - mm(1.2), -x - mm(6), 10)


def selector_axle(bm, pivot, x, half=None):
    """The lever's round head on the right and, given the receiver's half width, the axle's end on the left."""
    y, z = pivot
    mesh.lathe(bm, [(mm(1.2), mm(6.8)), (mm(3.7), mm(6.8)), (mm(4.2), mm(6.2)), (mm(4.2), mm(4.6)), (mm(5.2), mm(4.1)),
                    (mm(6.2), mm(2.8)), (mm(6.6), mm(1.2))], (-x, y, z), (-1, 0, 0), 24)
    if half:
        stud(bm, 1, half, pivot, mm(2.6), mm(2.1), 14)


def trigger(bm, pivot, half=mm(3.4)):
    mesh.slab(bm, placed(TRIGGER, pivot), -half, half, mm(0.8), steps=1)


def guard(bm, line, half=mm(6.5), thick=mm(1.7)):
    """A bent strap along (y, z, bend radius) points."""
    path = mesh.fillet(line, 0.0, segs=5, closed=False)
    mesh.prism(bm, mesh.strip(path, thick), -half, half)


def catch(bm, pivot, half=mm(4.6)):
    mesh.slab(bm, placed(CATCH, pivot), -half, half, mm(0.6), steps=1)


def carrier(bm, y_front, y_rear, bore_z, handle, half=mm(13.6), back=(mm(9.6), mm(29.6)), low=mm(4.0),
            shoulder=mm(18.8), reach=1.0):
    """The bolt carrier: a round back on a wider body, and the curved handle on the right with its
    middle at the (y, z) `handle`."""
    e = mm(1.0)
    ends = ((y_front, e), (y_front + e, 0.0), (y_rear - e, 0.0), (y_rear, e))
    mesh.loft(bm, [mesh.rounded_rect(y, half - d, bore_z + low + d, bore_z + shoulder - d, mm(1), mm(1.6))
                   for y, d in ends])
    h, top = back
    mesh.loft(bm, [mesh.rounded_rect(y, h - d, bore_z + low + mm(3), bore_z + top - d, mm(1), mm(7.5), corner=5)
                   for y, d in ends])
    y, z = handle
    # x, half length, half height, how far back
    stem = ((-10.0, 4.4, 1.8, 2.0), (-17.6, 4.4, 1.8, 2.0), (-20.5, 4.4, 3.8, 1.8), (-26.0, 4.5, 4.9, 1.6),
            (-32.0, 4.7, 5.4, 3.4), (-36.0, 4.3, 5.0, 4.8), (-38.0, 3.0, 3.6, 5.4), (-38.6, 1.4, 1.6, 5.6))
    mesh.loft(bm, [[(mm(x), y + mm(ry * u + by - 2.0), z + mm(rz * v)) for u, _, v in oval(0, 1.0, -1.0, 1.0, 2.2, 16)]
                   for x, ry, rz, by in stem])
