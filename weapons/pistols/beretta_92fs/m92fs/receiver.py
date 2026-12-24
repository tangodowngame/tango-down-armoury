import math

from weapon_kit import mesh
from weapon_kit.pistol import controls, fine_cut, fuse, grip, magazine

from . import frame, shading
from .frame import COLUMN, P, Y, Z, made, mm, outline

TOP = 290.8
# the frame under the slide: (column, floor row, half width in mm, how far the floor's rounding
# reaches in and up in mm)
BODY = ((1772, 389, 12.4, 9.4, 3.6), (1766, 402, 12.9, 10.0, 4.8), (1757, 408, 13.0, 10.0, 5.2), (1380, 408, 13.0, 10.0, 5.2),
        (1330, 411, 13.0, 9.5, 5.0), (1290, 417, 13.0, 8.6, 4.2), (1250, 430, 13.0, 7.4, 2.8),
        (1212, 440, 13.0, 6.3, 1.0), (181, 440, 13.0, 1.0, 0.8))
GUARD = ((1222, 398, 0), (1216, 430, 0), (1196, 466, 6), (1168, 507, 10), (1148, 548, 2), (1139, 556, 0.8),
         (1139, 672, 1.5), (1128, 684, 1.2), (1100, 692, 5), (1050, 708, 10), (1000, 723, 20),
         (950, 734, 30), (900, 739, 40), (850, 738, 30), (800, 732, 20), (750, 721, 15), (700, 711, 8),
         (670, 716, 8), (640, 731, 8), (600, 780, 0), (575, 780, 0), (575, 398, 0), (786, 398, 0),
         (778, 446, 0.5), (750, 451, 6), (706, 474, 8), (678, 505, 8), (660, 548, 10), (656, 590, 10),
         (664, 628, 9), (682, 655, 8), (712, 677, 9), (752, 694, 12), (800, 704, 20), (875, 711, 40),
         (950, 706, 20), (1000, 695, 12), (1050, 674, 9), (1085, 640, 8), (1105, 596, 9), (1108, 556, 9),
         (1100, 520, 8), (1078, 486, 8), (1044, 457, 8), (1000, 446, 3), (990, 398, 0))
GUARD_HALF = mm(6.6)
# the handle and the tang above it: (row, front column, back column, half width, front and back
# corner radii in mm)
HANDLE = (
    (294, 690, 126, 8.3, 2, 4), (301, 690, 123, 8.8, 2, 5), (327, 690, 101, 9.6, 2, 7),
    (344, 690, 76, 10.1, 2, 8), (353, 690, 21, 10.4, 2, 9),
    (364, 690, 9, 10.5, 2, 9.2), (378, 690, 4, 10.9, 2, 9.3), (392, 690, 9, 11.7, 2, 9.2),
    (402, 690, 22, 12.0, 2, 9), (406, 690, 72, 12.1, 3, 8.5), (418, 690, 110, 12.2, 4, 8.5),
    (445, 684, 150, 12.2, 6, 8.5), (462, 678, 165, 12.2, 6.5, 8.5), (480, 672, 176, 12.2, 7, 8.5), (520, 664, 188, 12.2, 7, 8.5),
    (550, 655, 190, 12.2, 7, 8.5), (590, 654, 181, 12.2, 7, 8.5), (630, 654, 167, 12.2, 7, 8.5),
    (715, 648, 133, 12.2, 7, 8.5), (750, 620, 119, 12.2, 7, 8.5),
    (800, 595, 99, 12.2, 7, 8.5), (1000, 541, 21, 12.2, 7, 8.5),
    (1050, 528, 8, 12.2, 7, 8.5), (1100, 520, 2, 12.2, 7, 8.5), (1150, 517, 3, 12.2, 7, 8.5),
    (1200, 520, 12, 12.2, 7, 8.5), (1218, 519, 18, 12.2, 7, 8.5), (1229, 514, 34, 12.2, 7, 8.5))
EARS = ((160, 211, 0.8), (178, 211, 0), (190, 300, 0), (135, 300, 0), (143, 250, 6))
EARS_HALF = mm(8.2)
HAMMER_SLOT = ((70, 190), (330, 190), (330, 322), (60, 322))
HAMMER_SLOT_HALF = mm(4.4)
WELL_HALF = mm(11.1)
TUBE_ROOM = (1180, 1800)
TUBE_ROOM_HALF, TUBE_ROOM_ROW = mm(9.1), 387.0
BARREL_ROOM = (790, 1185, 330)
BAR_POCKET = ((690, 280, 0), (762, 280, 0), (762, 325, 1), (744, 366, 2), (722, 374, 0), (670, 374, 0),
              (690, 312, 0))
GUARD_RIBS = tuple(561 + 9.6 * i for i in range(12))


def _section(col, floor, half, reach, rise, steps=5):
    half, reach, rise = mm(half), mm(reach), mm(rise)
    right = [(half, Z(TOP)), (half, Z(floor) + rise)]
    for i in range(1, steps + 1):
        a = math.pi / 2 * i / steps
        right.append((half - reach * (1 - math.cos(a)), Z(floor) + rise * (1 - math.sin(a))))
    return [(x, Y(col), z) for x, z in right + [(-x, z) for x, z in reversed(right)]]


def _body(bm):
    mesh.loft(bm, [_section(*s) for s in BODY])


def _handle(bm):
    grip.handle(bm, [(Z(r), Y(f), Y(b), mm(h), mm(rf), mm(rb)) for r, f, b, h, rf, rb in HANDLE], corner=4)


def _guard(bm):
    mesh.slab(bm, outline(GUARD), -GUARD_HALF, GUARD_HALF, mm(1.2), steps=1, segs=3)


def _ears(bm):
    mesh.slab(bm, outline(EARS), -EARS_HALF, EARS_HALF, mm(0.6), steps=1)


def _boss(bm):
    """The round swell the magazine catch sits in."""
    controls.across(bm, frame.MAG_BUTTON, mm(5.95), -mm(13.0), mm(13.0), 20)


def _well(bm):
    magazine.well(bm, COLUMN, Z(1260), Z(240), WELL_HALF, mm(0.35), mm(5.6), mm(2.4))


def _tube_room(bm):
    c0, c1 = TUBE_ROOM
    cz = Z(TUBE_ROOM_ROW) + TUBE_ROOM_HALF
    pts = [(TUBE_ROOM_HALF * math.cos(a), cz + TUBE_ROOM_HALF * math.sin(a))
           for a in (-math.pi * k / 12 for k in range(13))]
    mesh.extrude_y(bm, [(TUBE_ROOM_HALF, Z(270))] + pts + [(-TUBE_ROOM_HALF, Z(270))], Y(c1), Y(c0))


def _barrel_room(bm):
    c0, c1, row = BARREL_ROOM
    mesh.box(bm, (-mm(8.4), Y(c1), Z(row)), (mm(8.4), Y(c0), Z(270)))


def _cuts(bm):
    mesh.prism(bm, [P(*p) for p in HAMMER_SLOT], -HAMMER_SLOT_HALF, HAMMER_SLOT_HALF)
    mesh.prism(bm, [p[:2] for p in outline(BAR_POCKET)], -mm(14), -frame.FRAME_HALF + mm(1.6))


def _ribs(bm):
    """The hooked front of the trigger guard, grooved for the other hand's finger."""
    y = Y(1139)
    for row in GUARD_RIBS:
        z = Z(row)
        mesh.prism(bm, [(y - mm(0.3), z + mm(0.5)), (y - mm(0.3), z - mm(0.5)), (y + mm(0.45), z)],
                   -mm(8), mm(8))


def _lanyard(bm):
    controls.loop(bm, P(78, 1230), mm(5.2), mm(2.1), mm(1.7), segs=12)


def build():
    body = made("Frame", fuse(_body, _handle, _guard, _ears, _boss), shading.FRAME, 0.4, segments=1, merge=mm(0.06),
                first=(_well, _tube_room, _barrel_room), cut=_cuts)
    fine_cut(body, _ribs)
    made("LanyardLoop", _lanyard, shading.STEEL, 0.2, segments=1)
