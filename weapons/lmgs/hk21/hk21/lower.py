"""The plastic trigger group with the G3's insides: housing, guard and smooth grip in one moulding, the
teardrop selector with its four places, and the trigger."""
from weapon_kit import hk, mesh
from weapon_kit.hk_rifle import lower as group

from . import frame, shading
from .frame import K, made, mm, pts

HALF = frame.HOUSING_HALF
HOUSING = [(2385, 463, 1), (2913, 463, 2), (2912, 546, 2.6), (2904, 553, 2), (2868, 553, 10), (2832, 572, 14), (2812, 604, 12),
           (2806, 655, 1), (2618, 655, 1), (2396, 645, 2), (2352, 643, 6), (2333, 628, 3), (2333, 602, 3), (2350, 592, 3),
           (2374, 584, 5), (2382, 560, 3)]
FRONT = [(2620, 640), (2664, 735), (2690, 782), (2728, 868), (2770, 966)]
BACK = [(2818, 596), (2810, 622), (2812, 655), (2838, 700), (2870, 749), (2920, 820), (2966, 888)]
GRIP = hk.Grip([K.P(*p) for p in FRONT], [K.P(*p) for p in BACK], mm(14.2), grooves=(0.2, 0.9), groove_depth=0.0, swell=mm(1.6),
               flare=mm(0.9), ring=24, foot=((mm(0.2), mm(3.2)), (mm(1.2), mm(5.6)), (mm(3.6), mm(6.9)), (mm(8.0), mm(7.4))))
GUARD = [(2391, 636, 0), (2413, 686, 26), (2438, 749, 14), (2478, 777, 13), (2600, 777, 16), (2650, 753, 16), (2704, 744, 0)]
AXIS = (2640.0, 547.0)
SELECTOR = [(2600, 556, 6), (2602, 527, 7), (2618, 511, 8), (2680, 480, 4), (2694, 480, 2.4), (2707, 491, 2.0), (2702, 504, 6), (2676, 560, 8),
            (2660, 581, 8), (2630, 586, 8)]
MARK = ((2621.5, 580.5), (2634.5, 558.0))
TRIGGER = [(2570, 634, 0), (2577, 676, 30), (2574, 706, 16), (2558, 735, 14), (2542, 749, 0)]


def _grip(bm):
    """The kit's grip without its finger grooves, and so with fewer rings."""
    rings = [[(x, y, z + mm(2.5)) for x, y, z in GRIP.ring(0.0, inset=mm(1.5))]] + [GRIP.ring(s) for s in (0.0, 0.06, 0.15, 0.30, 0.48, 0.66, 0.84, 1.0)]
    front, back = GRIP.heel()
    d = (back - front).normalized()
    for inset, down in GRIP.foot:
        rings.append([(x, y + d.y * down, z - d.x * down) for x, y, z in GRIP.ring(1.0, inset=inset)])
    mesh.loft(bm, rings)


def _housing(bm):
    mesh.slab(bm, pts(HOUSING), -HALF, HALF, mm(2.0), steps=2)
    _grip(bm)
    line = mesh.fillet(pts(GUARD), 0.0, segs=9, closed=False)
    n = len(line)
    widths = [mm(5.0) if i < n - 1 else mm(9) for i in range(n)]
    mesh.slab(bm, mesh.strip(line, widths), -mm(5.8), mm(5.8), mm(1.7), steps=2)


def _housing_cuts(bm):
    group.pin_hole(bm, K.P(2352, 613), mm(3.0))
    slot = mesh.fillet(pts([(2536, 640, 1), (2606, 640, 1), (2606, 680, 1), (2536, 680, 1)]), 0.0, 2)
    mesh.prism(bm, slot, -mm(4.6), mm(4.6))


def _trigger(bm):
    line = mesh.fillet(pts(TRIGGER), 0.0, segs=9, closed=False)
    n = len(line)
    widths = [K.px(46 - 20 * (i / (n - 1)) ** 0.8 - 18 * max(0.0, i / (n - 1) - 0.5) / 0.5) for i in range(n)]
    mesh.slab(bm, mesh.strip(line, widths), -mm(3.9), mm(3.9), mm(1.3), steps=2)


def _selector(bm):
    """A flat moulded lever, its rear edge lifted for the thumb."""
    mesh.slab(bm, pts(SELECTOR), HALF + mm(1.2), HALF + mm(5.2), mm(1.1), steps=1, segs=4)
    mesh.cylinder(bm, (HALF - mm(3), *K.P(*AXIS)), (HALF + mm(1.6), *K.P(*AXIS)), mm(6.0), 14)
    lip = mesh.strip([K.P(2688, 489), K.P(2700, 499)], mm(3.0))
    mesh.slab(bm, lip, HALF + mm(3), HALF + mm(8.4), mm(0.9), steps=1)


def _stub(bm):
    y, z = K.P(*AXIS)
    mesh.lathe(bm, [(-mm(3), 0), (-mm(3), mm(5.4)), (mm(1.5), mm(5.4)), (mm(2.0), mm(4.9)), (mm(2.0), 0)], (-HALF, y, z), (-1, 0, 0), 14)


def build():
    made("TriggerHousing", _housing, shading.PLASTIC, 0.3, segments=1, cut=_housing_cuts, merge=mm(0.12), sharp=40.0)
    made("Trigger", _trigger, shading.STEEL, 0.3, (0.0, *K.P(2574, 610)), segments=1)
    made("Selector", _selector, shading.SELECTOR, 0.25, (HALF, *K.P(*AXIS)), segments=1)
    made("SelectorAxle", _stub, shading.PLASTIC, 0.25, segments=1)
