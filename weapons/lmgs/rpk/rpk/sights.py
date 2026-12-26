"""The rear sight: a tangent leaf whose notch slides across for wind, on its block, and the lever that
locks the gas tube."""
from weapon_kit import mesh
from weapon_kit.ak import sights as ak
from weapon_kit.shapes import across, crease, side_slab

from . import shading
from .frame import LEAF, LEVER, P, Y, Z, made, mm, pts

HALF = mm(11.3)
BLOCK = [(827, 70, 0), (827, 18, 4.5), (832, 12.8, 4), (840, 12.8, 3), (846, 18.6, 2), (934, 24.6, 0.8), (934, 33, 0.6),
         (930, 35, 0.6), (930, 70, 0)]
RAMP = [(845, 24, 0), (853, 7.4, 2), (866, 8, 4), (890, 13, 10), (912, 19.6, 10), (930, 22, 0.6), (930, 27, 0)]
TONGUE = [(924, 33.4, 0), (938.4, 33.4, 2), (938.4, 71.4, 0), (924, 71.4, 0)]
LEAF_PLATE = [(852.4, 11.5, 0), (853.4, 8.6, 1), (862, 8.2, 1), (936, 9.4, 0.2), (936, 14.0, 0.2), (884, 15.4, 0.6), (853.4, 14.6, 1)]
LEAF_HALF = mm(5.6)
KNOB = P(941, 11.0)
BLADE = [(938.6, 12, 0), (938.6, 1.6, 0.4), (943.0, 1.6, 0.4), (943.0, 12, 0)]
SLIDER = P(922, 11.4)
AT_LEVER = (LEVER[0] - ak.LEVER_PIVOT[0], LEVER[1] - ak.LEVER_PIVOT[1])
AT_SLIDER = (SLIDER[0] - ak.SLIDER[0], SLIDER[1] - ak.SLIDER[1])


def _block(bm):
    mesh.slab(bm, pts(BLOCK), -HALF, HALF, mm(1.0), steps=1)
    # what the top cover's front end sits on
    mesh.slab(bm, pts(TONGUE), -mm(8.6), mm(8.6), mm(0.8), steps=1)
    for s in (1, -1):
        side_slab(bm, s, pts(RAMP), mm(6.6), mm(10.1), mm(0.6))
    # the lever's pin comes through on the left, and the leaf's on both sides
    across(bm, LEVER, mm(4.0), mm(8), HALF + mm(1.5), 18, mm(0.5))
    for s in (1, -1):
        across(bm, LEAF, mm(1.9), s * mm(5.9), s * mm(11.4), 12, mm(0.4))


def _block_cuts(bm):
    ak.rear_block_cuts(bm, AT_LEVER, HALF)


def _leaf(bm):
    mesh.slab(bm, pts(LEAF_PLATE), -LEAF_HALF, LEAF_HALF, mm(0.4), steps=1)
    y, z = KNOB
    mesh.box(bm, (-mm(8.2), Y(935.4), Z(15.6)), (mm(8.2), Y(946.4), Z(6.6)))


def _leaf_cuts(bm):
    y0 = Y(873)
    for k in range(8):
        for s in (1, -1):
            x0, x1 = sorted((s * (LEAF_HALF - mm(1.1)), s * (LEAF_HALF + mm(3))))
            mesh.box(bm, (x0, y0 + mm(3.0 * k), Z(20)), (x1, y0 + mm(3.0 * k + 1.5), Z(2)))


def _windage(bm):
    """The screw's knobs and the notched blade it carries across."""
    mesh.slab(bm, pts(BLADE), -mm(5.6), mm(5.6), mm(0.4), steps=1)
    y, z = KNOB
    for s in (1, -1):
        prof = [(mm(7.6), mm(3.0)), (mm(8.6), mm(4.0)), (mm(9.0), mm(4.5)), (mm(12.6), mm(4.5)), (mm(13.2), mm(3.9)),
                (mm(13.2), mm(2.6)), (mm(12.4), mm(2.2)), (mm(12.4), mm(0.8))]
        mesh.lathe(bm, prof, (0, y, z), (s, 0, 0), 18)


def _notch(bm):
    w, top = mm(1.0), Z(1.6)
    mesh.extrude_y(bm, [(-w, top + mm(2)), (-w, top - mm(1.9)), (w, top - mm(1.9)), (w, top + mm(2))], Y(930), Y(950))


def build():
    steel = shading.STEEL
    made("RearSightBlock", _block, steel, 0.3, angle=50, merge=mm(0.15), segments=1, cut=_block_cuts)
    made("GasTubeLever", lambda bm: ak.lever(bm, AT_LEVER, mm(10.8)), steel, 0.25, segments=1)
    leaf = made("RearSightLeaf", _leaf, shading.BLUED, 0.12, (0.0, *LEAF), 179, sharp=40, segments=1, cut=_leaf_cuts)
    crease(made("RearSightSlider", lambda bm: ak.slider(bm, AT_SLIDER), shading.BLUED, 0.2, (0.0, *SLIDER), 179,
                segments=1, parent=leaf), 40)
    made("RearSightWindage", _windage, shading.BLUED, 0.15, (0.0, *KNOB), 179, sharp=40, segments=1, parent=leaf,
         cut=_notch)
