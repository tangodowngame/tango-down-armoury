"""The rear sight: a tangent leaf on a tall block, and the pin through it that holds the upper handguard."""
from weapon_kit import mesh
from weapon_kit.shapes import across, crease, side_slab

from . import frame, shading
from .frame import P, Y, Z, made, mm, pts

HALF = mm(13.0)
BLOCK = [(1137.4, 33.0, 1.0), (1236, 33.0, 0.6), (1236, 77.4, 0), (1137.4, 77.4, 0)]
EARS = [(1202, 36, 0), (1202, 22.0, 1.6), (1231.8, 21.4, 1.2), (1232.6, 36, 0)]
LEAF = [(1128, 22.0, 0.3), (1131, 17.6, 0.3), (1196, 22.2, 0), (1205, 22.0, 2.0), (1217.6, 23.6, 1.6), (1217.6, 30.6, 1.6), (1204, 30.8, 0), (1130, 24.8, 0.3)]
NOTCH = [(1121.6, 8.0, 0.4), (1130.4, 8.6, 0.4), (1130.6, 25.4, 0.4), (1126, 27.4, 0.4), (1122.6, 25, 0.4)]
SLIDER = (1142.0, 19.4)
TAB = [(1207.4, 45, 4.0), (1214, 34.8, 3.4), (1237.6, 34.8, 0.4), (1237.6, 74.6, 0.6), (1224.4, 74.6, 0.6), (1208, 50, 3.0)]
TAB_PIN = P(1221.4, 45.4)


def _block(bm):
    mesh.slab(bm, pts(BLOCK), -HALF, HALF, mm(1.4), steps=2)
    for s in (1, -1):
        side_slab(bm, s, pts(EARS), mm(6.6), mm(10.4), mm(0.7), steps=1)


def _block_cuts(bm):
    # the trough the leaf lies in
    mesh.slab(bm, pts([(1120, 20, 0), (1200.8, 20, 0), (1200.8, 39.4, 1), (1120, 36.4, 0)]), -mm(6.8), mm(6.8), 0.0)


def _pin(bm):
    for s in (1, -1):
        across(bm, frame.LEAF, mm(1.0), s * mm(5.0), s * mm(11.8), 12, mm(0.2))


def _leaf(bm):
    mesh.slab(bm, pts(LEAF), -mm(5.8), mm(5.8), mm(0.35), steps=1)
    mesh.slab(bm, pts(NOTCH), -mm(6.8), mm(6.8), mm(0.5), steps=1)


def _leaf_cuts(bm):
    top = Z(8.0)
    w = mm(0.9)
    mesh.extrude_y(bm, [(-w, top + mm(3)), (-w, top - mm(2.0)), (w, top - mm(2.0)), (w, top + mm(3))], Y(1135), Y(1115))
    # the slider's clicks down its right edge
    for k in range(8):
        c = 1153 + 5.4 * k
        mesh.box(bm, (-mm(8), Y(c + 2.4), Z(34)), (-mm(4.7), Y(c), Z(10)))


def _slider(bm):
    y, z = P(*SLIDER)
    mesh.slab(bm, [(y - mm(3.2), z - mm(3.0), mm(0.6)), (y + mm(3.2), z - mm(3.0), mm(0.6)), (y + mm(3.2), z + mm(2.6), mm(0.6)), (y - mm(3.2), z + mm(2.6), mm(0.6))],
              -mm(7.2), mm(7.2), mm(0.4), steps=1)
    for s in (1, -1):
        mesh.lathe(bm, [(0, mm(3.4)), (mm(1.0), mm(3.8)), (mm(3.6), mm(3.8)), (mm(4.2), mm(3.2)), (mm(4.2), mm(2.2)), (mm(3.8), mm(1.9)), (mm(3.8), 0)],
                   (s * mm(6.8), y, z), (s, 0, 0), 16)


def _tabs(bm):
    """The upper handguard's two ears and the pin through them."""
    for s in (1, -1):
        side_slab(bm, s, pts(TAB), HALF - mm(0.6), HALF + mm(1.5), mm(0.4), segs=5)
    mesh.lathe(bm, [(-mm(2.4), mm(3.9)), (mm(3.0), mm(3.9)), (mm(3.6), mm(3.3)), (mm(3.6), 0)], (-HALF, *TAB_PIN), (-1, 0, 0), 20)
    mesh.lathe(bm, [(-mm(2.4), mm(3.0)), (mm(2.7), mm(3.0)), (mm(3.1), mm(2.6)), (mm(3.1), 0)], (HALF, *TAB_PIN), (1, 0, 0), 18)


def build():
    steel = shading.STEEL
    made("RearSight", _block, steel, 0.25, angle=179, sharp=36, segments=1, merge=mm(0.12), cut=_block_cuts)
    crease(made("RearSightPin", _pin, shading.CARRIER, 0.2, angle=179, segments=1), 40)
    leaf = made("RearSightLeaf", _leaf, steel, 0.12, (0.0, *frame.LEAF), 179, sharp=40, segments=1, cut=_leaf_cuts)
    crease(made("RearSightSlider", _slider, shading.CARRIER, 0.2, (0.0, *P(*SLIDER)), 179, segments=1, parent=leaf), 40)
    crease(made("GuardPin", _tabs, steel, 0.2, angle=179, segments=1), 40)
