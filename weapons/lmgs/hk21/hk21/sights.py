"""The rear sight: a drum on a cross axis between two milled knobs, in a cradle with a hooded peep."""
import math

from weapon_kit import mesh
from weapon_kit.hk_rifle import TURNED
from weapon_kit.shapes import crease

from . import shading
from .frame import K, made, mm, pts

AXIS = (2907.0, 223.0)
SIGHT_ROW = 191.8
KNOB = mm(11.8)


def _base(bm):
    mesh.slab(bm, pts([(2722, 257, 0), (2728, 241, 0.6), (2742, 241, 0.6), (2744, 247, 0.4), (2796, 247, 0.4), (2798, 241, 0.6), (2822, 241, 1), (2822, 257, 0)]),
              -mm(5.0), mm(5.0), mm(0.6), steps=1)
    mesh.slab(bm, pts([(2819, 255, 0), (2822, 240, 2), (2954, 240, 2), (2957, 255, 0)]), -mm(8.4), mm(8.4), mm(1.0), steps=1)
    for side in (1, -1):
        mesh.slab(bm, pts([(2816, 276, 1), (2822, 241, 2), (2954, 241, 2), (2960, 276, 1)]), *sorted((side * mm(8.2), side * mm(9.6))), mm(0.8), steps=1)
    # the cradle: the hinge block in front, the arms over the drum, and the hood at the back
    mesh.slab(bm, pts([(2809, 186, 4), (2830, 176, 3), (2852, 173, 2), (2858, 200, 3), (2846, 236, 1), (2822, 236, 1), (2814, 214, 1)]), -mm(8.8), mm(8.8), mm(1.0), steps=1)
    for side in (1, -1):
        x0, x1 = sorted((side * mm(6.4), side * mm(8.8)))
        arm = [(2846, 174, 1), (2926, 170, 6), (2944, 158, 5), (2973, 157, 1), (2967, 195, 1), (2950, 197, 1), (2954, 246, 1), (2846, 246, 1)]
        mesh.slab(bm, pts(arm), x0, x1, mm(0.6), steps=1)
    mesh.slab(bm, pts([(2948, 178, 1), (2960, 178, 1), (2960, 246, 0), (2948, 246, 0)]), -mm(7), mm(7), mm(0.6), steps=1)


def _base_cuts(bm):
    y, z = K.P(2954, SIGHT_ROW)
    mesh.cylinder(bm, (0, y - mm(6), z), (0, y + mm(6), z), mm(1.2), 14)


def _screw(bm):
    for side in (1, -1):
        mesh.lathe(bm, [(-mm(1), 0), (-mm(1), mm(3.4)), (mm(1.8), mm(3.4)), (mm(2.4), mm(2.8)), (mm(2.4), mm(1.4)), (mm(1.3), mm(1.2)), (mm(1.3), 0)],
                   (side * mm(8.8), *K.P(2839, 197)), (side, 0, 0), 10)


def _drum(bm):
    y, z = K.P(*AXIS)
    mesh.lathe(bm, [(-mm(6.0), 0), (-mm(6.0), mm(7.0)), (mm(6.0), mm(7.0)), (mm(6.0), 0)], (0, y, z), (1, 0, 0), 8)
    for side in (1, -1):
        mesh.lathe(bm, [(mm(10.0), mm(4)), (mm(10.0), KNOB - mm(0.8)), (mm(10.8), KNOB), (mm(14.6), KNOB), (mm(15.4), KNOB - mm(0.8)), (mm(15.4), mm(9.4)),
                        (mm(13.9), mm(8.8)), (mm(13.9), mm(5.0)), (mm(16.0), mm(4.4)), (mm(16.0), mm(2.6)), (mm(17.0), 0)],
                   (0, y, z), (side, 0, 0), 22)


def build():
    steel = shading.STEEL
    made("RearSight", _base, steel, 0.3, segments=1, cut=_base_cuts, sharp=38.0)
    made("RearSightScrew", _screw, steel, 0.25, angle=TURNED)
    crease(made("RearSightDrum", _drum, steel, 0.25, (0.0, *K.P(*AXIS)), TURNED), 35)
