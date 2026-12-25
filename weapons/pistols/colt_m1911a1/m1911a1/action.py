"""Hammer, trigger, thumb safety, grip safety, slide stop, magazine catch and pins."""
import bmesh

from weapon_kit import mesh
from weapon_kit.pistol import TURNED, controls, fuse

from . import frame, receiver, shading
from .frame import P, Y, Z, curve, left, left_outline, made, mm, outline

HAMMER_FRONT = ((304, 91), (295, 113), (286, 139), (282, 160), (280, 205), (281, 255))
HAMMER_HUB = ((300, 272), (320, 298), (305, 334), (268, 330), (249, 285))
HAMMER_BACK = ((253, 258), (255, 235), (255, 212), (252, 196), (243, 180), (230, 165), (212, 149), (199, 130))
HAMMER = curve(HAMMER_FRONT, 1) + curve(HAMMER_HUB, 1) + curve(HAMMER_BACK, 2) + \
    curve(((195, 118), (210, 101), (225, 105.5), (241, 107), (257, 106), (273, 102), (290, 95.5)), 1)
SPUR = curve(((207, 101), (197, 95), (186, 89.5), (172, 85), (158, 83), (147, 86), (139, 94), (138, 104), (146, 116),
              (159, 125), (176, 133), (195, 142.5), (211, 151)))
HAMMER_HALF, SPUR_HALF = mm(3.7), mm(4.5)

TRIGGER = curve(((866, 416), (848, 416), (824, 425), (804, 445), (792, 478), (788, 515), (792, 550), (804, 580),
                 (824, 602), (848, 613), (868, 616)), 1) + \
    curve(((879, 616), (858, 590), (846, 562), (840, 535), (838.5, 510), (841, 484), (849, 456), (862, 432),
           (877, 417)))
TRIGGER_HALF = mm(3.3)

# the grip safety, from the top of its tang down: (row, back column, half width in mm, how far the
# back's rounding reaches along and in, in mm)
GRIP_SAFETY = ((337, 112, 5.2, 4.0, 4.2), (339, 98, 6.4, 5.0, 5.2), (344, 77, 7.4, 5.8, 6.0), (354, 57, 8.1, 6.4, 6.6),
               (367, 44, 8.4, 6.8, 6.9), (384, 37, 8.5, 6.9, 7.0), (398, 38, 8.3, 6.7, 6.8), (410, 45, 7.8, 6.2, 6.3),
               (417.5, 57, 7.0, 5.4, 5.6), (420.5, 76, 5.8, 4.4, 4.6), (422, 130, 6.6, 3.6, 5.0),
               (432, 168, 7.6, 3.4, 5.4), (450, 195, 7.9, 3.2, 5.4), (471, 214, 7.9, 3.2, 5.4), (497, 229, 7.9, 3.2, 5.4),
               (524, 238, 7.9, 3.2, 5.4), (550, 240, 7.9, 3.2, 5.4), (578, 237, 7.9, 3.2, 5.4),
               (608, 227, 7.9, 3.2, 5.4), (640, 213, 7.9, 3.2, 5.4), (674, 196, 7.9, 3.2, 5.4), (704, 180, 7.9, 3.0, 5.2),
               (715, 177, 7.9, 2.9, 5.0), (727, 182, 7.7, 2.6, 4.6), (734, 193, 7.2, 1.6, 3.6))

# the left side picture's columns and rows
STOP_PLATE = ((592, 794, 0), (530, 791.5, 3), (508, 794, 3.5), (508, 829, 3.5), (530, 831, 3), (592, 826, 0),
              (664, 824, 0.5), (664, 796, 0.5))
STOP_PAD = ((591, 795, 0.6), (667, 795, 0.8), (667, 816, 1.5), (650, 823, 1.5), (591, 825, 0.6))
STOP_LUG = ((640, 785, 0.6), (667, 785, 0.6), (667, 805, 0), (640, 805, 0))
SAFETY_PLATE = ((821, 788, 0.8), (836, 789, 0.5), (868, 800, 2), (890, 806, 5), (924, 825, 2.5), (935, 838, 1.5),
                (927, 848, 2), (900, 859, 6), (881, 876, 4), (870, 886.5, 1.2), (853, 883, 4), (839, 871, 5),
                (833, 850, 6), (827, 831, 1))
SAFETY_SHELF = ((820, 788, 1), (832, 787, 1), (866, 800, 1), (859, 832, 1), (838, 829, 2), (820, 816, 1))


def _hammer(bm):
    mesh.slab(bm, outline(HAMMER), -HAMMER_HALF, HAMMER_HALF, mm(0.4), steps=1)


def _spur(bm):
    mesh.slab(bm, outline(SPUR), -SPUR_HALF, SPUR_HALF, mm(0.8), steps=1)


def _trigger(bm):
    mesh.slab(bm, outline(TRIGGER), -TRIGGER_HALF, TRIGGER_HALF, mm(0.5), steps=1)


def _grip_safety(bm):
    rings = []
    for row, back, half, along, reach in GRIP_SAFETY:
        front = 262 if row < 700 else 236
        side = [(mm(half), Y(front))] + [(mm(half) - i, Y(back) - mm(along) + a)
                                         for a, i in frame.eased(mm(along), mm(reach), 0, 3)]
        rings.append([(x, y, Z(row)) for x, y in side + [(-x, y) for x, y in reversed(side)]])
    mesh.loft(bm, rings)


def _stop_plate(bm):
    controls.side_slab(bm, left_outline(STOP_PLATE), 1, mm(9.35), mm(11.75), mm(0.4), steps=1)


def _stop_pad(bm):
    controls.side_slab(bm, left_outline(STOP_PAD), 1, mm(10.4), mm(15.2), mm(0.6), steps=1)


def _stop_lug(bm):
    controls.side_slab(bm, left_outline(STOP_LUG), 1, mm(9.7), mm(11.6), mm(0.3), steps=1)


def _stop_pin(bm):
    controls.dome(bm, frame.SLIDE_STOP_PIN, -1, mm(8.6), mm(10.9), mm(2.45), mm(0.9), 14)


def _safety_plate(bm):
    controls.side_slab(bm, left_outline(SAFETY_PLATE), 1, mm(9.7), mm(12.0), mm(0.5), steps=1)


def _safety_shelf(bm):
    controls.side_slab(bm, left_outline(SAFETY_SHELF), 1, mm(10.4), mm(16.2), mm(0.8), steps=1)


def _safety_pin(bm):
    controls.dome(bm, frame.SAFETY_PIN, -1, mm(8.8), mm(10.75), mm(2.05), mm(0.5), 10)


def _pins(bm):
    controls.dome(bm, frame.HAMMER_PIN, -1, mm(8.6), mm(10.75), mm(2.05), mm(0.6), 10)
    controls.dome(bm, frame.SEAR_PIN, -1, mm(8.6), mm(10.7), mm(1.4), mm(0.5), 8)
    controls.dome(bm, P(*left(824, 840)), 1, mm(8.6), mm(10.7), mm(1.4), mm(0.5), 8)
    for side in (1, -1):
        controls.dome(bm, frame.HOUSING_PIN, side, mm(8.6), mm(10.7), mm(1.95), mm(0.6), 10)


def _catch(bm):
    """The button on the left and its plate on the right; the magazine passes between them."""
    y, z = frame.MAG_BUTTON
    r = mm(3.7)
    mesh.lathe(bm, [(0.0, r), (mm(3.0), r), (mm(3.5), r - mm(0.5)), (mm(3.5), 0.0)], (mm(8.6), y, z), (1, 0, 0), 16)
    controls.side_slab(bm, outline(receiver.CATCH_END), -1, mm(7.0), mm(9.6), mm(0.15), steps=1, segs=1)


def _clear_slivers(ob):
    """The union leaves some where the spur meets the hammer, and the bevel would grow them."""
    ob.modifiers.remove(ob.modifiers["Bevel"])
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=mm(0.06))
    bmesh.ops.dissolve_degenerate(bm, dist=mm(0.02), edges=bm.edges)
    bm.to_mesh(ob.data)
    bm.free()


def build():
    steel = shading.STEEL
    hammer = made("Hammer", fuse(_hammer, _spur), steel, 0.2, (0.0, *frame.HAMMER_PIN), angle=TURNED, segments=1)
    _clear_slivers(hammer)
    made("Trigger", _trigger, steel, 0.2, (0.0, *P(800, 515)), angle=TURNED, segments=1)
    made("GripSafety", _grip_safety, steel, 0.2, (0.0, *frame.SAFETY_PIN), angle=TURNED, segments=1)
    made("SlideStop", fuse(_stop_plate, _stop_pad, _stop_lug), steel, 0.2, (0.0, *frame.SLIDE_STOP_PIN), angle=TURNED,
         segments=1)
    made("ThumbSafety", fuse(_safety_plate, _safety_shelf), steel, 0.2, (0.0, *frame.SAFETY_PIN), angle=TURNED,
         segments=1)
    made("Pins", lambda bm: [f(bm) for f in (_pins, _stop_pin, _safety_pin)], steel, 0.2, angle=TURNED, segments=1)
    made("MagazineCatch", _catch, steel, 0.2, frame.MAG_CATCH, angle=TURNED, segments=1)
