"""Hammer, trigger, and the controls on the left: takedown lever, decocker, slide catch."""
import math

from weapon_kit import mesh
from weapon_kit.pistol import TURNED, controls, fine_cut, fuse

from . import frame, shading
from .frame import P, Y, Z, curve, made, mm, outline

HAMMER = ((1138, 108, 1), (1157, 108, 2), (1168, 116, 3), (1182, 118, 3), (1196, 112, 3), (1207, 110, 2), (1216, 117, 2),
          (1219, 127, 2), (1215, 139, 2), (1200, 150, 4), (1180, 159, 6), (1167, 170, 4), (1150, 205, 8),
          (1112, 262, 3), (1092, 272, 3), (1072, 262, 3), (1072, 240, 5), (1108, 192, 10), (1124, 160, 8), (1130, 126, 4))
HAMMER_HALF = mm(3.8)
SPUR = ((1217.5, 122), (1218.5, 128), (1216.5, 134), (1212, 140.5), (1205, 146.3))

TRIGGER = ((676, 268, 0), (716, 262, 0), (742, 285, 0), (762, 329, 0),
           *curve(((760, 334), (745, 348), (727, 362), (714, 380), (705, 402), (692, 424), (674, 443), (653, 456), (632, 460),
                   (618, 457.5)), 2),
           *curve(((604.5, 449), (630, 440), (651, 426), (667, 405), (676, 378), (677.5, 330)), 2))
TRIGGER_HALF = mm(3.9)

TAKEDOWN = ((537, 194, 0.8), (640, 194, 0), (640, 249, 0), (562, 249, 1.5), (537, 240, 2.6))
TAKEDOWN_PAD = ((628, 196, 0.4), (682, 196, 2.0), (692, 208, 1.8), (692, 238, 2.0), (680, 254, 2.2), (628, 254, 0.4))
DECOCKER_ARM = ((866, 214, 0.5), (891, 214, 0.5), (893, 316, 1), (875, 318, 1), (863, 300, 6), (860, 270, 10))
DECOCKER_PAD = ((847, 208, 0.8), (902, 207, 0.6), (909, 220, 1), (928, 221, 1.6), (936, 231, 1.6), (933, 252, 2),
                (915, 259, 2), (858, 261, 2), (850, 252, 1))
CATCH_PAD = ((971, 194.5, 0.5), (1057, 194.5, 0.5), (1057, 208, 2.5), (1046, 221, 2.5), (985, 221, 2.5), (974, 208, 2.5))
CATCH_ARM = ((986, 203, 0.5), (1044, 203, 0.5), (1040, 213, 0.5), (991, 213, 0.5))


def _hammer(bm):
    mesh.slab(bm, outline(HAMMER), -HAMMER_HALF, HAMMER_HALF, mm(0.5), steps=1)


def _spur_grooves(bm):
    for c, r in SPUR:
        y, z = P(c, r)
        mesh.prism(bm, [(y + mm(0.35) * math.cos(a), z + mm(0.35) * math.sin(a))
                        for a in (math.pi / 2 * k + 0.6 for k in range(4))], -mm(8), mm(8))


def _trigger(bm):
    mesh.slab(bm, outline(TRIGGER), -TRIGGER_HALF, TRIGGER_HALF, mm(1.0), steps=2, segs=3)


def _ribs(x, col0, col1, rows, depth=0.45, wide=0.36):
    """Grooves along a pad's outer face at x."""
    def build(bm):
        for row in rows:
            z = Z(row)
            mesh.extrude_y(bm, [(x + mm(0.3), z + mm(wide)), (x + mm(0.3), z - mm(wide)), (x - mm(depth), z)],
                           Y(col0), Y(col1))
    return build


def _rows(first, last, count):
    return [first + (last - first) * k / (count - 1) for k in range(count)]


def _takedown(bm):
    controls.side_slab(bm, outline(TAKEDOWN), 1, mm(13.5), mm(15.4), mm(0.4), steps=1)


def _takedown_pad(bm):
    controls.side_slab(bm, outline(TAKEDOWN_PAD), 1, mm(13.5), mm(17.4), mm(0.6), steps=1)


def _takedown_axle(bm):
    controls.dome(bm, frame.TAKEDOWN_PIN, 1, mm(12), mm(17.2), mm(2.75), mm(1.7), 18)
    y, z = frame.TAKEDOWN_PIN
    mesh.lathe(bm, [(0.0, mm(4.5)), (mm(1.8), mm(4.5)), (mm(2.2), mm(4.1)), (mm(2.2), 0.0)],
               (-mm(12.2), y, z), (-1, 0, 0), 18)


def _decocker_arm(bm):
    controls.side_slab(bm, outline(DECOCKER_ARM), 1, frame.mm(13.4), mm(16.1), mm(0.3), steps=1)


def _decocker_pad(bm):
    controls.side_slab(bm, outline(DECOCKER_PAD), 1, mm(15.5), mm(19.8), mm(0.7), steps=1)


def _catch_pad(bm):
    controls.side_slab(bm, outline(CATCH_PAD), 1, mm(14.6), mm(18.0), mm(0.6), steps=1)


def _catch_arm(bm):
    controls.side_slab(bm, outline(CATCH_ARM), 1, mm(13.55), mm(15.2), mm(0.2), steps=1, segs=1)


def _pins(bm):
    """The trigger's pin: slotted on the left, plain on the right."""
    controls.slotted_screw(bm, frame.TRIGGER_PIN, 1, mm(12), frame.FRAME_HALF + mm(0.25), mm(2.35), 0.0, mm(0.55), segs=8)
    controls.dome(bm, frame.TRIGGER_PIN, -1, mm(12), frame.FRAME_HALF + mm(0.3), mm(2.35), mm(0.3), 16)


def _mag_catch(bm):
    """The button on the left and its plain end on the right; the magazine passes between them."""
    y, z = frame.MAG_BUTTON
    x, r = mm(12.4), mm(4.2)
    mesh.lathe(bm, [(0.0, r), (mm(4.6), r), (mm(5.2), r - mm(0.6)), (mm(5.2), 0.0)], (x, y, z), (1, 0, 0), 18)
    mesh.lathe(bm, [(0.0, r), (mm(3.8), r), (mm(4.3), r - mm(0.5)), (mm(4.3), 0.0)], (-x, y, z), (-1, 0, 0), 16)


def _mag_catch_ribs(bm):
    y, z = frame.MAG_BUTTON
    x = mm(17.6)
    for k in range(-3, 4):
        dz = mm(1.1) * k
        mesh.extrude_y(bm, [(x + mm(0.3), z + dz + mm(0.4)), (x + mm(0.3), z + dz - mm(0.4)), (x - mm(0.45), z + dz)],
                       y - mm(6), y + mm(6))


def build():
    steel = shading.STEEL
    hammer = made("Hammer", _hammer, steel, 0.25, (0.0, *frame.HAMMER_PIN), segments=1)
    fine_cut(hammer, _spur_grooves)
    made("Trigger", _trigger, steel, 0.2, (0.0, *frame.TRIGGER_PIN), angle=TURNED, segments=1)
    lever = made("TakedownLever", fuse(_takedown, _takedown_pad, _takedown_axle), steel, 0.2,
                 (0.0, *frame.TAKEDOWN_PIN), angle=TURNED, segments=1)
    fine_cut(lever, _ribs(mm(17.4), 631, 720, _rows(203, 247, 7)))
    decocker = made("Decocker", fuse(_decocker_arm, _decocker_pad), steel, 0.2, (0.0, *frame.DECOCKER_PIN),
                    angle=TURNED, segments=1)
    fine_cut(decocker, _ribs(mm(19.8), 830, 950, _rows(214, 253, 6)))
    catch = made("SlideCatch", fuse(_catch_pad, _catch_arm), steel, 0.2, (0.0, *frame.SLIDE_CATCH_PIN),
                 angle=TURNED, segments=1)
    fine_cut(catch, _ribs(mm(18.0), 950, 1080, _rows(200.5, 214.5, 3)))
    made("Pins", _pins, steel, 0.2, angle=TURNED, segments=1)
    button = made("MagazineCatch", _mag_catch, steel, 0.2, frame.MAG_CATCH, angle=TURNED, segments=1)
    fine_cut(button, _mag_catch_ribs)
