"""The frame, with its trigger guard and handle, the mainspring housing, lanyard loop and plunger
tube."""
import math

import bmesh

from weapon_kit import mesh
from weapon_kit.pistol import TURNED, controls, fine_cut, fuse, magazine

from . import frame, shading
from .frame import COLUMN, P, Y, Z, curve, made, mm, outline, px

HALF = frame.FRAME_HALF
# the scallops behind the trigger leave the flat side at a crease
CREASE = 44
# the frame under the slide: (column, floor row, half width in mm, how far the floor's rounding
# reaches in and up in mm, its crease in degrees)
# half a hundredth narrower than the handle, so that the two flats do not lie in one plane
BODY = ((1604, 385, 9.1, 9.1, 7.6, 0), (1600, 389, 9.35, 9.35, 7.9, 0),
        (1585, 396.5, 9.54, 9.54, 8.4, 8), (1240, 395.5, 9.54, 9.54, 8.4, 8), (1205, 398, 9.54, 9.0, 8.1, 10),
        (1180, 401, 9.54, 8.0, 7.7, 14), (1160, 405, 9.54, 6.8, 7.1, 18), (1138, 410, 9.54, 5.4, 6.2, 34),
        (1116, 412, 9.54, 4.3, 5.4, CREASE), (866, 412, 9.54, 4.3, 5.3, CREASE), (800, 412, 9.54, 4.3, 5.0, CREASE),
        (780, 412, 9.54, 4.3, 3.9, CREASE), (760, 412, 9.54, 4.3, 2.4, CREASE), (740, 412, 9.54, 4.0, 0.6, CREASE))
OUTER = ((1232, 394), (1185, 403), (1150, 428), (1130, 478), (1124, 550), (1094, 609), (1050, 641), (1004, 653))
BEHIND = ((790, 653), (762, 656.5), (738, 663), (716, 673), (698, 686))
INNER = ((863, 414.5), (818, 431), (796, 510), (822, 594), (870, 620.5), (978, 624.5), (1032, 613), (1078, 580),
         (1101, 526), (1091, 474), (1055, 432), (1008, 415.5), (984, 413.8))
GUARD = curve(OUTER, 3) + curve(BEHIND, 1) + \
    ((670, 716, 0), (631, 700, 0), (633, 347, 0), (871, 345, 0)) + curve(INNER, 3) + \
    ((979, 345, 0), (1229, 345, 0))
GUARD_HALF = mm(5.1)
# the handle, from the top: (row, front column, column where the flat side ends in front, how far
# the front comes in in mm, its crease in degrees, back column, back corner radius in mm)
HANDLE = (
    (254.6, 845, 844, 0.2, 0, 250, 0.2), (290, 845, 844, 0.2, 0, 243, 0.3),
    (302, 845, 844, 0.2, 0, 226, 0.3), (318, 845, 844, 0.2, 0, 180, 0.3),
    (325, 845, 844, 0.2, 0, 150, 0.4), (355, 845, 844, 0.2, 0, 112, 1.2),
    (363, 845, 835, 0.8, 0, 107, 2.8), (366, 800, 792, 5.0, CREASE, 105, 4.0), (375, 800, 776, 5.0, CREASE, 101, 6.8),
    (390, 800, 760, 5.0, CREASE, 98, 9.2), (400, 800, 750, 5.0, CREASE, 110, 9.2),
    (425, 800, 737, 5.0, CREASE, 194, 5.2),
    (433, 800, 733, 5.0, CREASE, 223, 2.9), (445, 800, 730, 5.0, CREASE, 238, 2.1),
    (465, 800, 727, 5.0, CREASE, 249, 2.2),
    (490, 800, 732, 5.0, CREASE, 257, 2.5), (520, 800, 751, 5.0, CREASE, 261, 3.0),
    (550, 800, 762, 5.0, CREASE, 262, 3.2), (580, 800, 760, 5.0, CREASE, 255, 3.6),
    (600, 800, 743, 5.2, CREASE, 250, 3.6), (620, 798, 702, 6.0, CREASE, 243, 3.5), (640, 790, 674, 6.8, 36, 236, 3.3),
    (655, 762, 654, 7.2, 28, 231, 3.2), (663, 737, 645, 7.4, 22, 228, 3.1), (673, 716, 634, 7.6, 14, 225, 3.0),
    (690, 693, 616, 7.7, 12, 220, 2.9), (716, 674, 599, 7.8, 10, 213, 2.7), (750, 657, 582, 7.9, 10, 201, 2.4),
    (798, 640, 565, 7.9, 10, 180, 2.2), (1000, 577, 502, 7.9, 10, 85, 2.2), (1100, 546, 471, 7.9, 10, 50, 2.2),
    (1140, 534, 459, 7.9, 10, 43, 2.2))
HEEL = (508, 433, 7.9, 10, 40, 2.2)
HEEL_SLOPE = 0.1135

RAILS = (262, 1190, 237, mm(8.1))
WELL_HALF = mm(7.3)
HAMMER_SLOT = ((90, 230), (334, 230), (334, 352), (90, 352))
HAMMER_SLOT_HALF = mm(4.75)
TRIGGER_SLOT = ((736, 414), (880, 414), (880, 615), (736, 615))
TRIGGER_SLOT_HALF = mm(3.65)
SPRING_ROOM = (1112, 1660, mm(8.65))
BARREL_ROOM = (798, 1195, 300, mm(7.7))
# the catch's right end: a plate shaped like a figure of eight
CATCH_END = curve(((745, 545), (736, 532), (720, 524), (702, 525), (690, 529), (672, 522), (654, 521),
                   (640, 531), (635, 547), (640, 562), (652, 571), (668, 574), (679, 578), (688, 589),
                   (703, 596), (722, 595), (738, 584), (746, 566), (745, 545)), 2)[:-1]

HOUSING = curve(((194, 737), (172, 762), (145, 800), (120, 842), (97, 882), (75, 922), (54, 962), (35, 1002),
                 (17, 1042), (6, 1080), (2, 1112), (4, 1142), (10, 1163), (21, 1176)), 1) + \
    ((150, 1193.5, 0), (170, 1180, 0), (260, 737, 0))
HOUSING_HALF = mm(7.7)
TUBE = (398, 706, 284, mm(1.6))


def _section(col, floor, half, reach, rise, crisp, steps=5):
    half, foot = mm(half), Z(floor) + mm(rise)
    reach = min(mm(reach), half - mm(0.8))
    right = [(half, Z(frame.FRAME_TOP))]
    right += [(half - in_, foot - along) for along, in_ in frame.eased(mm(rise), reach, crisp, steps)]
    return [(x, Y(col), z) for x, z in right + [(-x, z) for x, z in reversed(right)]]


def _body(bm):
    mesh.loft(bm, [_section(*s) for s in BODY])


def _ring(front, flat, reach, crisp, back, r_back, height, steps=5, corner=3):
    side = []
    for k in range(corner + 1):
        a = math.pi / 2 * k / corner
        side.append((HALF - mm(r_back) * (1 - math.sin(a)), Y(back) - mm(r_back) * (1 - math.cos(a))))
    side += [(HALF - in_, Y(flat) - along)
             for along, in_ in frame.eased(px(front - flat), mm(reach), crisp, steps)]
    return [(x, y, height(y)) for x, y in side + [(-x, y) for x, y in reversed(side)]]


def _handle(bm):
    rings = [_ring(*rest, lambda y, row=row: Z(row)) for row, *rest in HANDLE]
    foot, front = Z(1224), Y(HEEL[0])
    rings.append(_ring(*HEEL, lambda y: foot + (y - front) * HEEL_SLOPE))
    mesh.loft(bm, rings)


def _guard(bm):
    mesh.slab(bm, outline(GUARD), -GUARD_HALF, GUARD_HALF, mm(1.25), steps=2, segs=2)


def _rails(bm):
    c0, c1, row, half = RAILS
    mesh.box(bm, (-half, Y(c1), Z(275)), (half, Y(c0), Z(row)))


def _well(bm):
    magazine.well(bm, COLUMN, Z(1260), Z(220), WELL_HALF, mm(0.35), mm(4.4), mm(1.8))


def _spring_room(bm):
    c0, c1, r = SPRING_ROOM
    pts = [(r * math.cos(a), frame.SPRING_Z + r * math.sin(a)) for a in (-math.pi * k / 12 for k in range(13))]
    mesh.extrude_y(bm, [(r, Z(220))] + pts + [(-r, Z(220))], Y(c1), Y(c0))


def _barrel_room(bm):
    c0, c1, row, half = BARREL_ROOM
    mesh.box(bm, (-half, Y(c1), Z(row)), (half, Y(c0), Z(220)))


def _hammer_slot(bm):
    mesh.prism(bm, [P(*p) for p in HAMMER_SLOT], -HAMMER_SLOT_HALF, HAMMER_SLOT_HALF)


def _trigger_slot(bm):
    mesh.prism(bm, [P(*p) for p in TRIGGER_SLOT], -TRIGGER_SLOT_HALF, TRIGGER_SLOT_HALF)


def _catch_holes(bm):
    end = mesh.offset([p[:2] for p in outline(CATCH_END)], -mm(0.14))
    mesh.prism(bm, end, -mm(12), -mm(6.8))
    controls.across(bm, frame.MAG_BUTTON, mm(3.85), mm(6.8), mm(12), 20)


def _housing(bm):
    mesh.slab(bm, outline(HOUSING), -HOUSING_HALF, HOUSING_HALF, mm(2.2), steps=2, segs=2)


def _lanyard(bm):
    y, top, foot, half, r = Y(62), Z(1160), Z(1223), mm(4.6), mm(1.55)
    arc = [(half * math.cos(a), y, foot + mm(3.4) - mm(3.4) * math.sin(a))
           for a in (math.pi * k / 6 for k in range(7))]
    mesh.sweep(bm, [(half, y, top)] + arc + [(-half, y, top)], r, 8)


def _tube(bm):
    """The plunger tube, staked to the frame, with the two plungers' ends."""
    c0, c1, row, r = TUBE
    x, z = HALF + r - mm(0.15), Z(row)
    mesh.lathe(bm, [(0.0, r - mm(0.3)), (mm(0.3), r), (px(c1 - c0) - mm(0.3), r), (px(c1 - c0), r - mm(0.3))],
               (x, Y(c1), z), (0, 1, 0), 12)
    mesh.box(bm, (HALF - mm(0.6), Y(690), z - mm(1.0)), (x, Y(414), z + mm(1.0)))


def _crease(me):
    """Clears the slivers the cuts leave and keeps the scallops' edge crisp."""
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.dissolve_degenerate(bm, dist=mm(0.06), edges=bm.edges)
    for e in bm.edges:
        if e.calc_face_angle(0.0) > math.radians(CREASE + 2.5):
            e.smooth = False
    bm.to_mesh(me)
    bm.free()


def build():
    body = made("Frame", fuse(_body, _handle, _guard, _rails), shading.FRAME, 0.3, segments=1, merge=mm(0.05),
         cut=_hammer_slot)
    for cut in (_well, _spring_room, _barrel_room, _trigger_slot, _catch_holes):
        fine_cut(body, cut)
    _crease(body.data)
    made("MainspringHousing", _housing, shading.HOUSING, 0.2, angle=TURNED, segments=1)
    made("LanyardLoop", _lanyard, shading.STEEL, 0.2, angle=TURNED, segments=1)
    made("PlungerTube", _tube, shading.STEEL, 0.2, angle=TURNED, segments=1)
