import math

import bmesh

from weapon_kit import mesh
from weapon_kit.pistol import fuse, grip, magazine

from . import frame, shading
from .frame import COLUMN, P, Y, Z, curve, made, mm, outline

TOP, DECK = 190.0, 188.6
# the frame under the slide: (column, row where the flat side ends, lowest row, how far the
# rounding below it reaches in, in mm)
BODY = ((182, 257, 305, 8.0), (206, 259, 305, 8.0), (390, 265, 310, 8.0), (412, 270, 312.5, 7.9), (432, 278, 317, 7.7),
        (448, 288, 323, 7.4), (463, 299, 328, 7.2), (476, 308, 331, 7.0), (1012, 308, 331, 7.0),
        (1014, 244, 250, 1.0), (1080, 244, 250, 1.0), (1082, 206, 214, 1.0), (1150, 206, 214, 1.0))
# the wider part behind the trigger, and the ramp up to it from the front
WIDE = ((718, TOP + 0.6), (738, 297), (772, 306), (797, 322), (815, 350), (826, 395), (836, 440), (850, 466), (882, 476), (940, 476),
        (945, 400), (945, TOP + 0.6))
RAMP = ((694, TOP + 0.6), (715, 303), (764, 313), (787, 330), (804, 355), (815, 398), (826, 444), (842, 480), (896, 550), (940, 550),
        (945, 400), (945, TOP + 0.6))
GUARD = ((455, 300, 0), (455, 331, 0), (463, 347, 8), (474, 376, 25), (484, 412, 30), (491, 446, 14), (489.5, 479, 0.8),
         (497, 489, 1.4), (600, 496, 60), (700, 503, 60), (735, 500, 30), (765, 492.5, 20), (800, 489.5, 14),
         (842, 512, 4), (880, 545, 0), (900, 545, 0), (900, 300, 0), (830, 300, 0), (830, 422, 0),
         *curve(((816, 426), (804, 444), (785, 461), (750, 476), (700, 482.5), (620, 477.5))),
         *curve(((560, 472), (536, 464), (519, 449), (508, 424), (500, 394), (498, 364), (507, 342), (526, 330), (550, 323))),
         (560, 300, 0))
GUARD_HALF = mm(5.6)
# (row, front column, half width, front corner radius)
HANDLE = ((315, 770, 12.6, 5), (331, 775, 13.2, 6), (345, 783, 13.8, 6), (370, 794, 14.2, 5), (400, 802, 14.2, 5),
          (430, 807, 14.2, 5), (460, 811, 14.2, 5), (485, 823, 14.2, 5.4), (500, 834, 14.2, 6),
          (515, 844, 14.2, 6.8), (530, 852, 14.2, 7.5), (545, 858, 14.2, 7.5), (570, 866, 14.2, 7.5),
          (650, 889, 14.2, 7.5), (750, 917, 14.2, 7.5), (790, 928, 14.2, 7.5), (815, 931, 14.2, 7.5),
          (833, 929, 14.2, 7.5), (846, 922, 14.2, 7.5), (856, 915, 14.2, 7.5), (862, 916, 14.1, 7.5),
          (869, 928, 13.8, 7.0), (875, 948, 13.3, 6.0))
TANG = ((1000, 192, 0), (1182, 192, 1), (1190, 208, 8), (1222, 256, 10),
        (1242, 283, 0.8), (1242.5, 297, 0.8), (1234, 309, 2), (1200, 318, 12), (1165, 330, 10), (1140, 345, 7),
        (1121, 368, 6), (1112, 400, 0), (1000, 400, 0))
TANG_HALF = mm(10.6)
# the two ears beside the hammer, which the slide passes over
EARS = ((1100, 189.4, 0), (1160, 189.4, 0), (1161.5, 174, 0.4), (1174, 174, 0.8), (1187, 202, 0), (1187, 240, 0), (1100, 240, 0))
EARS_HALF = mm(8.3)
NOSE_UNDERCUT = ((170, 256), (184, 251), (188, 272), (194, 290), (207, 307), (207, 320), (170, 320))
HAMMER_SLOT = ((1040, 170), (1232, 170), (1232, 256), (1216, 262), (1160, 268), (1130, 285), (1040, 285))
TRIGGER_SLOT = ((656, 245), (776, 245), (776, 345), (656, 345))
BARREL_ROOM = (470, 757, 260.0)
WELL_HALF = mm(11.3)
POCKET = ((846, 214, 1), (858, 197, 1), (955, 197, 0), (955, 332, 0), (938, 332, 0), (910, 341, 0), (868, 370, 2), (846, 330, 3))
POCKET_X = mm(13.3)
BAND = ((776, 184, 0), (780, 197, 1.5), (791, 205, 1.5), (798, 222, 0.8), (822, 222, 1.5), (838, 206, 1.5), (852, 201, 0),
        (1000, 201, 0), (1000, 184, 0))
BAND_RIGHT = ((789, 184, 0), (796, 206, 0), (1000, 206, 0), (1000, 184, 0))
BAND_X = mm(13.45)
# the front edge of each grip panel, as (row, column)
LOW_FRONT = ((432, 882), (455, 897), (485, 908), (520, 918), (560, 928), (610, 940), (650, 949), (700, 962), (750, 974),
             (800, 984), (850, 989), (880, 989))
PANEL_FRONT = {1: ((190, 941), (322, 941), (336, 905), (362, 869)) + LOW_FRONT,
               -1: ((190, 791), (370, 823), (395, 830), (415, 850)) + LOW_FRONT}
PANEL_SEAT = mm(13.9)


def frame_back(row):
    return 1110 + 0.28 * (row - 650) + 13


def _section(col, flat, low, reach, steps=4):
    half, reach = frame.FRAME_HALF, mm(reach)
    right = [(half - mm(0.6), Z(DECK)), (half - mm(0.6), Z(TOP)), (half, Z(TOP))]
    for i in range(steps + 1):
        a = math.pi / 2 * i / steps
        right.append((half - reach * (1 - math.cos(a)), Z(flat) + (Z(low) - Z(flat)) * math.sin(a)))
    return [(x, Y(col), z) for x, z in right + [(-x, z) for x, z in reversed(right)]]


def _body(bm):
    mesh.loft(bm, [_section(*s) for s in BODY])


def _wide(bm):
    inner, outer = frame.FRAME_HALF - mm(0.3), frame.WIDE_HALF
    mesh.loft(bm, [[(x, *P(*p)) for p in pts]
                   for x, pts in ((-outer, WIDE), (-inner, RAMP), (inner, RAMP), (outer, WIDE))])


def _handle(bm):
    grip.handle(bm, [(Z(r), Y(f), Y(frame_back(r)), mm(h), mm(rf), mm(2)) for r, f, h, rf in HANDLE], corner=5)


def _guard(bm):
    mesh.slab(bm, outline(GUARD), -GUARD_HALF, GUARD_HALF, mm(1.2), steps=1, segs=4)


def _tang(bm):
    mesh.slab(bm, outline(TANG), -TANG_HALF, TANG_HALF, mm(2.2), steps=2, segs=3)


def _ears(bm):
    mesh.slab(bm, outline(EARS), -EARS_HALF, EARS_HALF, mm(0.7), steps=1)


def _well(bm):
    magazine.well(bm, COLUMN, Z(900), Z(170), WELL_HALF, mm(0.35), mm(5.6), mm(2.4))


def _nose_room(bm):
    mesh.loft(bm, [frame.lug(c, 283, 0.0, mm(0.35), top=175.0) for c in (150, 482)])


def _barrel_room(bm):
    c0, c1, row = BARREL_ROOM
    mesh.box(bm, (-mm(8.3), Y(c0), Z(row)), (mm(8.3), Y(c1), Z(170)))


def _undercut(bm):
    mesh.prism(bm, [P(*p) for p in NOSE_UNDERCUT], -mm(20), mm(20))


def _cuts(bm):
    mesh.prism(bm, [P(*p) for p in HAMMER_SLOT], -mm(4.4), mm(4.4))
    mesh.prism(bm, [P(*p) for p in TRIGGER_SLOT], -mm(4.3), mm(4.3))
    y, z = frame.TRIGGER_PIN
    for side in (1, -1):
        mesh.cylinder(bm, (side * mm(12), y, z), (side * mm(17), y, z), mm(2.45), 12)


def _side(points, x, side=1):
    x0, x1 = sorted((side * x, side * mm(20)))
    return lambda bm: mesh.prism(bm, mesh.fillet(outline(points), 0.0, 3), x0, x1)


def _seat(side):
    """Room for a grip panel to lie over the wide part of the frame."""
    edge = [(col + (3 if side > 0 else 0.5), row, 0) for row, col in PANEL_FRONT[side] if row < 540]
    if side > 0:
        edge[4:4] = [(876, 383, 0), (887, 390, 0), (887, 424, 0)]  # round the magazine button
    return _side(edge + [(933, 560, 0), (1000, 560, 0), (1000, 190, 0)], PANEL_SEAT, side)


def _crease(ob):
    """Keep the edges too shallow for the bevel, such as the ramps up to the wide part."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for e in bm.edges:
        if e.is_manifold and math.radians(26) < e.calc_face_angle() < math.radians(50):
            e.smooth = False
    bm.to_mesh(ob.data)
    bm.free()


def build():
    ob = made("Frame", fuse(_body, _wide, _handle, _guard, _tang, _ears), shading.FRAME, 0.35, segments=1, merge=mm(0.06),
         first=(_well, _nose_room, _barrel_room, _undercut, _side(BAND, BAND_X),
                _side(BAND_RIGHT, BAND_X, -1), _seat(1), _seat(-1), _side(POCKET, POCKET_X)), cut=_cuts)
    _crease(ob)
