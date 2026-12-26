"""Hammer, trigger, slide stop, safety, takedown lever, magazine catch and pins."""
import math

import bpy

from weapon_kit import mesh
from weapon_kit.pistol import TURNED, attach, controls, fine_cut, fuse
from weapon_kit.pistol.curve import curve

from . import frame, shading
from .creases import crease
from .frame import FRAME_HALF, MM, RELIEF, P, Y, Z, made, mm, outline, right

F = FRAME_HALF

HAMMER_TOP = ((648.4, 57.2), (656, 57.0), (664, 56.4), (672, 55.4), (680, 53.8), (686, 52.2), (690.4, 51.4), (693.6, 52.6), (695.6, 55.6), (695.6, 60), (693.6, 65), (689.8, 70.6), (685, 77),
              (681, 84), (678, 92), (676, 100), (675.2, 109), (675, 118), (675, 128), (675.4, 138), (675.2, 148), (672.6, 154.6), (667.6, 157.9), (662, 157.8), (657.2, 154.8), (655, 149.6),
              (654.4, 143))
HAMMER_FRONT = ((652, 124), (651, 100), (646.6, 72))
HAMMER_HALF = 4.5

TRIGGER = ((453, 158), (447.4, 163.4), (448.6, 170), (450.8, 178), (452.2, 187), (452.8, 196), (452.2, 205), (450.4, 213.4), (447.4, 220.6), (443.8, 226.6), (440.4, 230.4), (440.2, 232.4),
           (442, 233.7), (445.6, 233.6), (450.6, 231.8), (456.4, 227.8), (462, 221.8), (466.4, 214.4), (469.6, 206), (471.2, 197), (471, 188), (469.8, 179.6), (468.4, 172), (470.4, 166), (473.4, 158))
TRIGGER_HALF = 3.9

# the slide stop, on the left: a plate from its pin back to the lug, and the thumb piece in steps
STOP_PLATE = ((462, 148.4, 1.2), (537.4, 148.4, 0.6), (537.4, 135.4, 0.4), (562.6, 135.4, 0.4), (562.6, 149, 0.6), (558, 163.2, 0.8), (462, 163.8, 2.4), (453.4, 160, 2.2), (453.4, 152, 2.2))
STOP_LUG = ((539, 135.8, 0.4), (562, 135.8, 0.4), (562, 143, 0), (539, 143, 0))
STOP_STEPS = ((486.4, 562.4, 148.8, 152.2, 17.4), (493.6, 560.4, 152.2, 155.6, 18.4), (500.6, 557.2, 155.6, 159.0, 19.3), (508, 553.2, 159.0, 162.6, 20.0))

LEVER = ((607, 47.6), (590, 47.8), (572, 47.9), (556, 48.0), (549, 50), (546.8, 55), (548.6, 62), (555, 68.4), (566, 73.4), (580, 78.8), (592, 83.4), (600, 86.2), (607, 87), (614, 85.8), (620, 82.4),
         (624.8, 76.4), (626.8, 68), (625.2, 59.6), (620.6, 52.8), (614, 48.8))
# the thumb piece: a leaf that stands out at its ribbed top and runs down to a point: (column, row, half width in mm)
TAB = ((547.6, 50.8, 19.2), (551.2, 47.4, 19.3), (557.6, 47.4, 19.4), (560.4, 53, 19.4), (563.6, 61.6, 19.4), (567, 70.4, 19.2), (570.6, 80, 18.4), (573.6, 89.6, 17.9), (575, 96.8, 17.2), (570.6, 94.6, 17.2),
       (562.8, 90, 17.6), (555, 84.4, 18.2), (549.4, 76.8, 18.6), (546.6, 68, 19.0), (546, 58.8, 19.2))
DOTS = (P(576.4, 87.2), P(586.0, 86.6))

# the takedown lever's thumb piece and arm, and the magazine catch's keeper, off the right side picture
TAKE_PAD = ((332, 122, 0.8), (340.6, 115.4, 1.2), (373, 115.4, 0.6), (373.6, 121, 0.6), (376.6, 127, 0.8), (375, 133.6, 0.8), (331.4, 133.6, 0.6))
TAKE_ARM = ((350, 131, 0.4), (376, 131, 0.4), (383, 122.6, 0.8), (386, 128, 0.8), (378.6, 141, 1.6), (378.6, 150, 2.6), (370, 154.6, 2.6), (361.6, 150, 2.6), (361.6, 142.6, 1.0))
KEEPER = ((234, 196.4, 1.4), (250, 198.0, 0.8), (253, 195.4, 1.6), (260, 194, 2.4), (266, 199, 2.4), (266, 206, 2.4), (260, 211, 2.4), (252, 209.6, 1.6), (249.4, 205, 0.8), (234, 202.6, 1.4))


def _hammer(bm):
    line = [P(*p) for p in curve(HAMMER_TOP, 0.16)] + [P(*p) for p in HAMMER_FRONT]
    mesh.slab(bm, line, -mm(HAMMER_HALF), mm(HAMMER_HALF), mm(0.5), steps=1)


def _trigger(bm):
    line = curve(TRIGGER, 0.18)
    # full round at the front, where the finger lies
    points = [(c, r, TRIGGER_HALF, 0.9, 1.5) for c, r in line]
    RELIEF.both(bm, [RELIEF.edge(points, 2)])


def _stop_plate(bm):
    controls.side_slab(bm, outline(STOP_PLATE), 1, mm(F - 0.9), mm(16.4), mm(0.3), steps=1, segs=3)


def _stop_lug(bm):
    controls.side_slab(bm, outline(STOP_LUG), 1, mm(12.0), mm(15.9), mm(0.2), steps=1)


def _stop_steps(bm):
    """The thumb piece: ledges that stand further out the lower they are."""
    ring = [(14.9, STOP_STEPS[0][2])]
    for _, _, r0, r1, x in STOP_STEPS:
        ring += [(x, r0), (x, r1 - 0.9), (x - 0.75, r1 - 0.45)]
    ring += [(ring[-2][0], STOP_STEPS[-1][3]), (14.9, STOP_STEPS[-1][3])]
    del ring[-3]

    def ends(row):
        for c0, c1, r0, r1, _ in STOP_STEPS:
            if row <= r1:
                return c0, c1
        return c0, c1
    mesh.loft(bm, [[(mm(x), Y(ends(r)[i]), Z(r)) for x, r in ring] for i in (0, 1)])


def _stop_pin(bm):
    controls.dome(bm, frame.STOP_PIN, 1, mm(F - 1.2), mm(17.0), mm(7.6 / MM), mm(0.5), 14)


def _lever(side):
    def build(bm):
        ring = [P(*p) for p in curve([*LEVER, LEVER[0]], 0.16)[:-1]]
        controls.side_slab(bm, ring, side, mm(13.1), mm(16.15), mm(0.35), steps=1)
    return build


def _tab(side):
    def build(bm):
        points = [(c, r, x, max(0.12, min(0.7, (97.4 - r) * 0.04)), 0.7) for c, r, x in TAB]
        RELIEF.one(bm, [RELIEF.edge(points, 2)], [((555, 60, 19.8), (560, 74, 19.2), (566, 85, 18.3))], side, 16.0)
    return build


def _safety_screws(bm):
    for side in (1, -1):
        mesh.lathe(bm, [(0.0, mm(3.7)), (mm(1.0), mm(3.7)), (mm(1.6), mm(2.7)), (mm(1.95), 0.0)], (side * mm(15.5), *frame.SAFETY_PIN), (side, 0, 0), 14)


def _screw_slots(bm):
    y, z = frame.SAFETY_PIN
    a = math.radians(14)
    u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    ring = [(y + mm(p * u[0] + q * v[0]), z + mm(p * u[1] + q * v[1])) for p, q in ((-6, -0.5), (6, -0.5), (6, 0.5), (-6, 0.5))]
    for side in (1, -1):
        mesh.prism(bm, ring, *sorted((side * mm(14.0), side * mm(20))))


def _pad(bm):
    controls.side_slab(bm, outline([(*right(c, r), k) for c, r, k in TAKE_PAD]), -1, mm(F - 0.8), mm(18.6), mm(0.4), steps=1)


def _arm(bm):
    controls.side_slab(bm, outline([(*right(c, r), k) for c, r, k in TAKE_ARM]), -1, mm(F - 0.8), mm(16.0), mm(0.25), steps=1)


def _pad_grooves(bm):
    for r in (121.6, 124.8, 128, 131.2):
        z = Z(right(0, r)[1])
        mesh.extrude_y(bm, [(-mm(17.9), z), (-mm(19), z + mm(0.42)), (-mm(19), z - mm(0.42))], Y(355), Y(415))


def _takedown_button(bm):
    controls.dome(bm, frame.TAKEDOWN, 1, mm(F - 1.2), mm(17.2), mm(9.8 / MM), mm(1.5), 18)


def _mag_button(bm):
    controls.dome(bm, frame.MAG_BUTTON, 1, mm(9.5), mm(17.4), mm(8.2 / MM), mm(1.3), 16)


def _keeper(bm):
    controls.side_slab(bm, outline([(*right(c, r), k) for c, r, k in KEEPER]), -1, mm(12.4), mm(16.1), mm(0.3), steps=1, segs=2)


def _keeper_screw(bm):
    controls.slotted_screw(bm, P(*right(257.4, 202.6)), -1, mm(15.4), mm(17.2), mm(1.75), 0.0, mm(0.75), 5)


def _pins(bm):
    controls.dome(bm, P(*right(283.5, 135.2)), -1, mm(F - 1.2), mm(F + 1.15), mm(1.5), mm(0.4), 10)


def build():
    steel = shading.STEEL
    made("Hammer", _hammer, steel, 0.2, (0.0, *frame.HAMMER_PIN), angle=TURNED, segments=1)
    made("Trigger", _trigger, steel, 0.2, (0.0, *P(464, 160)), angle=TURNED, segments=1)
    stop = made("SlideStop", fuse(_stop_plate, _stop_lug, _stop_steps, _stop_pin), steel, 0.2, (0.0, *frame.STOP_PIN), angle=TURNED, segments=1)
    crease(stop, 25)
    slide = _slide()
    safety = made("Safety", lambda bm: [f(s)(bm) for s in (1, -1) for f in (_lever, _tab)], steel, 0.2, (0.0, *frame.SAFETY_PIN), angle=TURNED, segments=1)
    attach(safety, slide)
    screws = made("SafetyScrews", _safety_screws, shading.STUDS, 0.2, (0.0, *frame.SAFETY_PIN), angle=TURNED, segments=1)
    fine_cut(screws, _screw_slots)
    attach(screws, safety)
    take = made("TakedownLever", fuse(_arm, _pad), steel, 0.2, (0.0, *frame.TAKEDOWN), angle=TURNED, segments=1)
    fine_cut(take, _pad_grooves)
    made("TakedownButton", _takedown_button, shading.STUDS, 0.2, (0.0, *frame.TAKEDOWN), angle=TURNED, segments=1)
    made("MagazineCatch", _mag_button, shading.STUDS, 0.2, frame.MAG_CATCH, angle=TURNED, segments=1)
    made("Pins", lambda bm: [f(bm) for f in (_keeper, _keeper_screw, _pins)], steel, 0.2, angle=TURNED, segments=1)


def _slide():
    return bpy.data.objects[frame.PREFIX + "_Slide"]
