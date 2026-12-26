"""The folding iron sights, built lying down as they do under the telescope. Each stands up when its leaf is
turned 90 degrees about X."""
import math

from weapon_kit import mesh
from weapon_kit.shapes import crease, side_slab

from . import frame, shading
from .frame import P, Y, Z, made, mm, pts, up

FRONT_PIVOT = P(3436, 331)
REAR_PIVOT = P(1372, 318)
EYE = P(1212, 304)
TOP = frame.RAIL_TOP

FRONT_EAR = [(3357, 372, 1), (3357, 337, 1), (3385, 326, 1), (3396, 304, 1.5), (3412, 296, 3), (3434, 296, 6), (3451, 309, 6), (3452, 372, 1)]


def _front_base(bm):
    mesh.slab(bm, pts([(3355, 362, 0.6), (3355, 344, 0.6), (3450.5, 344, 0.6), (3450.5, 362, 0.6)]), -mm(8.7), mm(8.7), mm(0.4), steps=1)
    for s in (1, -1):
        side_slab(bm, s, pts(FRONT_EAR), mm(8.2), mm(11.4), mm(0.7), steps=1, segs=3)
        # the cross bolt, in a washer on the right
        r = mm(3.6 if s < 0 else 2.8)
        mesh.lathe(bm, [(mm(10.6), r), (mm(12.0), r), (mm(12.3), r - mm(0.3)), (mm(12.3), r - mm(1.0)), (mm(11.6), r - mm(1.3)), (mm(11.6), 0.0)], (0, *P(3385, 351)), (s, 0, 0), 12)
        mesh.lathe(bm, [(mm(10.6), mm(2.3)), (mm(11.9), mm(2.3)), (mm(12.2), mm(2.0)), (mm(12.2), 0.0)], (0, *FRONT_PIVOT), (s, 0, 0), 8)


FRONT_LEAF = [(3246, 309.5, 0.8), (3318, 309.5, 6), (3345, 297, 6), (3432, 296.5, 5), (3447, 312, 5), (3447, 336, 3), (3400, 338, 3), (3388, 331.5, 3), (3246, 331, 0.8)]


def _front_leaf(bm):
    mesh.slab(bm, pts(FRONT_LEAF), -mm(7.6), mm(7.6), mm(0.7), steps=1, segs=4)


def _front_slot(bm):
    """The gap between the wings either side of the post."""
    mesh.box(bm, (-mm(5.2), Y(3306), Z(350, 3300)), (mm(5.2), Y(3230), Z(280, 3300)))


def _front_post(bm):
    a, z = Y(3312), Z(320.5, 3280)
    mesh.lathe(bm, [(0, mm(2.6)), (mm(4.0), mm(2.6)), (mm(4.2), mm(1.0)), (mm(14.6), mm(0.9)), (mm(14.7), 0.0)], (0, a, z), (0, 1, 0), 12)


REAR_BASE = [(1279, 346, 0.6), (1279, 304, 1), (1300, 276, 2), (1370, 275, 3), (1416, 296, 3), (1432, 324, 1.5), (1432, 346, 0.6)]


def _rear_base(bm):
    for s in (1, -1):
        side_slab(bm, s, pts(REAR_BASE), mm(8.0), mm(13.2), mm(0.9), steps=1, segs=3)
    # the ramp across the rail, in front of the leaf
    ramp = [(1431, 0.35, 0.5), (1431, 2.0, 0.5), (1410, 6.6, 1.5), (1397, 6.6, 0.5), (1397, 0.35, 0.5)]
    mesh.slab(bm, [(Y(c), up(TOP + z), mm(k)) for c, z, k in ramp], -mm(8.6), mm(8.6), mm(0.3), steps=1)
    for s in (1, -1):
        mesh.lathe(bm, [(mm(12), mm(3.0)), (mm(14.0), mm(3.0)), (mm(14.3), mm(2.7)), (mm(14.3), 0.0)], (0, *REAR_PIVOT), (s, 0, 0), 12)


DRUM = P(1313, 296)


def _drum(bm):
    """The range drum on the right: a milled rim, a coned face with its figures and a plain cap."""
    n, y, z = 36, *DRUM

    def ring(x, r, notch=0.0):
        return [(-mm(x), y + mm(r - (notch if i % 2 else 0)) * math.cos(2 * math.pi * i / n), z + mm(r - (notch if i % 2 else 0)) * math.sin(2 * math.pi * i / n)) for i in range(n)]
    mesh.loft(bm, [ring(12.6, 6.0), ring(14.8, 6.0), ring(14.8, 9.2), ring(15.2, 9.75, 0.35), ring(17.4, 9.75, 0.35), ring(18.0, 9.0), ring(20.2, 6.5), ring(20.8, 5.9)])
    mesh.lathe(bm, [(mm(20.2), mm(1.9)), (mm(21.8), mm(1.9)), (mm(22.1), mm(1.6)), (mm(22.1), 0.0)], (0, y, z), (-1, 0, 0), 14)


def _rear_leaf(bm):
    """The arm, the milled ring that sets its height, and the peep, which looks up while it lies down."""
    (y0, z0), ze = REAR_PIVOT, EYE[1]
    mesh.slab(bm, pts([(1290, 296, 1), (1366, 296, 2), (1376, 304, 2), (1376, 316, 2), (1290, 316, 1)]), -mm(6.8), mm(6.8), mm(0.8), steps=1)
    mesh.cylinder(bm, (-mm(8.8), y0, z0), (mm(8.8), y0, z0), mm(1.2), 8)
    n, a, b = 24, Y(1287), Y(1247)
    rings = []
    for y, r, notch in ((a, 4.4, 0), (a + mm(0.05), 4.8, 0.35), (b - mm(1.2), 4.8, 0.35), (b - mm(1.0), 4.3, 0), (b + mm(0.6), 4.1, 0), (b + mm(3.6), 2.0, 0)):
        rings.append([(mm(r - (notch if i % 2 else 0)) * math.sin(2 * math.pi * i / n), y, ze + mm(r - (notch if i % 2 else 0)) * math.cos(2 * math.pi * i / n)) for i in range(n)])
    mesh.loft(bm, rings)
    mesh.cylinder(bm, (0, b + mm(2), ze), (0, EYE[0] - mm(2.4), ze), mm(1.9), 12)
    mesh.lathe(bm, [(-mm(2.9), mm(3.2)), (-mm(2.9), mm(4.2)), (-mm(2.5), mm(4.6)), (mm(2.5), mm(4.6)), (mm(2.9), mm(4.2)), (mm(2.9), mm(3.2)), (mm(0.6), mm(0.9)), (-mm(0.2), mm(0.9))],
               (0, *EYE), (0, 0, 1), 16, closed=True)


def _windage(bm):
    """A small knob on the left."""
    y, z = P(1330, 312)
    n = 20
    rings = []
    for x, r, k in ((12.6, 4.2, 0), (14.6, 4.2, 0), (14.6, 5.0, 0), (15.0, 5.4, 0.35), (18.2, 5.4, 0.35), (18.8, 4.6, 0)):
        rings.append([(mm(x), y + mm(r - (k if i % 2 else 0)) * math.cos(2 * math.pi * i / n), z + mm(r - (k if i % 2 else 0)) * math.sin(2 * math.pi * i / n)) for i in range(n)])
    mesh.loft(bm, rings)


def build():
    metal = shading.SIGHT
    base = made("FrontSightBase", _front_base, metal, 0.2, angle=179, sharp=34, segments=1, cut=_apart)
    leaf = made("FrontSight", _front_leaf, metal, 0.2, (0.0, *FRONT_PIVOT), 179, sharp=34, segments=1, parent=base, cut=_front_slot)
    crease(made("FrontPost", _front_post, metal, 0.2, (0.0, *FRONT_PIVOT), 179, segments=1, parent=leaf), 34)
    rear = made("RearSightBase", _rear_base, metal, 0.2, angle=179, sharp=34, segments=1, cut=_apart)
    crease(made("RearSight", _rear_leaf, metal, 0.2, (0.0, *REAR_PIVOT), 179, segments=1, parent=rear), 34)
    crease(made("SightDrum", _drum, shading.DRUM, 0.2, (0.0, *DRUM), 179, segments=1, parent=rear), 34)
    crease(made("SightWindage", _windage, metal, 0.2, (0.0, *P(1330, 312)), 179, segments=1, parent=rear), 34)


def _apart(bm):
    """A cutter that touches nothing: the cut only joins the pieces."""
    mesh.box(bm, (mm(200), 0, 0), (mm(201), mm(1), mm(1)))
