"""Hammer, trigger, slide stop with its spring clip, magazine catch and lanyard loop."""
import math

from weapon_kit import mesh
from weapon_kit.pistol import TURNED, controls, fine_cut, fuse
from weapon_kit.pistol.relief import spline

from . import frame, receiver, shading
from .frame import RELIEF, P, Y, Z, made, mm, outline, right

F = frame.FRAME_HALF

# the hammer's round head: its middle, the reach of its teeth and of the gaps between them
HEAD, HEAD_R, TOOTH_R = (1845.0, 97.0), 53.5, 61.0
TEETH, PITCH = 14, 17.0
HAMMER_HALF = 3.6
SHANK = ((1897, 140), (1896, 180), (1890, 230), (1888, 290), (1884, 322), (1870, 346), (1846, 352), (1822, 338), (1812, 310), (1806, 250), (1799, 200), (1796, 152))

TRIGGER_FACE = spline(((1164, 425.6), (1151, 433.6), (1142, 445), (1137, 458), (1136, 472), (1138.6, 490), (1143, 512), (1146.4, 532), (1147, 550), (1145, 568),
                       (1139, 588), (1130, 607), (1118, 625), (1104, 641), (1090, 654), (1080, 662.4)), 1)
TRIGGER = [*TRIGGER_FACE, (1077, 668), (1077.6, 675.6), (1082, 679), (1130, 678.4), (1180, 676), (1228, 664), (1262, 640), (1284, 600), (1290, 552), (1282, 502),
           (1258, 462), (1222, 434), (1190, 425.4)]
TRIGGER_HALF = 3.65

STOP_PLATE = ((1390.6, 306, 0), (1390.6, 340, 1.2), (1377, 356.6, 1.6), (1300, 361.4, 0), (1200, 371.6, 0), (1120, 377.6, 0), (1064, 381, 3.0), (1028, 372, 3.0),
              (1016, 338, 3.6), (1028, 302, 3.0), (1062, 294.6, 3.0), (1110, 297, 0), (1200, 299, 0), (1300, 302.4, 0))
STOP_LUG = ((1336, 304, 0), (1356, 287.6, 0.3), (1390.6, 287.6, 0.2), (1390.6, 312, 0), (1336, 312, 0))
# the thumb's shelf: (column, top row, foot row, how far out in mm)
SHELF = ((1146, 300, 324, 12.5), (1172, 299.4, 319.4, 14.0), (1193, 298.8, 314, 15.4), (1290, 303.2, 319.6, 15.5), (1374, 307.6, 326, 15.5), (1387, 309, 330, 15.0))
STOP_IN, STOP_OUT = F + 0.08, F + 1.5

CLIP = ((250, 115, 0.5), (331, 115, 0.6), (341, 120, 0.6), (341, 124, 0.2), (332.4, 124.6, 0), (332.4, 131.4, 0), (341, 132, 0.2), (341, 135, 0.6), (332, 141, 0.6),
        (250, 141, 0.8))
CLIP_OUT = F - 0.15
GROOVE = ((270, 123.6), (334, 123.6), (334, 132.4), (270, 132.4))

LOOP_ENDS, LOOP_OUT, LOOP_R = ((1792, 1238), (1886, 1183)), 16.0, mm(0.95)


def _hammer(bm):
    c, r = HEAD
    head = []
    for k in range(TEETH):
        a = math.radians(208 - PITCH * k)
        for turn, reach in ((3.6, TOOTH_R - 1.0), (-3.6, TOOTH_R), (-5.6, HEAD_R), (-11.4, HEAD_R)):
            t = a + math.radians(turn)
            head.append((c + reach * math.cos(t), r - reach * math.sin(t)))
    pts = [*head, *SHANK]
    mesh.prism(bm, [P(*p) for p in pts], -mm(HAMMER_HALF), mm(HAMMER_HALF))


def _hammer_eye(bm):
    y, z = P(*HEAD)
    mesh.lathe(bm, [(-mm(6), mm(3.0)), (-mm(HAMMER_HALF - 0.6), mm(2.35)), (mm(HAMMER_HALF - 0.6), mm(2.35)), (mm(6), mm(3.0))], (0, y, z), (1, 0, 0), 12)


def _trigger(bm):
    RELIEF.both(bm, [RELIEF.edge([(c, r, TRIGGER_HALF, 0.55, 0.6) for c, r in TRIGGER], 1)])


def _stop_plate(bm):
    controls.side_slab(bm, outline(STOP_PLATE), 1, mm(STOP_IN), mm(STOP_OUT), mm(0.35), steps=1, segs=3)


def _stop_lug(bm):
    controls.side_slab(bm, outline(STOP_LUG), 1, mm(9.95), mm(STOP_OUT - 0.35), mm(0.2), steps=1)


def _stop_shelf(bm):
    rings = []
    for col, top, foot, out in SHELF:
        c = min(0.35, (out - 12.0) / 3)
        ring = [(12.0, top), (out - c, top), (out, top + 4), (out, foot - 4), (out - c, foot), (12.0, foot + 4)]
        rings.append([(mm(x), *P(col, r)) for x, r in ring])
    mesh.loft(bm, rings)


def _clip(bm):
    controls.side_slab(bm, outline(CLIP, right), -1, mm(receiver.BED_X + 0.1), mm(CLIP_OUT), mm(0.3), steps=1, segs=2)


def _clip_groove(bm):
    pts = [P(*right(*p)) for p in GROOVE]
    mesh.prism(bm, pts, -mm(F + 2), -mm(CLIP_OUT - 0.6))
    for at in (260, 326):
        y, z = P(*right(at, 127))
        mesh.lathe(bm, [(-mm(0.2), mm(2.5)), (mm(4), mm(2.5))], (-mm(receiver.BED_X), y, z), (-1, 0, 0), 12)


def _clip_pins(bm):
    for at in (260, 326):
        controls.dome(bm, P(*right(at, 127)), -1, mm(receiver.BED_X - 0.05), mm(F + 0.35), mm(2.1), mm(0.8), 10)


def _catch(bm):
    """The button on the left, and its screwed end on the right."""
    y, z = frame.MAG_BUTTON
    mesh.lathe(bm, [(0.0, mm(2.95)), (mm(2.9), mm(2.95)), (mm(3.4), mm(2.5)), (mm(3.7), mm(1.4)), (mm(3.75), 0.0)], (mm(9.6), y, z), (1, 0, 0), 16)
    controls.slotted_screw(bm, frame.MAG_BUTTON, -1, mm(8.6), mm(F - 0.1), mm(2.2), 160.0, mm(0.7), segs=6)


def _loop(bm):
    """A bow of wire let into the handle's lower corner."""
    (y0, z0), (y1, z1) = (P(*p) for p in LOOP_ENDS)
    path = []
    for k in range(10):
        a = math.pi * k / 9
        t = 0.5 - 0.5 * math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a))
        path.append((mm(F - 0.9) + mm(LOOP_OUT - 0.95 - F + 0.9) * math.sin(a) ** 0.7, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t))
    mesh.sweep(bm, path, LOOP_R, 6)


def build():
    steel = shading.STEEL
    hammer = made("Hammer", _hammer, shading.HAMMER, 0.2, (0.0, *frame.HAMMER_PIN), angle=TURNED, segments=1)
    fine_cut(hammer, _hammer_eye)
    made("Trigger", _trigger, shading.HAMMER, 0.2, (0.0, *P(1200, 550)), angle=TURNED, segments=1)
    made("SlideStop", fuse(_stop_plate, _stop_lug, _stop_shelf), steel, 0.2, (0.0, *frame.SLIDE_STOP_PIN), angle=TURNED, segments=1)
    made("StopClip", _clip, steel, 0.2, angle=TURNED, sharp=35, segments=1, cut=_clip_groove)
    made("Pins", _clip_pins, shading.PINS, 0.2, angle=TURNED, segments=1)
    made("MagazineCatch", _catch, shading.PINS, 0.2, frame.MAG_CATCH, angle=TURNED, segments=1)
    made("LanyardLoop", _loop, shading.PINS, 0.2, angle=TURNED, segments=1)
