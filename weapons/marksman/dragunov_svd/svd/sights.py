"""The iron sights: a hooded post over the muzzle and a sliding notch over the breech."""
from weapon_kit import mesh
from weapon_kit.shapes import across, turned

from . import frame, shading
from .frame import BORE_Z, FRONT, GUARD, P, SIGHT_Z, Y, Z, made, mm, pts

SLEEVE = [(1800.5, 8.6), (1801.6, 9.4), (1862.6, 9.4), (1863.6, 8.9)]
TOWER = FRONT([(1318, 250, 0), (1322, 215, 2), (1338, 178, 3), (1344, 128, 0), (1438, 128, 0), (1438, 168, 1),
               (1431, 176, 2), (1431, 205, 4), (1440, 250, 0)])
EYE = FRONT([(1345, 172, 8), (1412, 172, 8), (1412, 225, 8), (1345, 225, 8)])
LUG = [(1798, 180, 0), (1798, 199.3, 0.8), (1808.5, 199.3, 0.5), (1808.5, 195.5, 0.5), (1811.5, 195.5, 0.5),
       (1811.5, 199.3, 0.5), (1817.6, 199.3, 0.8), (1817.6, 180, 0)]
HOOD = (1808.6, 1844.0)
HOOD_R, HOOD_IN = mm(8.4), mm(6.9)
POST = 1826.0

BASE = GUARD([(76, 138, 0), (76, 125, 1), (372, 94, 1.5), (377, 104, 0.5), (377, 117, 0)])
HINGE = P(975.0, 112.4)
LEAF = GUARD([(66, 88, 0.3), (110, 85, 0.5), (318, 95, 2), (340, 85, 4), (356, 87, 4), (364, 100, 3),
              (350, 112, 3), (322, 108, 2), (110, 97, 0.5), (66, 98, 0.3)])
NOTCH_PLATE = GUARD([(47, 64, 0.3), (60, 67, 0.5), (66, 80, 0.5), (69, 99, 0.3), (58, 99, 0.5), (53, 84, 1)])
LEAF_HALF = mm(6.0)
SLIDER = GUARD([(92, 92)])[0]


def _front(bm):
    turned(bm, [(Y(c), mm(r)) for c, r in SLEEVE], BORE_Z, 24)
    mesh.slab(bm, pts(TOWER), -mm(4.8), mm(4.8), mm(0.8), steps=1)
    mesh.slab(bm, pts(LUG), -mm(4.4), mm(4.4), mm(0.6), steps=1)
    turned(bm, [(Y(HOOD[0]), HOOD_IN), (Y(HOOD[0]), HOOD_R), (Y(HOOD[1]), HOOD_R), (Y(HOOD[1]), HOOD_IN)],
           SIGHT_Z, 20, closed=True)
    y = Y(POST)
    mesh.lathe(bm, [(0, mm(2.4)), (mm(3.4), mm(2.4)), (mm(4.2), mm(1.0)), (mm(8.6), mm(0.95))],
               (0, y, SIGHT_Z - mm(8.4)), (0, 0, 1), 8)


def _front_cuts(bm):
    mesh.slab(bm, pts(EYE), -mm(10), mm(10), 0.0, segs=3)
    # light comes in through the top of the hood
    top = SIGHT_Z + mm(5.6)
    y = (Y(HOOD[0]) + Y(HOOD[1])) / 2
    mesh.cylinder(bm, (0, y, top), (0, y, top + mm(6)), mm(4.6), 12)


def _base(bm):
    mesh.slab(bm, pts(BASE), -mm(7.6), mm(7.6), mm(0.6), steps=1)
    for side in (1, -1):
        across(bm, HINGE, mm(2.0), side * mm(3), side * mm(8.6), 10)


def _leaf(bm):
    mesh.slab(bm, pts(LEAF), -LEAF_HALF, LEAF_HALF, mm(0.4), steps=1)
    mesh.slab(bm, pts(NOTCH_PLATE), -LEAF_HALF - mm(0.8), LEAF_HALF + mm(0.8), mm(0.3), steps=1)


def _leaf_cuts(bm):
    y0, y1 = Y(886), Y(870)
    z = SIGHT_Z - mm(0.9)
    mesh.extrude_y(bm, [(-mm(0.95), z + mm(5)), (-mm(0.95), z), (mm(0.95), z), (mm(0.95), z + mm(5))], y0, y1)
    # clicks for the slider along the leaf's left edge
    for k in range(6):
        c = 903 + 9.6 * k
        mesh.box(bm, (LEAF_HALF - mm(0.7), Y(c + 3.2), Z(125)), (LEAF_HALF + mm(3), Y(c), Z(100)))


def _slider(bm):
    y, z = P(*SLIDER)
    mesh.box(bm, (-LEAF_HALF - mm(1.6), y - mm(3.4), z - mm(2.6)), (LEAF_HALF + mm(1.6), y + mm(3.4), z + mm(2.9)))
    for side in (1, -1):
        r = mm(4.0)
        mesh.lathe(bm, [(0, r - mm(0.4)), (mm(0.4), r), (mm(3.4), r), (mm(3.9), r - mm(0.5))],
                   (side * (LEAF_HALF + mm(1.0)), y, z), (side, 0, 0), 14)


def build():
    steel = shading.PHOSPHATE
    made("FrontSight", _front, steel, 0.3, angle=50, segments=1, cut=_front_cuts)
    made("RearSightBase", _base, steel, 0.3, segments=1)
    leaf = made("RearSightLeaf", _leaf, steel, 0.15, (0.0, *HINGE), 60, segments=1, cut=_leaf_cuts)
    made("RearSightSlider", _slider, steel, 0.25, (0.0, *P(*SLIDER)), segments=1, parent=leaf)
