"""The long selector on the right and its thumb lever on the left, trigger, guard, and the housing
round the magazine catch."""
import math

from weapon_kit import mesh
from weapon_kit.ak import controls as ak
from weapon_kit.shapes import across, crease, side_slab

from . import frame, shading
from .frame import RECEIVER, made, mm, pts

X = RECEIVER + mm(1.3)  # the selector swings down over the pins
_REAR = [(380 + 11.6 * math.cos(math.radians(a)), 88.5 + 11.6 * math.sin(math.radians(a))) for a in range(85, 276, 19)]
PLATE = _REAR + [(400.4, 77.0, 1.5), (414, 64.6, 1.5), (495, 64.6, 0.6), (495, 73.6, 0.8), (490, 77.6, 0.6), (468, 81.8, 0), (440, 86.6, 0),
                 (400, 96.4, 0)]
RIM = [(381, 97.4, 0), (400, 93.8, 0), (438, 84.4, 0.7), (440, 86.4, 0.7), (400, 96.2, 0), (381, 99.8, 0)]
TOP_RIM = [(383, 77.2, 0), (400.8, 77.2, 1), (414.4, 64.8, 1), (478, 64.8, 0), (478, 67.2, 0), (415.4, 67.2, 1), (401.8, 79.6, 1), (383, 79.6, 0)]
BLOCK = [(478, 64.8, 0.4), (494.8, 64.8, 0.6), (494.8, 73.4, 0.8), (489.6, 77.2, 0.6), (478, 79.4, 0.3)]
SHELF = [(459, 81.6, 0.3), (489.4, 75.4, 0.3), (489.4, 78.2, 0.4), (478, 81.0, 0), (461, 84.0, 0.4)]

TRIGGER = [(402.4, 113, 0), (402.4, 122, 1), (404.6, 127.0, 3.5), (408.2, 137, 14), (411.2, 146, 6), (413.8, 150.6, 0.8), (417.6, 150.0, 0.9), (415.0, 142, 8),
           (412.8, 132, 14), (414.6, 122, 5), (417, 119, 1), (416.6, 113, 0)]
GUARD = [(395.6, 116, 0), (395.6, 146.8, 5.4), (406.6, 157.4, 5.4), (453, 157.4, 0)]
HOUSING = [(454.6, 117, 0), (478.4, 117, 0), (478.4, 141.6, 4), (473.6, 147.2, 3), (463.4, 149.4, 4), (459.4, 153.6, 5), (453.6, 176.6, 1.6),
           (445.0, 177.6, 0.8), (448.6, 156, 0)]
INSIDE = [(457.6, 112, 0), (484, 112, 0), (484, 182, 0), (446.8, 182, 0), (451.2, 157, 0)]
HALF = mm(7.6)
CATCH = [(464, 134, 2), (475.6, 134, 2), (476.4, 146, 1), (474.6, 153, 0), (474.4, 171.6, 0.6), (470.6, 172.0, 0.6), (470.0, 156, 1), (464, 152, 1)]


def _selector(bm):
    side_slab(bm, -1, pts(PLATE), X, X + mm(1.5), mm(0.3), segs=2)
    for part, high in ((RIM, 2.4), (TOP_RIM, 2.4), (BLOCK, 3.0)):
        side_slab(bm, -1, pts(part), X + mm(0.8), X + mm(high), mm(0.5), segs=2)
    side_slab(bm, -1, pts(SHELF), X + mm(1.0), X + mm(6.6), mm(0.6))


def _selector_cuts(bm):
    # the finger shelf's teeth
    for k in range(5):
        c, r = 464.6 + 5.0 * k, 82.0 - 1.02 * k
        side_slab(bm, -1, pts([(c, r - 3.4), (c + 2.0, r - 3.8), (c + 1.0, r - 0.9)]), X + mm(3.3), X + mm(9))


def _axle(bm):
    y, z = frame.SELECTOR
    mesh.lathe(bm, [(mm(1.4), mm(8.2)), (mm(2.7), mm(8.2)), (mm(3.1), mm(7.7)), (mm(3.1), mm(6.6)), (mm(2.7), mm(6.4)), (mm(2.7), mm(5.4)),
                    (mm(4.4), mm(5.2)), (mm(4.9), mm(4.6)), (mm(4.9), mm(2.9)), (mm(4.2), mm(2.6)), (mm(5.0), mm(2.2)), (mm(5.7), mm(1.2)), (mm(5.9), 0)],
               (-X, y, z), (-1, 0, 0), 26)


def _thumb(bm):
    """The lever on the left: a stud on the receiver's side and an arm over the grip, its end turned out."""
    y, z = frame.THUMB
    mesh.lathe(bm, [(-mm(0.6), mm(4.4)), (mm(1.0), mm(4.4)), (mm(1.5), mm(3.9)), (mm(1.5), 0)], (RECEIVER, y, z), (1, 0, 0), 18)
    arm = [(364.6, 109.6, 2.4), (365, 114, 0), (357.6, 131.4, 1), (355.4, 137.4, 2.6), (348.4, 135.4, 2.6), (350.2, 128.8, 0), (355.6, 110.6, 2.4)]
    side_slab(bm, 1, pts(arm), RECEIVER + mm(0.8), RECEIVER + mm(2.6), mm(0.5), segs=3)
    side_slab(bm, 1, pts([(357.4, 130.6, 1), (355.2, 137.0, 2), (348.8, 135.2, 2), (350.4, 128.8, 1)]), RECEIVER + mm(2.0), RECEIVER + mm(5.4), mm(0.9),
              steps=2)


def _trigger(bm):
    mesh.slab(bm, pts(TRIGGER), -mm(3.4), mm(3.4), mm(1.2), steps=2, segs=4)


def _guard(bm):
    ak.guard(bm, pts(GUARD), half=mm(6.4), thick=mm(1.8))
    mesh.slab(bm, pts(HOUSING), -HALF, HALF, mm(1.0), steps=1, segs=4)


def _guard_cuts(bm):
    mesh.prism(bm, [p[:2] for p in pts(INSIDE)], -HALF + mm(1.7), HALF - mm(1.7))


def _rivet(bm):
    for s in (1, -1):
        mesh.lathe(bm, [(-mm(0.4), mm(3.4)), (mm(1.4), mm(3.4)), (mm(1.8), mm(3.0)), (mm(1.8), mm(2.0)), (mm(1.2), mm(1.8)), (mm(1.2), 0)],
                   (s * HALF, *frame.CATCH), (s, 0, 0), 18)


def _catch(bm):
    mesh.slab(bm, pts(CATCH), -mm(4.4), mm(4.4), mm(0.6), steps=1)
    across(bm, frame.CATCH, mm(1.9), -mm(5.4), mm(5.4), 12)
    # the tooth that holds the magazine's back lug
    mesh.slab(bm, pts([(470, 136, 0), (477.6, 128.4, 0.6), (479.4, 121.6, 0.6), (476, 120.8, 0.6), (467.6, 134, 0)]), -mm(3.4), mm(3.4), mm(0.4), steps=1)


def build():
    steel = shading.STEEL
    at = (-RECEIVER, *frame.SELECTOR)
    lever = made("Selector", _selector, steel, 0.2, at, 179, sharp=38, segments=1, cut=_selector_cuts)
    crease(made("SelectorAxle", _axle, shading.CARRIER, 0.2, at, 179, segments=1, parent=lever), 35)
    crease(made("SelectorThumb", _thumb, steel, 0.2, (RECEIVER, *frame.THUMB), 179, segments=1), 35)
    crease(made("Trigger", _trigger, shading.CARRIER, 0.2, (0.0, *frame.TRIGGER), 179, segments=1), 50)
    made("TriggerGuard", _guard, steel, 0.25, angle=50, segments=1, cut=_guard_cuts)
    crease(made("CatchRivet", _rivet, shading.CARRIER, 0.2, angle=179, segments=1), 35)
    crease(made("MagCatch", _catch, steel, 0.2, (0.0, *frame.CATCH), 179, segments=1), 45)
