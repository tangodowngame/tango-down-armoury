"""The low rear sight on the gas tube's collar, and the catch that holds the collar down."""
from weapon_kit import mesh
from weapon_kit.shapes import across, crease, turned

from . import shading
from .frame import GAS_Z, P, REAR_SIGHT, Y, Z, line, made, mm, pts

COLLAR = [(911.9, 8.8), (913.3, 9.75), (975.4, 9.75), (976.4, 9.0)]
CATCH = [(903.6, 47.4, 0), (903.6, 36, 0.8), (905, 30, 0.8), (903.8, 26.6, 0.8), (904.2, 22.0, 0.8), (910.8, 22.0, 0.8), (911.8, 26.6, 0.6),
         (912.2, 47.4, 0)]
CATCH_PIN = (907.4, 41.4)
BASE = [(914.6, 30, 0), (914.6, 24.2, 0.6), (917.4, 20.8, 0.8), (928.8, 20.8, 0.8), (932.0, 24.2, 0.6), (938, 26.0, 0.4), (938, 30, 0)]
LEAF = [(921.0, 23, 0), (921.0, 12.4, 0.3), (925.2, 12.4, 0.3), (925.8, 23, 0)]


def _collar(bm):
    turned(bm, line(COLLAR), GAS_Z, 32)
    mesh.slab(bm, pts(BASE), -mm(7.0), mm(7.0), mm(0.6), steps=1)
    # the screw that moves the leaf across
    for s in (1, -1):
        across(bm, P(923.4, 24.2), mm(1.5), s * mm(5), s * mm(8.6), 12, mm(0.4))


def _catch(bm):
    mesh.slab(bm, pts(CATCH), -mm(8.2), mm(8.2), mm(0.9), steps=2)
    # its foot and the breech's rear face, inside the cover's front end
    low, high = mm(9.7), mm(7.0)
    mesh.extrude_y(bm, [(-low, Z(68)), (low, Z(68)), (low, Z(51.5)), (high, Z(51.5)), (high, Z(31)), (-high, Z(31)), (-high, Z(51.5)), (-low, Z(51.5))],
                   Y(910.0), Y(901.2))
    for s in (1, -1):
        across(bm, P(*CATCH_PIN), mm(1.7), s * mm(6), s * mm(9.4), 12, mm(0.4))


def _leaf(bm):
    mesh.slab(bm, pts(LEAF), -mm(5.9), mm(5.9), mm(0.3), steps=1)


def _leaf_cuts(bm):
    """The notch, round at its foot."""
    y0, y1 = Y(930), Y(916)
    across_section = [(-mm(1.0), Z(9)), (-mm(1.0), Z(15.2)), (-mm(0.7), Z(16.2)), (0, Z(16.7)), (mm(0.7), Z(16.2)), (mm(1.0), Z(15.2)), (mm(1.0), Z(9))]
    mesh.extrude_y(bm, across_section, y0, y1)


def build():
    crease(made("RearSightBase", _collar, shading.BLUED, 0.2, angle=179, segments=1), 36)
    crease(made("TubeCatch", _catch, shading.STEEL, 0.2, angle=179, segments=1), 40)
    made("RearSightLeaf", _leaf, shading.PINS, 0.15, (0.0, *REAR_SIGHT), 179, sharp=40, segments=1, cut=_leaf_cuts)
