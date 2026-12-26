"""The rear sight: its block with the gas tube's lever, and the leaf with its slider and notch."""
from weapon_kit import mesh
from weapon_kit.ak import sights as ak
from weapon_kit.shapes import across, crease, side_slab

from . import shading
from .frame import LEAF, LEVER, P, Y, Z, made, mm, pts

HALF = mm(11.3)
BLOCK = [(917.4, 49.6, 0.6), (944, 47, 1), (958, 42.6, 2), (1004, 39.6, 4), (1016, 27, 5), (1036, 24.6, 6), (1041.4, 32, 3),
         (1041.4, 90, 0), (957, 90, 0), (957, 77, 0.6), (927, 69.4, 0.6), (917.4, 63, 0.6)]
RAMP = [(926, 56, 0), (925.4, 38.4, 0.8), (945, 34.6, 4), (971, 30, 6), (985, 23.8, 5), (1002, 21.4, 4), (1012, 25, 4), (1016, 56, 0)]
SLIDER = P(918.6, 25.2)
SLIDER_BOX = (917.4, 929.0, 19.0, 31.8)  # its ends, top and foot
PIN = P(1004, 23.4)
AT_LEVER = (LEVER[0] - ak.LEVER_PIVOT[0], LEVER[1] - ak.LEVER_PIVOT[1])


def _block(bm):
    mesh.slab(bm, pts(BLOCK), -HALF, HALF, mm(1.0), steps=1)
    for s in (1, -1):
        side_slab(bm, s, pts(RAMP), mm(6.6), mm(10.1), mm(0.6))
        across(bm, PIN, mm(2.2), s * mm(5.9), s * mm(11.4), 12, mm(0.5))
    # the lever's pin comes through on the left
    across(bm, LEVER, mm(4.0), mm(8), HALF + mm(1.5), 16, mm(0.5))


def _block_cuts(bm):
    """The space the carrier and cover run in under."""
    mesh.box(bm, (-mm(10.1), Y(938), Z(94)), (mm(10.1), Y(905), Z(57)))


def _slider(bm):
    """The slider with a round button at each side, which stand further back than it does."""
    c0, c1, top, foot = SLIDER_BOX
    x, r = mm(7.8), mm(4.3)
    mesh.box(bm, (-x, Y(c1), Z(foot)), (x, Y(c0), Z(top)))
    for s in (1, -1):
        mesh.lathe(bm, [(0, r - mm(0.5)), (mm(0.5), r), (mm(3.9), r), (mm(4.5), r - mm(0.7)), (mm(4.8), r * 0.5)],
                   (s * (x - mm(0.6)), *SLIDER), (s, 0, 0), 18)


def build():
    steel = shading.STEEL
    made("RearSightBlock", _block, shading.BLUED, 0.2, angle=179, sharp=40, segments=1, cut=_block_cuts)
    made("GasTubeLever", lambda bm: ak.lever(bm, AT_LEVER, mm(11.0)), steel, 0.25, segments=1)
    leaf = made("RearSightLeaf", lambda bm: ak.leaf(bm, LEAF), shading.LEAF, 0.12, (0.0, *LEAF), 179, sharp=40, segments=1,
                cut=lambda bm: ak.leaf_cuts(bm, LEAF))
    crease(made("RearSightSlider", _slider, shading.PINS, 0.2, (0.0, *SLIDER), 179, segments=1,
                parent=leaf), 40)
