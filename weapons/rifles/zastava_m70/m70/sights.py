"""The rear sight with its leaf and gas tube lever, and the grenade sight that lies along the gas tube
until it is raised, which also shuts off the gas."""
from weapon_kit import mesh
from weapon_kit.ak import sights as ak
from weapon_kit.shapes import across, crease, side_slab

from . import shading
from .frame import LEAF, LEVER, P, SIGHT_PIVOT, Y, Z, made, mm, pts

HALF = mm(11.3)
BLOCK = [(464, 60.4, 0.6), (475, 60.6, 1), (479, 58.4, 2), (511, 56.4, 4), (515, 51.8, 5), (522, 51.8, 5.5), (527, 57, 4),
         (527, 88, 0), (480.4, 88, 0), (480.4, 76.8, 0.6), (464, 76.8, 0)]
RAMP = [(476.5, 62, 0), (479, 57.2, 2), (497, 53.8, 6), (507.5, 49.8, 4), (512.6, 50, 3), (514.5, 62, 0)]
LEAF_PLATE = [(505.8, 50.4, 1.4), (505.8, 55.4, 1.4), (480, 55.4, 0.6), (459, 55.1, 0.2), (459, 51.7, 0.2), (497, 50.8, 1)]
LEAF_HALF = mm(5.6)
BLADE = [(452.8, 57.4, 0.4), (451.8, 47.8, 0.6), (454.4, 47.2, 0.4), (457.4, 49.8, 1), (461.6, 50.6, 0.4), (461.6, 56.2, 0.4),
         (457, 57.6, 0.6)]
KNOB = P(457.6, 53.4)
SLIDER = P(470, 52.85)
AT_LEVER = (LEVER[0] - ak.LEVER_PIVOT[0], LEVER[1] - ak.LEVER_PIVOT[1])
AT_SLIDER = (SLIDER[0] - ak.SLIDER[0], SLIDER[1] - ak.SLIDER[1])

# the grenade sight, folded
CHEEK = [(636.4, 56.6, 0), (724.5, 57.9, 1.5), (728, 58.4, 1.5), (765, 90, 2), (762.6, 93, 2), (752, 96.4, 6), (741, 95.6, 8),
         (732.6, 88, 6), (726, 79.2, 8), (715, 72.8, 12), (700, 67.2, 15), (682, 62.8, 15), (661, 60.3, 8), (638.6, 59.5, 0)]
CHEEK_IN, CHEEK_OUT = mm(10.2), mm(12.4)
WINDOW = [(711, 63.8, 0.8), (729.4, 62.8, 1.6), (734.4, 68, 2), (732.6, 73.8, 1.5), (727.6, 73.4, 1.5), (711.2, 67, 0.8)]
BRIDGE = (57.8, 59.5)  # the underside of the plate joining the cheeks, from its back to its front
APERTURES = ((649.5, 667), (683, 701))
def _block(bm):
    mesh.slab(bm, pts(BLOCK), -HALF, HALF, mm(1.0), steps=1)
    for s in (1, -1):
        side_slab(bm, s, pts(RAMP), mm(6.6), mm(10.1), mm(0.6))
        # the leaf's hinge
        across(bm, LEAF, mm(3.4), s * mm(5.9), s * mm(11.6), 12, mm(0.8))
    # the lever's pin comes through on the left
    across(bm, LEVER, mm(4.0), mm(8), HALF + mm(1.5), 14, mm(0.5))


def _block_cuts(bm):
    # the carrier and the cover run in under its back
    mesh.box(bm, (-mm(10.1), Y(479.4), Z(90)), (mm(10.1), Y(450), Z(68.6)))
    """The round recess the gas tube's lever swings in, on the right."""
    across(bm, LEVER, ak.SWEEP, mm(1.0) - HALF, -HALF - mm(6), 28)


def _leaf(bm):
    mesh.slab(bm, pts(LEAF_PLATE), -LEAF_HALF, LEAF_HALF, mm(0.4), steps=1)


def _leaf_cuts(bm):
    y0 = Y(498)
    for k in range(6):
        for s in (1, -1):
            x0, x1 = sorted((s * (LEAF_HALF - mm(1.1)), s * (LEAF_HALF + mm(3))))
            mesh.box(bm, (x0, y0 + mm(3.4 * k), Z(60)), (x1, y0 + mm(3.4 * k + 1.7), Z(47)))


def _notch_block(bm):
    """The notch at the leaf's end with the small knobs that move it for wind."""
    mesh.slab(bm, pts(BLADE), -mm(7.0), mm(7.0), mm(0.4), steps=1)
    for s in (1, -1):
        prof = [(mm(6.0), mm(3.4)), (mm(9.6), mm(3.4)), (mm(10.2), mm(2.8)), (mm(10.2), mm(1.0))]
        mesh.lathe(bm, prof, (0, *KNOB), (s, 0, 0), 12)


def _notch(bm):
    w, top = mm(1.0), Z(47.2)
    mesh.extrude_y(bm, [(-w, top + mm(2)), (-w, top - mm(1.9)), (w, top - mm(1.9)), (w, top + mm(2))], Y(465), Y(448))


def _grenade_sight(bm):
    mesh.slab(bm, pts(CHEEK), -CHEEK_OUT, CHEEK_OUT, mm(0.5), steps=1)


def _grenade_sight_cuts(bm):
    """Hollows it to two cheeks and the plate between them."""
    x = CHEEK_IN
    back, front = BRIDGE
    mesh.prism(bm, [P(*p) for p in ((600, back), (724, front), (724, 40), (790, 40), (790, 120), (600, 120))], -x, x)


def _grenade_sight_holes(bm):
    """The openings in the plate, and the cheeks' windows."""
    mesh.slab(bm, pts(WINDOW), -mm(20), mm(20), 0.0, segs=3)
    for c0, c1 in APERTURES:
        mesh.box(bm, (-mm(8.4), Y(c1), Z(66)), (mm(8.4), Y(c0), Z(50)))


def build():
    steel = shading.STEEL
    made("RearSightBlock", _block, steel, 0.2, angle=179, sharp=40, segments=1, cut=_block_cuts)
    made("GasTubeLever", lambda bm: ak.lever(bm, AT_LEVER, mm(10.8)), steel, 0.25, segments=1)
    leaf = made("RearSightLeaf", _leaf, shading.BLUED, 0.12, (0.0, *LEAF), 179, sharp=40, segments=1, cut=_leaf_cuts)
    crease(made("RearSightSlider", lambda bm: ak.slider(bm, AT_SLIDER), shading.BLUED, 0.2, (0.0, *SLIDER), 179,
                segments=1, parent=leaf), 40)
    made("RearSightNotch", _notch_block, shading.BLUED, 0.15, (0.0, *KNOB), 179, sharp=40, segments=1, parent=leaf,
         cut=_notch)
    made("GrenadeSight", _grenade_sight, shading.BLUED, 0.2, (0.0, *SIGHT_PIVOT), 179, sharp=40, segments=1,
         first=(_grenade_sight_holes,), cut=_grenade_sight_cuts)
