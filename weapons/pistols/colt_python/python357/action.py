"""Hammer, trigger, thumb latch and rear sight."""
import math

from weapon_kit import mesh
from weapon_kit.pistol import TURNED, fine_cut, fuse
from weapon_kit.pistol.curve import curve
from weapon_kit.revolver import polish

from . import frame, shading
from .frame import RELIEF, P, Y, Z, made, mm

HAMMER_HALF, HUMP = 3.4, 59.0  # half width, and the round of its back about the pin in columns
HAMMER_TOP = ((458.4, 38.6), (462.8, 38.7), (465.4, 41.8), (468.2, 46.0), (471.4, 49.4), (475.4, 51.5), (480, 52.0), (485, 51.0), (489, 48.8))
HAMMER_UNDER = ((492.6, 55.6), (487.6, 60.4), (483.6, 65.4), (480.8, 70.6), (479.0, 75.6), (478.7, 79.6), (479.8, 82.1))
HAMMER_INSIDE = ((498, 150), (478, 157), (467, 150), (464.6, 120), (461, 84), (458.8, 60))
# the spur as slices from the neck out to its tip: upper and lower edge, and half width
SPUR = (((482.6, 52.4), (482.4, 66), 3.0), ((488, 49.8), (488.2, 59.6), 3.3), ((494, 45.7), (494.4, 54.2), 3.7), ((500, 41.0), (500.8, 49.7), 4.3), ((506, 36.6), (507.6, 46.2), 4.9),
        ((513, 32.7), (514.8, 43.1), 5.3), ((520, 30.7), (521.6, 40.5), 5.5), ((527, 30.0), (528, 38.7), 5.4), ((533, 30.7), (533.6, 37.3), 4.9), ((537, 32.2), (537.2, 36.2), 3.9), ((539.4, 33.7), (539.4, 35.2), 2.2))

TRIGGER = ((374, 179), (374.0, 186.4), (374.8, 192), (377, 199.4), (380.8, 206), (385.6, 212), (390.4, 218.4), (393.8, 225.4), (395.4, 232.6), (394.6, 239.8), (391.2, 246.4), (385.6, 252), (378.4, 256.6), (370.6, 259.8), (365.2, 261.4),
           (364.2, 262.6), (365.4, 263.7), (371, 263.8), (379, 262.4), (387.2, 259), (394.8, 254), (401.2, 247.2), (405.8, 239), (408.4, 230), (409.0, 220.8), (407.8, 212.6), (407.0, 206.8), (409.4, 203.4), (415, 200.8), (420.6, 196.4),
           (425, 191.4), (428, 186), (428.4, 179))
TRIGGER_UP = ((418, 170), (404, 163.6), (396, 162.6), (388, 164.2), (380, 171))
TRIGGER_HALF = 3.85

LATCH_X, LATCH_ROW = 8.3, 93.5
LATCH = ((427.4, 6.6), (431.2, 5.3), (437, 4.3), (450, 4.1), (454.6, 4.4), (456.8, 5.0), (461, 5.15), (465.6, 4.8), (469.6, 3.4), (471.7, 1.6), (472.2, 0.0))

SIGHT_BODY = ((431.4, 30.6, 0.3), (431.4, 17.6, 0.2), (433.0, 14.6, 0.4), (434.8, 12.6, 0.4), (435.2, 6.8, 0.35), (447.2, 6.8, 0.35), (447.2, 30.6, 0.3))
SIGHT_TANG = ((394, 25), (394, 22.0), (396.6, 20.4), (400, 19.4), (410, 18.7), (432, 17.8), (434, 25))
SIGHT_HALF, TANG_HALF, NOTCH_HALF, NOTCH_ROW = 7.2, 4.4, 1.65, 14.0


def _hammer_body(bm):
    hump = [(477 + HUMP * math.sin(math.radians(a)), 141 - HUMP * math.cos(math.radians(a))) for a in (6, 15, 24, 33, 42, 51, 60, 88)]
    line = [*curve(HAMMER_TOP, 0.25, 0.2), *curve(HAMMER_UNDER, 0.25, 0.2), *hump, *HAMMER_INSIDE]
    mesh.slab(bm, [P(*p) for p in line], -mm(HAMMER_HALF), mm(HAMMER_HALF), mm(0.35), steps=1)


def _spur(bm):
    rings = []
    for (c0, r0), (c1, r1), half in SPUR:
        ring = []
        for x, t in ((1, 0.80), (1, 0.32), (0.90, 0.07), (0.55, 0.0), (-0.55, 0.0), (-0.90, 0.07), (-1, 0.32), (-1, 0.80), (-0.80, 0.96), (-0.4, 1.0), (0.4, 1.0), (0.80, 0.96)):
            ring.append((mm(half * x), *P(c0 + (c1 - c0) * t, r0 + (r1 - r0) * t)))
        rings.append(ring)
    mesh.loft(bm, rings)


def _trigger(bm):
    def reach(c, r):
        """The tip is too thin for the rounding of the rest."""
        return 0.75 if r < 244 else 0.25 + 0.5 * min(1.0, max(0.0, (c - 366) / 28))
    line = [*curve(TRIGGER, 0.36, 0.25), *TRIGGER_UP]
    RELIEF.both(bm, [RELIEF.edge([(c, r, TRIGGER_HALF, reach(c, r), 1.5) for c, r in line], 2)])


def _latch(bm):
    y0 = Y(LATCH[0][0])
    mesh.lathe(bm, [(Y(c) - y0, mm(r)) for c, r in LATCH], (mm(LATCH_X), y0, Z(LATCH_ROW)), (0, 1, 0), 20)


def _latch_foot(bm):
    """The half that would lie inside the frame."""
    mesh.box(bm, (-mm(5), Y(400), Z(140)), (mm(frame.FRAME_HALF - 0.6), Y(480), Z(40)))


def _sight_body(bm):
    mesh.slab(bm, frame_points(SIGHT_BODY), -mm(SIGHT_HALF), mm(SIGHT_HALF), mm(0.3), steps=1)


def frame_points(pts):
    return [(*P(c, r), mm(k)) for c, r, k in pts]


def _sight_tang(bm):
    mesh.slab(bm, [P(*p) for p in SIGHT_TANG], -mm(TANG_HALF), mm(TANG_HALF), mm(0.3), steps=1)


def _notch(bm):
    mesh.box(bm, (-mm(NOTCH_HALF), Y(425), Z(NOTCH_ROW)), (mm(NOTCH_HALF), Y(455), Z(0)))


def build():
    hammer = made("Hammer", fuse(_hammer_body, _spur), shading.HAMMER, 0.2, (0.0, *frame.HAMMER_PIN), angle=TURNED, segments=1)
    polish(hammer, 36)
    made("Trigger", _trigger, shading.BLUE, 0.2, (0.0, *frame.TRIGGER_PIN), angle=TURNED, segments=1)
    latch = made("ThumbLatch", _latch, shading.BLUE, 0.2, (mm(LATCH_X), Y(450), Z(LATCH_ROW)), angle=TURNED, segments=1)
    fine_cut(latch, _latch_foot)
    polish(latch, 40)
    sight = made("RearSight", fuse(_sight_body, _sight_tang), shading.SIGHT, 0.2, (0.0, *P(439, 22)), angle=TURNED, segments=1)
    fine_cut(sight, _notch)
    polish(sight, 30)
