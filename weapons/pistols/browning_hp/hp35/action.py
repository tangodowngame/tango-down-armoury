"""Hammer, trigger, safety levers, slide stop, magazine catch and pins."""
from weapon_kit import mesh
from weapon_kit.pistol import TURNED, controls, fuse
from weapon_kit.pistol.relief import spline

from . import frame, receiver, shading
from .frame import RELIEF, P, left, made, mm, outline

SKIN, REAR = frame.FRAME_HALF, frame.REAR_HALF

SPUR_TEETH = tuple((c, r) for i in range(5) for c, r in ((77 + 7.6 * i, 121.0 + 0.55 * i), (80.8 + 7.6 * i, 123 + 0.6 * i)))
HAMMER = [*spline(((113, 126.4), (121, 128), (135, 127), (149, 120.6), (166, 108.6)), 1),
          *spline(((172, 124), (177, 180), (197, 232), (201, 250), (182, 276), (152, 263),
                   (143, 228), (139.4, 198), (134.2, 176), (129, 165), (121.5, 155.6), (113, 149.4), (103, 145.6), (90, 143),
                   (77, 140.4), (70, 137.2), (66.6, 132), (68.6, 126), (73, 122.8))), *SPUR_TEETH]
HAMMER_HALF = 3.8

TRIGGER = [*spline(((611, 308.5), (598, 309), (585, 312.4), (573, 320), (562, 331.4), (554, 344.6), (549.4, 359), (548, 373), (549.8, 387), (554, 400),
                    (561, 412), (575, 426), (587.6, 432.8), (596.6, 438.4)), 1),
           (598.8, 443), *spline(((593, 445.4), (577, 440.4), (561, 428.4), (548, 413.4), (537, 392), (532, 375), (529.6, 367),
                                  (523.4, 356.6), (514.4, 348.4), (503.6, 344), (492, 343), (481, 343.6)), 1),
           (479, 338), (483.5, 331), (492, 323.4), (502, 316.6), (514, 311.6), (524, 292), (606, 292), (611, 298)]
TRIGGER_HALF = 3.55

# the right lever, which the left one mirrors: (column, row, corner radius in mm)
LEVER = ((201, 234, 3), (216, 237.4, 3), (240, 234.2, 0), (240, 268, 0), (218, 273.6, 3), (199, 276, 3), (180, 275, 4), (163, 266, 4), (153.4, 250, 4),
         (156, 235.4, 4), (166, 227.6, 4), (178, 225.6, 4), (190, 228.4, 3))
# its ledge: (column, top row, foot row, how far out in mm)
PAD = ((212, 238, 272.4, 13.3), (224, 236, 270.4, 14.8), (236, 233.7, 267.6, 17.2), (242, 233, 266.2, 17.4), (297, 227.2, 252.4, 17.4),
       (303.4, 229.6, 250.6, 17.2), (306.6, 233.8, 246.6, 16.6))

# the slide stop, in the left side picture's columns and rows
STOP_HEAD, STOP_R = (314.8, 112.6), mm(5.85)
STOP_ARM = ((318, 114.5, 0), (352, 114.5, 0), (420, 118.6, 0), (447, 120, 0), (447, 137, 0), (380, 135.6, 0), (318, 133, 0))
STOP_PAD = ((446.6, 114.6, 0.3), (480, 114.6, 0.4), (483.4, 121, 1.2), (480.6, 130, 1.8), (473, 136.6, 1.6), (446.6, 137.2, 0.3))


def _hammer(bm):
    RELIEF.both(bm, [RELIEF.edge([(c, r, HAMMER_HALF, 0.5, 0.5) for c, r in HAMMER], 1)])


def _trigger(bm):
    points = [(c, r, TRIGGER_HALF, 0.55 if r > 436 else 0.8, 0.8 if r > 436 else 1.0) for c, r in TRIGGER]
    RELIEF.both(bm, [RELIEF.edge(points, 2)])


LEVER_OUT = REAR + 2.1


def _lever(side):
    return lambda bm: controls.side_slab(bm, outline(LEVER), side, mm(REAR - 0.15), mm(LEVER_OUT), mm(0.6), steps=1, segs=2)


def _pad(side):
    """The ledge for the thumb, which the lever sweeps out to."""
    def build(bm):
        rings = []
        for col, top, foot, out in PAD:
            c = min(0.8, (out - 12.75) / 2)
            ring = [(12.75, top), (out - c, top), (out, top + 4), (out, foot - 4), (out - c, foot), (12.75, foot)]
            rings.append([(side * mm(x), *P(col, r)) for x, r in ring])
        mesh.loft(bm, rings)
    return build


def _lever_pin(side):
    def build(bm):
        controls.dome(bm, frame.SAFETY_PIN, side, mm(LEVER_OUT - 0.8), mm(LEVER_OUT + 1.15), mm(2.1), mm(0.9), 12)
    return build


STOP_OUT, STOP_PAD_OUT = 13.0, 16.4


def _stop_head(bm):
    controls.dome(bm, left(*STOP_HEAD), 1, mm(11.65), mm(STOP_OUT + 0.1), STOP_R, mm(0.4), 22)


def _stop_arm(bm):
    controls.side_slab(bm, outline(STOP_ARM, left), 1, mm(SKIN + 0.12), mm(STOP_OUT - 0.3), mm(0.4), steps=1)


def _stop_pad(bm):
    controls.side_slab(bm, outline(STOP_PAD, left), 1, mm(11.9), mm(STOP_PAD_OUT), mm(0.6), steps=1)


def _pins(bm):
    controls.dome(bm, frame.SLIDE_STOP_PIN, -1, mm(SKIN - 1.25), mm(SKIN + 1.1), mm(1.95), mm(0.9), 12)
    for side in (1, -1):
        controls.dome(bm, frame.TRIGGER_PIN, side, mm(SKIN - 1.8), mm(SKIN - 0.35), mm(1.0), mm(0.3), 10)


def _rod(bm):
    """The recoil spring's guide, seen under the barrel when the slide is back."""
    mesh.lathe(bm, [(0.0, mm(1.6)), (mm(0.7), mm(2.35)), (mm(62), mm(2.35))], (0, frame.Y(1000), frame.SPRING_Z), (0, 1, 0), 10)


def _catch(bm):
    """The button on the left and its plate on the right; the magazine passes between them."""
    y, z = frame.MAG_BUTTON
    r = mm(3.6)
    mesh.lathe(bm, [(0.0, r), (mm(3.25), r), (mm(3.75), r - mm(0.5)), (mm(3.75), 0.0)], (mm(10.15), y, z), (1, 0, 0), 18)
    end = [P(*p) for p in receiver.CATCH_END]
    mesh.slab(bm, end, -mm(12.75), -mm(10.15), mm(0.15), steps=1)


def build():
    steel = shading.STEEL
    made("Hammer", _hammer, shading.HAMMER, 0.2, (0.0, *frame.HAMMER_PIN), angle=TURNED, segments=1)
    made("Trigger", _trigger, shading.HAMMER, 0.2, (0.0, *frame.TRIGGER_PIN), angle=TURNED, segments=1)
    for side, name in ((1, "SafetyLeft"), (-1, "SafetyRight")):
        made(name, fuse(_lever(side), _pad(side), _lever_pin(side)), shading.HAMMER, 0.2, (0.0, *frame.SAFETY_PIN), angle=TURNED, segments=1)
    made("SlideStop", fuse(_stop_head, _stop_arm, _stop_pad), steel, 0.2, (0.0, *frame.SLIDE_STOP_PIN), angle=TURNED, segments=1)
    made("Pins", _pins, shading.PINS, 0.2, angle=TURNED, segments=1)
    made("GuideRod", _rod, steel, 0.2, angle=TURNED, segments=1)
    made("MagazineCatch", _catch, steel, 0.2, frame.MAG_CATCH, angle=TURNED, segments=1)
