"""The polymer frame: dust cover with its mounting grooves, hooked trigger guard, handle and tang."""
import math

import bmesh

from weapon_kit import mesh
from weapon_kit.pistol import TURNED, controls, fine_cut, magazine
from weapon_kit.shapes import smooth

from . import frame, shading
from .frame import COLUMN, DUST_HALF, FRAME_HALF, GRIP_HALF, GUARD_HALF, RELIEF, P, Y, Z, made, mm, outline

F, D, G, W = FRAME_HALF, DUST_HALF, GRIP_HALF, GUARD_HALF


def _handle(row):
    """The handle's half width, which swells gently below the controls."""
    return round(F + (G - F) * smooth((row - 195) / 130), 3)


# the outline, clockwise from the top of the dust cover: (column, row, half width in mm, how far in
# the edge's rounding reaches in mm, how much it takes off the half width in mm). Where the
# rounding does not reach straight in, (column, row, inner column, inner row, half width, drop)
TOP = ((47.6, 111.6, D, 0.3, 0.3), (236, 111.6, D, 0.3, 0.3), (243.5, 111.6, 13.8, 0.3, 0.3), (250.5, 111.6, F, 0.3, 0.3), (440, 111.6, F, 0.3, 0.3),
       (680.5, 111.6, F, 0.4, 0.4))
TANG = ((683.8, 119, 15.1, 0.9, 1.0), (687, 129, 14.9, 1.6, 2.2), (690, 138.5, 14.6, 2.2, 3.4), (691.3, 145.5, 14.3, 2.5, 4.0),
        (690.3, 151.5, 13.9, 2.5, 4.4), (686, 156.3, 13.6, 2.4, 4.4), (676, 159, 13.4, 2.4, 4.4), (664, 161.8, 13.4, 2.5, 4.6),
        (652, 165, 13.4, 2.7, 4.8), (643, 169, 13.5, 2.9, 5.0), (636, 174.5, 13.6, 3.0, 5.2), (630.6, 181, 13.7, 3.2, 5.4),
        (627, 188.5, 13.9, 3.5, 5.7), (625.4, 197, 14.2, 3.9, 6.1), (626.3, 206, 14.5, 4.3, 6.5))
BACK = tuple((c, r, _handle(r) - thin, reach, drop) for c, r, thin, reach, drop in
             ((632, 219.5, 0.35, 4.9, 7.0), (638, 232, 0.15, 5.5, 7.4), (645, 249, 0, 6.0, 7.8), (651, 264, 0, 6.4, 8.0), (658, 282, 0, 6.5, 8.0),
              (664, 299, 0, 6.5, 8.0), (670, 317, 0, 6.5, 8.0), (675.3, 335, 0, 6.5, 8.0), (680, 353, 0, 6.5, 8.0), (684, 371, 0, 6.4, 8.0),
              (687.8, 390, 0, 6.0, 7.4)))
HEEL = ((690.8, 406, G, 5.0, 6.4), (692.1, 418, G, 3.2, 4.4), (690, 425.5, G, 1.6, 2.0), (684, 427.3, G, 0.8, 0.8), (671.8, 427.3, G, 0.5, 0.5))
FOOT = ((661.6, 402, G, 0.4, 0.4), (550, 402, G, 0.4, 0.4), (547.5, 410.4, G, 0.4, 0.4))
# the front strap, each point with the one on the edge of the flat side it is rounded over to
STRAP = tuple((c, r, c1, r - 1.5, _handle(r), 8.6) for c, r, c1 in
              ((524.6, 410.4, 543.5), (524.4, 396, 542.5), (524, 380, 539.5), (519.3, 366, 536), (514.7, 350, 532), (509.8, 334, 528),
               (505, 318, 523.8), (500, 302, 519.6), (495, 286, 515.4), (489.6, 270, 511), (485, 258, 507.8)))
CATCH_ROOM = ((483.3, 253, 505.6, 251, _handle(251), 8.0), (486.6, 247, 502.8, 244.5, _handle(245), 6.2), (485.5, 241, 10.6, 0.4, 0.4), (481.6, 231.8, 9.8, 0.4, 0.4), (467.6, 234.0, 9.4, 0.4, 0.4),
              (452, 236.8, 8.2, 0.4, 0.4), (452.6, 247.6, 6.9, 0.5, 0.5))
GUARD = ((436, 250.3, W, 1.2, 1.4), (418, 252.5, W, 1.3, 1.5), (398, 254, W, 1.3, 1.5), (372, 254.6, W, 1.3, 1.5), (346, 253.4, W, 1.3, 1.5),
         (322, 251.2, W, 1.3, 1.5), (300, 247.8, W, 1.3, 1.5), (287, 245, W, 1.2, 1.4), (278.5, 242, W, 1.0, 1.1), (274.8, 239, W, 0.8, 0.8),
         (273.4, 235, W, 0.7, 0.7))
HOOK = ((274.6, 230, W, 0.7, 0.7), (277.3, 221, W, 0.7, 0.7), (280.5, 211, W, 0.7, 0.7), (283, 202, W, 0.8, 0.8), (284, 191, W, 1.0, 1.1),
        (283.4, 181, W, 1.2, 1.4), (281.3, 172, 6.8, 1.4, 2.0), (278, 163.8, 284.5, 161.5, 8.4, 3.0), (273, 156.5, 279.5, 152.3, 10.8, 4.6),
        (267, 152, 271.5, 148.4, 12.2, 5.8), (259.5, 149.8, 258.5, 144.2, 13.0, 6.4))
DUST = ((244, 149.8, 243, 138, 13.0, 6.6), (228, 149.8, 228, 135.6, 13.0, 6.6), (140, 149.8, 140, 135.6, 13.0, 6.6), (55.5, 149.8, 55.5, 135.6, 13.0, 6.6),
        (51.2, 146, 53, 135.4, 13.0, 5.8), (48.8, 139, 50.5, 134.8, 13.0, 3.0), (47.8, 131, D, 0.4, 0.4))
ROOF = 12.6
HOLE = ((301.8, 181, W, 0.8, 0.8), (302.4, 170, 7.4, 0.8, 0.8), (304.4, 164, 9.0, 0.8, 0.8), (307.6, 160, 11.0, 0.8, 0.8), (312, 158, 12.2, 0.8, 0.8),
        (319, 157.4, ROOF, 0.8, 0.8), (380, 157.4, ROOF, 0.8, 0.8), (440, 157.4, ROOF, 0.8, 0.8), (446.5, 160.2, 12.4, 0.8, 0.9),
        (452.3, 165, 12.0, 0.9, 1.1), (457.4, 171.5, 11.4, 1.0, 1.3), (461.2, 179.5, 10.8, 1.1, 1.5), (463.3, 188, 10.2, 1.2, 1.7),
        (463.6, 197, 9.8, 1.2, 1.7), (461.8, 206, 9.4, 1.2, 1.6), (458.3, 214, 9.0, 1.1, 1.4), (453, 221.3, 8.4, 0.9, 1.1), (446, 227.6, 7.6, 0.8, 0.9),
        (437.5, 232.2, 6.9, 0.8, 0.8), (424, 235.4, W, 0.8, 0.8), (404, 237.8, W, 0.8, 0.8), (380, 239, W, 0.8, 0.8), (356, 238.6, W, 0.8, 0.8),
        (336, 237, W, 0.8, 0.8), (324, 234.8, W, 0.8, 0.8), (316, 231, W, 0.8, 0.8), (309.5, 225.5, W, 0.8, 0.8), (305, 218.8, W, 0.8, 0.8),
        (302.6, 211, W, 0.8, 0.8), (301.8, 200, W, 0.8, 0.8))

# lines the sides bend along: (column, row, half width in mm)
RAMP = (((237, 115.5, D), (238.5, 122, D), (243.5, 132, D)), ((244.4, 115.5, 13.8), (247, 122.5, 13.8), (252.5, 132, 13.8), (258.5, 140.2, 13.5)))
FLAT = ((251.5, 115.5, F), (256, 122, F), (262.5, 133, F), (269.5, 143.3, F), (274, 146.2, F), (300, 146.6, F), (350, 146.6, F), (400, 146.6, F),
        (438, 147, F), (453, 149.5, F), (464.5, 156, F), (473.5, 166.5, F), (480, 180, F), (486, 197, F), (492, 216, _handle(216)), (498.8, 235, _handle(235)))
LEG = ((284, 153.5, 11.6), (298.5, 153.5, 12.0))
SCOOP = (((452, 154.5, 13.6), (460.5, 162, 13.4), (467.5, 172, 13.0), (473, 184, 12.6), (478.6, 200, 12.3), (484.3, 218, 12.2), (489, 233, 12.6)),
         ((466, 182, 11.0), (470.6, 196, 10.4), (475, 212, 10.0), (478.5, 224, 9.9)))
RIDGE = ((599, 169, F), (606, 161.5, F), (614, 156.6, F), (630, 155.2, F), (650, 154.6, F), (668, 153, F), (679, 147.5, 15.1))
PALM = ((604, 200, 15.3), (604.5, 188, 15.0), (609, 176, 14.6), (618, 167, 14.4), (632, 161.4, 14.3))
SIDE = tuple(tuple((c, r, _handle(r)) for c in (c0, (c0 * 2 + c1) / 3, (c0 + c1 * 2) / 3, c1)) for r, c0, c1 in
             ((206, 503, 592), (222, 506, 600), (240, 510, 610), (258, 516, 618), (278, 522, 628), (300, 527, 638), (325, 533, 647)))

TROUGH = (56, 372, 121, mm(7.0))
WELL_HALF = mm(12.7)
HAMMER_SLOT = ((612, 100), (705, 100), (705, 141), (694, 143), (662, 145), (640, 147), (612, 147))
HAMMER_SLOT_HALF = mm(5.1)
TRIGGER_SLOT = ((408.5, 135), (441, 135), (441, 170), (408.5, 170))
TRIGGER_SLOT_HALF = mm(4.4)

# the mounting groove along the dust cover, at its mouth and on its floor
GROOVE_OUT = ((30, 119), (229, 119), (234.5, 121), (237.2, 126), (234.5, 131), (229, 133.2), (30, 133.2))
GROOVE_IN = ((30, 124.6), (227.5, 124.6), (230.5, 125.6), (231.8, 127.8), (230.5, 130), (227.5, 131), (30, 131))
GROOVE_FLOOR = 11.2
STOP_ROOM = ((363.6, 100, 0), (363.6, 126, 0), (366, 134, 4), (375.5, 142, 3), (509, 142, 1.6), (509, 100, 0))
STOP_FLOOR = 13.0
LEVER_ROOM = ((532, 100, 0), (531, 113, 0), (526.6, 126, 0), (524.4, 140, 0), (524.6, 155, 0), (527, 169, 0), (532, 182, 0), (538, 192, 2.5), (547.5, 200, 2.5),
              (607, 160.5, 1.5), (608, 134, 0), (612, 112, 0), (613, 100, 0))
LEVER_FLOOR = 13.6
STOP_BLOCK = ((583, 116.5, 0.5), (606, 127, 0.5), (606.5, 132.6, 0.5), (597, 129.2, 0.5), (583, 125.2, 0.5))
SAFETY_SLOT = ((660.6, 100), (665.4, 100), (665.4, 125), (660.6, 122.5))
PLATE = ((102.5, 179.0), mm(4.2), mm(3.8))
HOOK_GROOVES = tuple(208.5 + 5.6 * i for i in range(5))
MOUNT_HOLE = (189.5, mm(2.1))
BACK_TEETH = tuple(214.0 + 8.7 * i for i in range(21))
FRONT_TEETH = tuple(261.5 + 8.9 * i for i in range(13))


def _outer():
    pts = []
    for run in (TOP, TANG, BACK, HEEL, FOOT, STRAP, CATCH_ROOM, GUARD, HOOK, DUST):
        pts += run
    return RELIEF.edge(pts, 3)


def _body(bm):
    lines = [*RAMP, FLAT, LEG, *SCOOP, RIDGE, PALM, *SIDE]
    RELIEF.both(bm, [_outer(), RELIEF.edge(HOLE, 1, -1.0)], lines)


def _trough(bm):
    """Room for the recoil spring, closed at the front."""
    c0, c1, foot, half = TROUGH
    side = Z(114)
    arc = [(half * math.cos(a), side - (side - Z(foot)) * math.sin(a)) for a in (math.pi * k / 10 for k in range(11))]
    mesh.extrude_y(bm, [(half, Z(90))] + arc + [(-half, Z(90))], Y(c0), Y(c1))


def _lug_room(bm):
    mesh.box(bm, (-mm(7.2), Y(345), Z(136)), (mm(7.2), Y(470), Z(90)))


def _well(bm):
    magazine.well(bm, COLUMN, Z(445), Z(90), WELL_HALF, mm(0.4), mm(5.2), mm(2.4))


def _trigger_slot(bm):
    mesh.prism(bm, [P(*p) for p in TRIGGER_SLOT], -TRIGGER_SLOT_HALF, TRIGGER_SLOT_HALF)


def _hammer_slot(bm):
    mesh.prism(bm, [P(*p) for p in HAMMER_SLOT], -HAMMER_SLOT_HALF, HAMMER_SLOT_HALF)


def _mount_grooves(bm):
    for s in (1, -1):
        slope = (D - GROOVE_FLOOR) / 1.0
        far = [(o[0] + (o[0] - i[0]) * slope * 0.5, o[1] + (o[1] - i[1]) * slope * 0.5) for o, i in zip(GROOVE_OUT, GROOVE_IN)]
        mesh.loft(bm, [[(s * mm(x), *P(*p)) for p in ring] for x, ring in
                       ((GROOVE_FLOOR, GROOVE_IN), (D, GROOVE_OUT), (D + slope * 0.5 * (D - GROOVE_FLOOR), far))])


def _control_rooms(bm):
    for points, floor in ((STOP_ROOM, STOP_FLOOR), (LEVER_ROOM, LEVER_FLOOR)):
        mesh.prism(bm, mesh.fillet(outline(points), 0.0, 4), mm(floor), mm(20))


def _safety_slots(bm):
    for s in (1, -1):
        mesh.prism(bm, [P(*p) for p in SAFETY_SLOT], *sorted((s * mm(13.8), s * mm(20))))


def _plate_room(bm):
    (c0, c1), half, _ = PLATE
    mesh.box(bm, (-half, Y(c0), Z(155)), (half, Y(c1), Z(149.8) + mm(1.7)))


def _mount_hole(bm):
    row, r = MOUNT_HOLE
    mesh.lathe(bm, [(0.0, r + mm(1.7)), (mm(2.0), r), (mm(9.5), r)], (0, Y(279), Z(row)), (0, 1, 0), 14)


def _hook_grooves(bm):
    for row in HOOK_GROOVES:
        c = _across(HOOK + GUARD[-1:], row)
        y, z = P(c, row)
        mesh.prism(bm, [(y - mm(0.5), z + mm(0.85)), (y - mm(0.5), z - mm(0.85)), (y + mm(0.6), z)], -mm(9), mm(9))


def _across(line, row):
    """The column at which a run of the outline crosses a row."""
    for a, b in zip(line, line[1:]):
        if min(a[1], b[1]) <= row <= max(a[1], b[1]):
            return a[0] + (b[0] - a[0]) * (row - a[1]) / (b[1] - a[1])
    raise ValueError(row)


def _teeth(rows, line, way):
    """Grooves across a strap, level, open to the front (way -1) or the back."""
    def build(bm):
        for row in rows:
            y, z = P(_across(line, row), row)
            out, deep = y + way * mm(0.7), y - way * mm(0.75)
            mesh.prism(bm, [(out, z + mm(1.35)), (out, z - mm(1.35)), (deep, z - mm(0.25)), (deep, z + mm(0.25))], -mm(18), mm(18))
    return build


def _pin_hole(bm):
    y, z = frame.CATCH_PIN
    for s in (1, -1):
        mesh.cylinder(bm, (s * mm(9.4), y, z), (s * mm(18), y, z), mm(1.65), 14)


def _heel_hole(bm):
    y, z = P(675.3, 399.7)
    for s in (1, -1):
        mesh.cylinder(bm, (s * mm(G - 2.4), y, z), (s * mm(20), y, z), mm(1.45), 12)


def _stop_block(bm):
    mesh.slab(bm, outline(STOP_BLOCK), mm(LEVER_FLOOR - 0.4), mm(F + 0.2), mm(0.3), steps=1)


def _plate(bm):
    (c0, c1), _, half = PLATE
    mesh.box(bm, (-half, Y(c0) + mm(0.4), Z(149.8) + mm(0.35)), (half, Y(c1) - mm(0.4), Z(149.8) + mm(2.2)))


def _crease(me, angle):
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.dissolve_degenerate(bm, dist=mm(0.05), edges=bm.edges)
    for e in bm.edges:
        e.smooth = e.is_manifold and e.calc_face_angle(math.pi) < math.radians(angle)
    bm.to_mesh(me)
    bm.free()


def build():
    body = made("Frame", _body, shading.FRAME, 0.3, angle=TURNED, segments=1)
    for cut in (_trough, _lug_room, _well, _trigger_slot, _hammer_slot, _mount_grooves, _control_rooms, _safety_slots, _plate_room,
                _mount_hole, _hook_grooves, _teeth(BACK_TEETH, TANG[-1:] + BACK + HEEL[:1], 1), _teeth(FRONT_TEETH, STRAP, -1), _pin_hole,
                _heel_hole):
        fine_cut(body, cut)
    _crease(body.data, 32)
    made("StopBlock", _stop_block, shading.FRAME, 0.2, angle=TURNED, segments=1)
    made("SerialPlate", _plate, shading.STEEL, 0.2, segments=1)
