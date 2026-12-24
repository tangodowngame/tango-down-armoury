"""Hammer, trigger, safety, slide release, takedown lever and magazine catch."""
import bpy

from weapon_kit import mesh
from weapon_kit.pistol import TURNED, attach, controls, fuse

from . import frame, shading
from .frame import P, left, left_outline, made, mm, outline

HAMMER = ((140, 92, 1), (146, 72, 2), (160, 61, 2), (178, 58, 3), (196, 63, 3), (212, 72, 3), (228, 77, 4),
          (245, 74, 4), (262, 66, 2), (274, 67, 0.6), (243, 118, 5), (212, 158, 5), (187, 199, 3),
          (226, 246, 2), (226, 284, 2), (184, 284, 2), (176, 252, 2), (158, 207, 0.6), (166, 185, 2),
          (143, 112, 6))
HAMMER_HALF = mm(3.9)
RING = (176, 95)
RING_R = mm(2.25)

TRIGGER = ((820, 390, 1), (880, 390, 1), (884, 446, 3), (870, 478, 8), (866, 512, 8), (870, 550, 10),
           (884, 588, 12), (907, 622, 12), (934, 641, 8), (956, 651, 1.2), (963, 664, 0.6),
           (960, 676, 0.6), (944, 675, 3), (915, 663, 10), (884, 639, 12), (852, 602, 12), (834, 572, 8),
           (827, 550, 1), (812, 541, 1), (806, 528, 1), (808, 498, 2), (812, 478, 1), (798, 466, 1),
           (781, 444, 1))
TRIGGER_HALF = mm(3.3)

# the lever as the right side picture has it, set to safe
LEVER = ((321, 126, 0), (327, 103, 0), (347, 94, 0), (367, 103, 0), (374, 126, 0), (389, 156, 2),
         (383, 180, 3), (401, 218, 6), (404, 248, 3), (394, 270, 2.5), (378, 278, 2.5), (358, 272, 2.5),
         (344, 256, 4), (318, 206, 8), (296, 172, 2), (292, 152, 1.5))
RIB = ((330, 160, 0), (350, 150, 0), (366, 172, 0), (396, 246, 0), (384, 266, 0), (366, 262, 0),
       (336, 200, 0))
LEVER_X = (mm(12.8), mm(15.2))
RIB_X = mm(18.6)
FIRE_TURN = -73.0

SLIDE_STOP = ((558, 163, 1), (561, 150, 2), (574, 142, 2), (638, 141, 1), (646, 133, 1), (735, 132, 0.6),
              (738, 141, 0.4), (738, 150, 0.4), (684, 150, 1), (668, 160, 1.5), (584, 160, 2),
              (568, 178, 0.8))
PAD = ((682, 141, 0.4), (738, 141, 0.4), (738, 150, 0.4), (682, 150, 0.4))

TAKEDOWN = ((439, 180, 0.6), (439, 156, 2.5), (452, 142, 2.5), (498, 142, 0.6), (498, 157, 0.6),
            (493, 164, 1), (492, 178, 2.5), (480, 191, 2.5), (466, 196, 1), (458, 194, 0.6),
            (450, 186, 1))
TAKEDOWN_ARM = ((494, 142.5, 0.4), (536, 142.5, 1), (536, 155, 1), (494, 155, 0.4))
DETENT = (448, 198)

TRIGGER_BAR = ((888, 311, 3), (912, 320, 3), (922, 346, 3.5), (912, 380, 3), (888, 391, 2), (812, 393, 3),
               (780, 422, 4), (748, 437, 3), (655, 440, 0), (672, 374, 0), (722, 371, 3), (746, 357, 3),
               (756, 328, 3), (778, 316, 2))


def _hammer(bm):
    mesh.slab(bm, outline(HAMMER), -HAMMER_HALF, HAMMER_HALF, mm(0.5), steps=1)


def _hammer_ring(bm):
    controls.across(bm, P(*RING), RING_R, -mm(6), mm(6), 20)


def _trigger(bm):
    mesh.slab(bm, outline(TRIGGER), -TRIGGER_HALF, TRIGGER_HALF, mm(1.0), steps=1, segs=2)


def _safety(bm):
    pin = (0.0, *frame.SAFETY_PIN)
    with mesh.transformed(bm, mesh.about(pin, (1, 0, 0), FIRE_TURN)):
        for side in (1, -1):
            controls.side_slab(bm, outline(LEVER), side, *LEVER_X, mm(0.6), steps=1, segs=1)
            controls.side_slab(bm, outline(RIB), side, LEVER_X[1] - mm(1.2), RIB_X, mm(1.2), steps=1, segs=1)
            controls.dome(bm, frame.SAFETY_PIN, side, mm(7), LEVER_X[1] + mm(1.1), mm(4.4), mm(0.5), 14)


def _slide_stop(bm):
    controls.side_slab(bm, left_outline(SLIDE_STOP), 1, mm(14.0), mm(15.9), mm(0.4), steps=1)


def _slide_stop_pad(bm):
    controls.side_slab(bm, left_outline(PAD), 1, mm(14.0), mm(18.2), mm(0.4), steps=1, segs=1)


def _slide_stop_pin(bm):
    controls.across(bm, frame.SLIDE_STOP_PIN, mm(1.9), mm(12), mm(14.6), 12)


def _takedown(bm):
    controls.side_slab(bm, left_outline(TAKEDOWN), 1, mm(12.6), mm(15.0), mm(0.5), steps=1)
    controls.side_slab(bm, left_outline(TAKEDOWN_ARM), 1, mm(13.2), mm(16.8), mm(0.6), steps=1, segs=1)
    controls.dome(bm, frame.TAKEDOWN_PIN, -1, mm(12), mm(14.4), mm(3.95), mm(0.7), 16)


def _pins(bm):
    controls.across(bm, frame.TRIGGER_PIN, mm(1.4), -mm(14.15), mm(14.2), 10)
    controls.dome(bm, P(*left(*DETENT)), 1, mm(12), mm(15.2), mm(1.95), mm(0.9), 12)
    button = [(1108, 381, 2.5), (1152, 381, 2.5), (1177, 404, 2.5), (1152, 427, 2.5), (1108, 427, 2.5),
              (1085, 404, 2.5)]
    controls.side_slab(bm, outline(button), -1, mm(12), mm(14.2), mm(0.5), steps=1, segs=1)


def _trigger_bar(bm):
    controls.side_slab(bm, outline(TRIGGER_BAR), -1, mm(11.6), mm(14.4), mm(0.4), steps=1, segs=1)


def _catch(bm):
    """The button on the left and its plain end on the right; the magazine passes between them."""
    y, z = frame.MAG_BUTTON
    r, x = mm(4.6), mm(12.2)
    mesh.lathe(bm, [(0.0, r), (mm(2.2), r), (mm(2.7), r - mm(0.5)), (mm(2.7), 0.0)], (-x, y, z), (-1, 0, 0), 16)
    mesh.lathe(bm, [(0.0, r), (mm(2.1), r), (mm(2.6), r - mm(0.4)), (mm(2.6), mm(3.8)), (mm(2.0), mm(3.6)),
                    (mm(2.0), mm(3.2)), (mm(4.4), mm(3.0)), (mm(4.8), mm(2.6)), (mm(4.8), mm(1.4)),
                    (mm(4.1), mm(1.2)), (mm(4.1), 0.0)], (x, y, z), (1, 0, 0), 16)


def build():
    steel = shading.STEEL
    made("Hammer", _hammer, steel, 0.25, (0.0, *frame.HAMMER_PIN), segments=1, sharp=40, cut=_hammer_ring)
    made("Trigger", _trigger, steel, 0.2, (0.0, *frame.TRIGGER_PIN), angle=TURNED, segments=1)
    safety = made("Safety", _safety, steel, 0.2, (0.0, *frame.SAFETY_PIN), angle=TURNED, segments=1)
    attach(safety, bpy.data.objects[frame.PREFIX + "_Slide"])
    made("SlideRelease", fuse(_slide_stop, _slide_stop_pad, _slide_stop_pin), steel, 0.2, (frame.FRAME_HALF, *frame.SLIDE_STOP_PIN), angle=TURNED, segments=1)
    made("TakedownLever", _takedown, steel, 0.2, (0.0, *frame.TAKEDOWN_PIN), angle=TURNED, segments=1)
    made("TriggerBar", _trigger_bar, steel, 0.2, angle=TURNED, segments=1)
    made("Pins", _pins, steel, 0.2, angle=TURNED, segments=1)
    made("MagazineCatch", _catch, steel, 0.2, frame.MAG_CATCH, angle=TURNED, segments=1)
