"""The folding iron sights. Both lie flat along the receiver under the scope: the rear leaf turns up from
its foot and the front one from its nose, and they agree in height when both stand."""
from weapon_kit import mesh, shapes

from . import shading
from .frame import FOOT, P, Y, Z, made, mm, pts, px

REAR_PIVOT, FRONT_PIVOT = (463.0, 96.0), (1295.0, 108.0)
HOOD_COL = 1240.0
SIGHT_ROW = FRONT_PIVOT[1] - (FRONT_PIVOT[0] - HOOD_COL)  # where the line of sight runs with both up
PEEP_COL = REAR_PIVOT[0] + REAR_PIVOT[1] - SIGHT_ROW
REAR_BASE = [(452, FOOT, 0), (454.5, 92, 1.0), (459, 82, 2.5), (466, 78.5, 3.0), (475, 82, 3.0), (479, 92, 1.0), (479.5, FOOT, 0)]
FRONT_BASE = [(1282, FOOT, 0), (1284, 102.5, 0.8), (1302, 102.5, 1.5), (1308, FOOT, 0)]
EAR = (4.6, 8.4)  # the ears' inner and outer faces from the middle, in mm


def covers(col):
    """Where the front sight stands over one of the slots along the receiver's top."""
    return 1225 < col < 1312


def bases(bm):
    for line in (REAR_BASE, FRONT_BASE):
        for side in (1, -1):
            shapes.side_slab(bm, side, pts(line), mm(EAR[0]), mm(EAR[1]), mm(0.6), segs=2)
    for (c, r), k in ((REAR_PIVOT, 5.6), (FRONT_PIVOT, 2.2)):
        for side in (1, -1):
            shapes.across(bm, P(c, r), mm(k), side * mm(EAR[1] - 1), side * mm(EAR[1] + 2.2), 18, mm(0.6))
    mesh.box(bm, (-mm(6), Y(478), Z(FOOT)), (mm(6), Y(453.5), Z(109.5)))


def _rear(bm):
    x, r = mm(4.0), REAR_PIVOT[1]
    shapes.across(bm, P(*REAR_PIVOT), mm(5.0), -x, x, 18)
    mesh.slab(bm, pts([(466, 91.5, 0), (485, 87.0, 0.5), (485, 94.5, 0.5), (466, 99.5, 0)]), -mm(2.6), mm(2.6), mm(0.5), steps=1, segs=1)
    z0, z1 = Z(94.0), Z(87.6)
    mesh.box(bm, (-mm(7.6), Y(486.5), z0), (mm(7.6), Y(482), z1))
    for side in (1, -1):
        shapes.turned(bm, [(Y(529), mm(1.5)), (Y(484.5), mm(1.5))], (z0 + z1) / 2, 10, x=side * mm(5.0))
    mesh.box(bm, (-mm(7.6), Y(530.5), z0), (mm(7.6), Y(527.5), z1))
    shapes.turned(bm, [(Y(537), mm(4.2)), (Y(536), mm(5.0)), (Y(531.5), mm(5.0)), (Y(530.0), mm(4.0))], (z0 + z1) / 2, 18)


def _peep(bm):
    """The slide between the two rods, its hole looking along the rifle when the leaf is up."""
    y, z = Y(PEEP_COL), (Z(94.0) + Z(87.6)) / 2
    mesh.box(bm, (-mm(8.0), y - mm(4.0), z - mm(2.7)), (mm(8.0), y + mm(4.0), z + mm(2.7)))
    mesh.lathe(bm, [(-mm(3.6), mm(5.4)), (mm(3.6), mm(5.4))], (0, y, z), (0, 0, 1), 20)


def _peep_cut(bm):
    mesh.cylinder(bm, (0, Y(PEEP_COL), Z(110)), (0, Y(PEEP_COL), Z(70)), mm(1.5), 14)


def _front(bm):
    x = mm(4.0)
    shapes.across(bm, P(*FRONT_PIVOT), mm(2.9), -x, x, 16)
    mesh.slab(bm, pts([(HOOD_COL + 11.3, 103, 0), (1296, 103.6, 0), (1296, 110.6, 0), (HOOD_COL + 11.3, 110.6, 0)]), -mm(2.6), mm(2.6), mm(0.6), steps=1, segs=1)
    y, a, b = Y(HOOD_COL), Z(112.6), Z(100.8)
    outer, inner = mm(8.6), mm(6.7)
    mesh.lathe(bm, [(0, inner), (0, outer), (b - a, outer), (b - a, inner)], (0, y, a), (0, 0, 1), 28, closed=True)
    # the post stands on the leaf's side of the hood, and its tip is at the middle
    mesh.box(bm, (-mm(0.95), y - outer + mm(1.2), (a + b) / 2 - mm(1.2)), (mm(0.95), y, (a + b) / 2 + mm(1.2)))


def build():
    leaf = made("RearSight", _rear, shading.STEEL, 0.25, (0.0, *P(*REAR_PIVOT)), segments=1)
    made("RearSightPeep", _peep, shading.STEEL, 0.25, (0.0, Y(PEEP_COL), Z(90.8)), segments=1, cut=_peep_cut, parent=leaf)
    made("FrontSight", _front, shading.STEEL, 0.25, (0.0, *P(*FRONT_PIVOT)), segments=1)
