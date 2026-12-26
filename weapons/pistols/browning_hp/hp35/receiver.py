"""The frame, with its round trigger guard, handle and tang."""
import math

import bmesh

from weapon_kit import mesh
from weapon_kit.pistol import TURNED, controls, fine_cut, magazine
from weapon_kit.pistol.relief import spline

from . import frame, shading
from .frame import COLUMN, RELIEF, P, Y, Z, made, mm, raw

F, W, R, G = frame.FRAME_HALF, frame.GRIP_HALF, frame.REAR_HALF, frame.GUARD_HALF


def _top(col, half, reach=0.3, drop=0.3):
    return (*raw(col, frame.FRAME_TOP), half, reach, drop)


# the outline, clockwise from the top of the dust cover: (column, row, half width in mm, how far in
# the edge's rounding reaches in mm, how much it takes off the half width in mm). Where the
# rounding does not reach straight in: (column, row, inner column, inner row, half width, drop)
TOP = tuple(_top(*p) for p in ((958, F), (720, F), (483, F), (471, F + 0.12), (464, W), (256, W), (248, R), (153, R)))
REAR = ((143.2, 222, R, 0.6, 0.6), (142.6, 230, R, 1.0, 1.0), (140, 240, R, 1.4, 1.6), (134.5, 249.5, R, 1.6, 2.2), (126, 257.5, R, 1.7, 2.8),
        (115, 264, 10.9, 1.5, 3.0), (104.5, 268.4, 10.5, 1.2, 3.0))
TIP = ((97.5, 271.5, 10.2, 0.8, 2.6), (94.8, 275.5, 10.1, 0.8, 2.6), (96.5, 281, 10.2, 0.9, 3.0))
BACK = ((103, 287, 10.4, 1.4, 4.0), (113, 293, 10.7, 1.9, 5.0), (125.5, 298.5, 10.9, 2.2, 5.6), (138, 304.5, R, 2.4, 6.0), (149.5, 312, R, 2.4, 6.2),
        (160, 321.5, R, 2.4, 6.2), (171, 336, R, 2.4, 6.2), (179.5, 352, R, 2.2, 6.2), (184.8, 369, R, 2.1, 6.2),
        (186.7, 387, R, 2.1, 6.2), (185, 405, R, 2.1, 6.2), (181, 419, R, 2.1, 6.2), (175.5, 432.5, R, 2.1, 6.2),
        (164, 456, R, 2.1, 6.2), (149.5, 482.5, R, 2.1, 6.2),
        (122.5, 544.5, R, 2.1, 6.2), (108, 587.5, R, 2.1, 6.2), (92.6, 639, R, 2.1, 6.2),
        (78.5, 691, R, 2.1, 6.2), (67.6, 734, R, 2.0, 5.8), (63, 755, R, 1.9, 5.4),
        (62.2, 767, R, 1.8, 5.0), (63.2, 778, R, 1.7, 4.4), (66.4, 788, R, 1.6, 3.6), (72, 796.5, R, 1.3, 2.4))
FOOT = ((82, 802.4, R, 0.7, 0.9), (110, 803, R, 0.35, 0.7), (290, 799.5, W, 0.35, 0.7), (322, 798.8, W, 0.35, 0.7))
# the front strap, each point with the one on the edge of the flat side it is rounded over to
STRAP = ((341, 798.2, 322.5, 791.5), (356.3, 793, 323.5, 786), (366.8, 745, 333.6, 738),
         (390.8, 630.5, 356.7, 627), (402.5, 571, 368, 569),
         (408, 546, 373.8, 543), (414, 525.5, 381, 520.5), (422.5, 508.5, 391, 499), (433.5, 494, 403.5, 480.5), (446.5, 483.2, 418, 465.5),
         (461, 475.4, 433.5, 453.5))
STRAP_DROP = 9.0
GUARD_REAR = ((477, 470, 453, 441.5, 11.4, 6.4), (491, 467.8, 482, 453, 8.6, 3.4), (503, 466.6, 6.6, 1.7, 1.8), (517, 465.8, 5.5, 0.7, 1.0))
GUARD = ((540, 465.2, G, 0.5, 0.9), (582, 465, G, 0.5, 0.9), (625, 464.6, G, 0.5, 0.9), (643, 463.4, G, 0.5, 0.9),
         (658, 460.6, G, 0.5, 0.9), (671, 456.2, G, 0.5, 0.9), (682, 449.8, G, 0.5, 0.9), (692, 441.6, G, 0.5, 0.9), (700, 432, G, 0.5, 0.9),
         (706.6, 420.5, G, 0.5, 0.9), (711.2, 407.5, G, 0.5, 0.9), (714, 394, G, 0.5, 0.9), (715.8, 380, G, 0.5, 0.9), (717.4, 368, G, 0.5, 0.9),
         (720.2, 356, G, 0.5, 0.9), (725, 345, G, 0.5, 0.9), (731.6, 335.4, G, 0.5, 0.9), (739.6, 327.2, G, 0.5, 0.9), (748.6, 320.8, G, 0.5, 0.9))
CHIN = ((758, 316.2, 755, 310.2, 5.6, 1.5), (768, 313, 766, 304, 6.6, 2.4), (780, 310.8, 779, 294, 8.6, 4.8), (794, 309, 794, 282, 10.1, 7.2),
        (812, 307.4, 812, 271, 10.7, 9.0), (838, 305.2, 838, 263, F, 10.2), (920, 299.5, 920, 252.5, F, 10.6))
# straight up the face of the dust cover, so that its front closes flat
NOSE = ((955.6, 296.9, 955.9, 249, F, 10.6), (955.9, 247.6, F, 0.3, 0.3), (955.2, 215, F, 0.3, 0.3))
HOLE = ((463.4, 380, 11.9, 1.4, 1.8), (463.2, 366, 11.0, 1.4, 1.6), (465.2, 351, F, 1.4, 1.6), (470, 337.6, F, 1.4, 1.6), (477.4, 326, F, 1.4, 1.6),
        (487, 316.8, F, 1.4, 1.6), (499, 310.4, F, 1.4, 1.6), (514, 307, F, 1.4, 1.6), (550, 306, F, 1.4, 1.6),
        (600, 306, F, 1.4, 1.8), (624, 306.6, 10.6, 1.3, 1.9), (640, 308, 9.9, 1.1, 1.8), (654, 311, 8.6, 1.0, 1.4), (667, 316, 6.8, 0.9, 1.1),
        (679, 322.6, 5.6, 0.7, 0.9), (689.4, 331.4, G, 0.5, 0.9), (698, 342, G, 0.5, 0.9), (704.6, 354.4, G, 0.5, 0.9), (708.4, 368, G, 0.5, 0.9),
        (708.9, 382, G, 0.5, 0.9), (706.4, 396, G, 0.5, 0.9), (701.2, 409.6, G, 0.5, 0.9), (693.6, 422, G, 0.5, 0.9), (684, 432.8, G, 0.5, 0.9),
        (673, 441.4, G, 0.5, 0.9), (660, 448.2, G, 0.5, 0.9), (645, 452.8, G, 0.5, 0.9), (615, 455.6, G, 0.5, 0.9),
        (545, 455, G, 0.5, 0.9), (527, 452.8, 5.4, 0.6, 0.9), (511, 448.6, 6.0, 0.8, 1.0), (498, 442, 7.4, 1.1, 1.3),
        (486.6, 433, 9.2, 1.2, 1.5), (477, 421, 10.8, 1.3, 1.7), (469.4, 408, 11.7, 1.4, 1.8), (465, 394, 12.1, 1.4, 1.8))

# lines the sides bend along: (column, row, half width in mm)
BAND_FRONT = tuple((c, r, F) for c, r in ((477.5, 219), (475, 238), (470.5, 257), (465.5, 276), (460.5, 295), (456.5, 313), (453.5, 331), (452.3, 346)))
BAND_REAR = tuple((c, r, W) for c, r in ((459, 219), (452.5, 238), (447, 259), (441.5, 281), (436.5, 303), (433, 324), (432, 344), (433.5, 363),
                                         (438.5, 380), (446, 395), (450, 410), (448, 424)))
# the concave wall of the step between them
BAND_FOOT = tuple((c, r, F + 0.12) for c, r in ((466, 219), (460, 238), (454.5, 259), (449.5, 281), (444.5, 303), (441, 324), (440.5, 344), (443, 360)))
UNDER = (((612, 296, F), (672, 288, F), (725, 278.5, F), (772, 268.5, F)),
         ((645, 300, 10.1), (690, 293.8, 10.1), (735, 286.5, 10.1), (771, 279.5, 10.1)),
         ((667, 306, 8.2), (686, 303.5, 8.2), (710, 300, 8.2), (740, 295.5, 8.2), (764, 291, 8.2)),
         ((684, 314, 5.5), (700, 309, 5.6), (720, 305.5, 5.6), (740, 303.5, 5.6), (752, 302, 5.8)))
# the step down to the narrower tang, and on under the grips
STEP_REAR = tuple((c, r, R) for c, r in ((243, 226), (240.5, 250), (236, 275), (230, 300), (224, 322), (219, 350), (212, 385), (201, 420), (184, 456), (166, 492),
                                         (150, 530), (135, 575), (121, 625), (107, 680), (95, 730), (88, 768), (96, 786)))
STEP_FRONT = tuple((c, r, W) for c, r in ((251, 226), (248.5, 250), (245, 275), (242, 300), (243, 325), (241, 352), (236, 387), (226, 424), (210, 462), (193, 500),
                                          (178, 540), (165, 583), (153, 630), (141, 682), (131, 730), (125, 775)))

CHANNEL = (650.0, mm(9.75))
LUG_ROOM = (482, 706, 284.0, mm(5.2))
# the barrel drops into this as it unlocks
CRADLE = (440, 760, 224.0, mm(8.45))
WELL_HALF = mm(10.1)
HAMMER_SLOT = ((92, 200), (262, 200), (262, 300), (205, 300), (158, 282), (92, 274))
HAMMER_SLOT_HALF = mm(4.25)
TRIGGER_SLOT = ((463, 277), (616, 277), (616, 345), (463, 345))
TRIGGER_SLOT_HALF = mm(3.9)
# the magazine catch's right end: a plate shaped like a keyhole
CATCH_END = spline(((437, 387.2), (447.5, 394.5), (452.6, 407.5), (448, 421.6), (436, 430), (421.5, 427.8), (411, 419.6),
                    (396, 417.4), (388.6, 406), (392.4, 393), (402, 389.8), (415.5, 389.2), (425.5, 385.6),
                    (437, 387.2)), 1)[:-1]


def _body(bm):
    strap = [(c, r, a, b, W, STRAP_DROP) for c, r, a, b in STRAP]
    pts = [*TOP, *REAR, *TIP, *BACK, *FOOT, *strap, *GUARD_REAR, *GUARD, *CHIN, *NOSE]
    lines = [BAND_FRONT, BAND_FOOT, BAND_REAR, *UNDER, STEP_REAR, STEP_FRONT]
    RELIEF.both(bm, [RELIEF.edge(pts, 3), RELIEF.edge(HOLE, 2, -1.0)], lines)


def _channel(bm):
    """Room for the housing under the slide's nose, open at the front."""
    col, r = CHANNEL
    arc = [(r * math.cos(a), frame.SPRING_Z + r * math.sin(a)) for a in (-math.pi * k / 12 for k in range(13))]
    mesh.extrude_y(bm, [(r, Z(190))] + arc + [(-r, Z(190))], Y(1000), Y(col))


def _lug_room(bm):
    c0, c1, row, half = LUG_ROOM
    mesh.box(bm, (-half, Y(c1), Z(row)), (half, Y(c0), Z(190)))


def _cradle(bm):
    c0, c1, row, half = CRADLE
    mesh.box(bm, (-half, Y(c1), Z(row)), (half, Y(c0), Z(188)))


def _well(bm):
    magazine.well(bm, COLUMN, Z(840), Z(180), WELL_HALF, mm(0.35), mm(5.2), mm(2.2))


def _hammer_slot(bm):
    mesh.prism(bm, [P(*p) for p in HAMMER_SLOT], -HAMMER_SLOT_HALF, HAMMER_SLOT_HALF)


def _trigger_slot(bm):
    mesh.prism(bm, [P(*p) for p in TRIGGER_SLOT], -TRIGGER_SLOT_HALF, TRIGGER_SLOT_HALF)


def _catch_holes(bm):
    end = mesh.offset([P(*p) for p in CATCH_END], -mm(0.14))
    mesh.prism(bm, end, -mm(16), -mm(9.0))
    controls.across(bm, frame.MAG_BUTTON, mm(3.75), mm(9.0), mm(16), 16)


def _pin_holes(bm):
    """The dished rings round the pins."""
    for (y, z), r, side in ((frame.SLIDE_STOP_PIN, mm(2.45), -1), (frame.TRIGGER_PIN, mm(1.55), -1), (frame.TRIGGER_PIN, mm(1.55), 1)):
        mesh.lathe(bm, [(0.0, r - mm(0.5)), (mm(1.5), r), (mm(5), r + mm(0.6))], (side * mm(F - 1.5), y, z), (side, 0, 0), 14)


def _crease(me):
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.dissolve_degenerate(bm, dist=mm(0.05), edges=bm.edges)
    for e in bm.edges:
        e.smooth = e.is_manifold and e.calc_face_angle(math.pi) < math.radians(24)
    bm.to_mesh(me)
    bm.free()


def build():
    body = made("Frame", _body, shading.FRAME, 0.3, angle=TURNED, segments=1)
    for cut in (_channel, _lug_room, _cradle, _well, _hammer_slot, _trigger_slot, _catch_holes, _pin_holes):
        fine_cut(body, cut)
    _crease(body.data)
