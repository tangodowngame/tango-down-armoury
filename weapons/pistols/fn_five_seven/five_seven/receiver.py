"""The polymer frame: grip with its rounded back, double-curved trigger guard and the plain stepped dust cover."""
import math

import bmesh

from weapon_kit import mesh
from weapon_kit.pistol import TURNED, controls, fine_cut, fuse, magazine
from weapon_kit.pistol.relief import spline
from weapon_kit.shapes import lerp_line

from . import frame, shading
from .curve import curve
from .frame import COLUMN, FRAME_HALF, GUARD_HALF, PARTING, RELIEF, P, Y, Z, made, mm, outline

F, W = FRAME_HALF, GUARD_HALF
TOP_ROW = 69.9

# the handle's half width by row: a waist behind the trigger, swelling to the foot
HANDLE = tuple(spline(((118, 13.4), (136, 12.7), (156, 12.9), (178, 13.6), (200, 14.3), (222, 14.8), (246, 15.0), (272, 15.05), (300, 15.1), (335, 15.2)), 3))


def _handle(row):
    return round(lerp_line(HANDLE, row), 3)


def _strap(points, reach, drop):
    """Points down a strap, rounded over on to the side, whose half width is taken where the rounding ends."""
    return tuple((c, r, c1, r1, _handle(r1), drop) for c, r, c1, r1 in
                 ((c, r, c + dc * reach / frame.px(1000), r + dr * reach / frame.px(1000)) for c, r, dc, dr in points))


# the outline, clockwise from the rear end: (column, row, half width in mm, how far in the edge's rounding
# reaches in mm, how much it takes off the half width in mm), or with the inner point given instead:
# (column, row, inner column, inner row, half width, drop)
TOP = tuple((c, TOP_ROW, F, 0.3, 0.3) for c in (30, 100, 160, 216, 349.6))
FRONT = ((347.4, 85, F, 0.4, 0.4), (344.6, 99, F, 0.4, 0.4), (342.2, 107.6, 13.0, 0.5, 0.6))
# under the frame, down the front of the guard and round both its bows, then into the front strap
GUARD = ((336, 111.2, 11.4, 0.6, 0.8), (325, 116.6, 9.6, 0.7, 1.0), (315, 121.2, 8.0, 0.8, 1.2), (309.6, 124.8, 6.9, 0.8, 1.2), (307.2, 129.8, W, 0.8, 1.2)) + tuple(
    (c, r, W, 1.3, 1.9) for c, r in
    ((307.8, 138), (309.4, 146.4), (311.6, 152.8), (311.2, 161), (307.8, 170.4), (302, 179), (294, 186.2), (284, 191.4), (272.4, 193.6), (260.6, 192.4), (251, 188.8),
     (244.6, 186), (235, 186.4), (222, 188.6), (209, 189.8), (197, 189.9)))
FRONT_STRAP = ((166.2, 213, -0.99, -0.13), (165.4, 222, -0.99, -0.16), (163.6, 232, -0.97, -0.24), (160.2, 242, -0.95, -0.31), (156.6, 251, -0.95, -0.31), (153.2, 262, -0.96, -0.28),
               (150.2, 274, -0.97, -0.24), (147.2, 287, -0.98, -0.21), (144.6, 299, -0.98, -0.19), (142.4, 309, -0.99, -0.14), (141, 316.6, -1.0, -0.04))
STRAP = ((187, 190.2, 7.2, 1.5, 2.2), (178.6, 192.6, 8.8, 2.2, 3.2), (172, 197.6, 11.2, 3.6, 5.0), (168, 204.8, 13.2, 5.6, 7.6)) + tuple(
    (c, r, _handle(r + dr * 17), 7.4, 11.0) for c, r, _, dr in FRONT_STRAP)
FOOT = ((120, 316.9, 15.2, 0.3, 0.3), (100, 317.1, 15.2, 0.3, 0.3), (81.4, 317.4, 15.2, 0.4, 0.4), (79.6, 323.4, 15.2, 0.4, 0.4), (75.4, 328.6, 15.2, 0.4, 0.4),
        (69, 330, 15.2, 0.3, 0.3), (40, 332, 15.2, 0.3, 0.3))
HEEL = ((17.4, 333.0, 29, 332.0, 15.2, 6.4), (13.4, 328, 28.4, 326.2, 15.2, 8.2), (10.9, 320.4, 28.6, 319.4, 15.2, 9.4))
BACK = _strap(((10.4, 311, 1.0, 0.03), (11.8, 299, 0.98, 0.17), (14.2, 286, 0.98, 0.21), (17.2, 272, 0.975, 0.22), (20.2, 259, 0.97, 0.24), (23.3, 247, 0.96, 0.27),
               (27.2, 234, 0.955, 0.295), (31.4, 220, 0.95, 0.31), (36.2, 205, 0.945, 0.32), (41, 191, 0.94, 0.34), (46, 178, 0.93, 0.37), (50.4, 167.6, 0.925, 0.38),
               (54.8, 157, 0.94, 0.34), (57.8, 147.6, 0.98, 0.2)), 7.6, 9.6)
TANG = ((58.7, 140, 75.4, 138.4, 12.75, 8.8), (57.4, 133, 73.0, 125.6, 13.05, 8.0), (54, 127.2, 66.4, 115.6, 13.4, 7.0), (47.6, 122.6, 56.4, 109.6, 13.9, 6.6),
        (38, 119.2, 45, 105.8, 14.5, 6.2), (28, 115.8, 35.6, 102.6, 15.1, 5.8), (18.4, 112.7, 27, 100, F, 5.6), (12.6, 109.6, 23, 97.6, F, 5.4),
        (9.5, 104.6, 21.2, 95.4, F, 5.2), (8.25, 98, 20.6, 92.4, F, 5.0), (8.7, 89.6, 20.8, 87.6, F, 4.8), (10.2, 80, 21.8, 79.4, F, 4.6),
        (12.2, TOP_ROW, 23.4, 70.7, F, 4.5))
HOLE = ((250, 119.4, 9.6, 0.7, 0.8), (260, 119.4, 9.6, 0.7, 0.8), (270, 119.5, 9.6, 0.7, 0.8), (279.6, 120.4, 9.2, 0.7, 0.8), (287, 123.2, 8.4, 0.8, 1.0),
        (293.6, 128, 7.3, 0.9, 1.2), (298.4, 134.4, 6.5, 1.0, 1.4), (301.2, 142, W, 1.1, 1.6), (302.2, 150, W, 1.2, 1.8), (301, 158.6, W, 1.2, 1.8),
        (297.6, 166.8, W, 1.2, 1.8), (292.4, 173.8, W, 1.2, 1.8), (285.6, 179.2, W, 1.2, 1.8), (277.6, 182.6, W, 1.2, 1.8), (269, 183.8, W, 1.2, 1.8),
        (260.6, 182.8, W, 1.2, 1.8), (253, 179.2, W, 1.2, 1.8), (246, 175.8, W, 1.2, 1.8), (237, 177.4, W, 1.2, 1.8), (227, 179.9, W, 1.2, 1.8),
        (215, 181.2, W, 1.2, 1.8), (204, 180.6, W, 1.2, 1.8), (195.6, 178.4, 6.6, 1.2, 1.8), (189, 175, 7.6, 1.3, 1.9), (184.8, 170, 8.6, 1.5, 2.1),
        (183, 163.4, 9.2, 1.7, 2.4), (183.2, 155.6, 9.4, 1.8, 2.6), (184.6, 147, 9.4, 1.8, 2.6), (186.6, 138, 9.5, 1.7, 2.4), (190, 130.6, 9.7, 1.4, 1.8),
        (195.6, 125, 9.8, 1.0, 1.2), (204, 121.6, 9.8, 0.8, 0.9), (214, 119.8, 9.6, 0.7, 0.8), (229, 119.4, 9.6, 0.7, 0.8))

# lines the sides bend along: (column, row, half width in mm)
FLAT = tuple((c, r, F) for c, r in ((341.2, 101.8), (320, 102), (290, 102), (260, 102), (230, 102), (204, 102), (186, 102.6), (168, 104), (150, 105.2), (130, 106.2),
                                    (110, 107), (90, 107), (72, 105.4)))
# the hollow for the thumb and the ridge under it, down to the back of the trigger guard
SHELF = ((92, 118, 14.2), (112, 116.4, 14.1), (134, 114.4, 14.0), (156, 112.8, 13.8), (174, 113, 13.4), (186, 116.4, 12.2))
HOLLOW = ((86, 133, 12.6), (106, 134, 12.2), (128, 131, 11.9), (150, 128, 11.8), (168, 128, 11.8), (177, 133, 11.5))
RIDGE = ((88, 160, 13.2), (104, 156, 13.3), (122, 150, 13.1), (142, 144.4, 12.5), (160, 143.6, 12.2), (173, 147, 11.6))
SIDES = tuple(tuple((c, r + (c - c0) * -0.04, _handle(r + (c - c0) * -0.04)) for c in (c0, c0 + (c1 - c0) / 3, c0 + (c1 - c0) * 2 / 3, c1)) for r, c0, c1 in
              ((181, 74, 150), (203, 66, 138), (225, 58, 135), (247, 51, 128), (271, 45, 120), (297, 40, 113)))

# the dust cover's two layers, each a half section of (half width in mm, row), with the column its front ends at on each row
UPPER = ((8.6, TOP_ROW), (13.5, TOP_ROW), (13.5, 79.8), (11.2, 88.4))
UPPER_END = {TOP_ROW: 492.6, 79.8: 489.4, 88.4: 488.0}
LOWER = ((11.0, 87), (11.0, 96.8), (9.4, 102.2), (10.2, 102.8), (8.2, 108.4))
LOWER_END = {87: 460.8, 96.8: 459.4, 102.2: 458.4, 102.8: 458.2, 108.4: 456.8}
RAIL = (15.0, 491.4, 66.2, 8.2)  # the rib the slide runs on: columns, top row, half width in mm

WELL_HALF = 10.4
PIN_SINK, PIN_ROOM = 1.3, 2.95
BOSSES = ((frame.TRIGGER_PIN, 3.7), (frame.FRONT_PIN, 3.5))
STOP_ROOM = ((126, 75.6, 1.4), (151, 75.6, 1.4), (151, 99.4, 1.4), (126, 99.4, 1.4))
STOP_FLOOR = 13.2
TAKEDOWN_ROOM = ((289.4, 77.4, 2.6), (338.4, 77.4, 0.8), (338.4, 92.4, 0.8), (289.4, 92.4, 2.6))
TAKEDOWN_FLOOR = 13.2
CATCH_ROOM = ((156.0, 167.2), (188.4, 168.2), (188.4, 184.8), (156.0, 183.8))
CATCH_ROOM_HALF = 9.0
TRIGGER_SLOT = ((205, 98), (232, 98), (232, 124), (205, 124))
TRIGGER_SLOT_HALF = 4.6


def _body(bm):
    points = [*TOP, *FRONT, *curve([*GUARD, *STRAP]), *FOOT, *curve([*HEEL, *BACK, *TANG])]
    # a line just inside the straps' rounding keeps the shading of the flat sides even
    line = [(c1 + (c1 - c) * 0.2, r1 + (r1 - r) * 0.2, _handle(r1 + (r1 - r) * 0.2)) for c, r, c1, r1, *_ in BACK[:-2]]
    front = [(c1 + (c1 - c) * 0.2, r1 + (r1 - r) * 0.2, _handle(r1 + (r1 - r) * 0.2)) for c, r, c1, r1, *_ in _strap(FRONT_STRAP[1:-1], 7.4, 11.0)]
    RELIEF.both(bm, [RELIEF.edge(points, 3), RELIEF.edge(curve(HOLE), 2, -1.0)], [FLAT, SHELF, HOLLOW, RIDGE, line, front, *SIDES])


def _layer(half, ends, back):
    def build(bm):
        ring = [(x, r) for x, r in half] + [(-x, r) for x, r in reversed(half)]
        mesh.loft(bm, [[(mm(x), Y(back), Z(r)) for x, r in ring], [(mm(x), Y(ends[r]), Z(r)) for x, r in ring]])
    return build


def _rail(bm):
    c0, c1, row, half = RAIL
    mesh.box(bm, (-mm(half), Y(c1), Z(PARTING + 4)), (mm(half), Y(c0), Z(row)))


def _bosses(bm):
    for at, r in BOSSES:
        mesh.lathe(bm, [(0.0, mm(r)), (mm(2 * F + 0.0), mm(r)), (mm(2 * F + 0.3), mm(r - 0.3))], (-mm(F + 0.15), *at), (1, 0, 0), 18)


def _trough(bm):
    """The bed the barrel lies in, seen when the slide is back."""
    r, z = mm(6.0), Z(60)
    arc = [(r * math.cos(a), z - r * math.sin(a)) for a in (math.pi * k / 10 for k in range(11))]
    mesh.extrude_y(bm, [(r, Z(40))] + arc + [(-r, Z(40))], Y(480), Y(196))


def _well(bm):
    half = mm(WELL_HALF)
    magazine.body(bm, COLUMN, [(Z(row), half, -gap, -gap, mm(3.6), mm(2.6)) for row, gap in ((352, mm(0.45)), (90, mm(0.45)), (80, mm(0.03)), (50, mm(0.03)))])


def _trigger_slot(bm):
    mesh.prism(bm, [P(*p) for p in TRIGGER_SLOT], -mm(TRIGGER_SLOT_HALF), mm(TRIGGER_SLOT_HALF))


def _pin_rooms(bm):
    for at in (frame.TRIGGER_PIN, frame.FRONT_PIN, *frame.REAR_PINS):
        for s in (1, -1):
            mesh.lathe(bm, [(0.0, mm(PIN_ROOM - 0.35)), (mm(PIN_SINK), mm(PIN_ROOM)), (mm(5), mm(PIN_ROOM))], (s * mm(F + 0.15 - PIN_SINK), *at), (s, 0, 0), 14)
    for s in (1, -1):
        mesh.lathe(bm, [(0.0, mm(1.75)), (mm(5), mm(1.75))], (s * mm(F - PIN_SINK), *frame.MIDDLE_PIN), (s, 0, 0), 14)


def _control_rooms(bm):
    for points, floor in ((STOP_ROOM, STOP_FLOOR), (TAKEDOWN_ROOM, TAKEDOWN_FLOOR)):
        mesh.prism(bm, mesh.fillet(outline(points), 0.0, 4), mm(floor), mm(24))


def _catch_room(bm):
    for s in (1, -1):
        mesh.prism(bm, [P(*p) for p in CATCH_ROOM], *sorted((s * mm(CATCH_ROOM_HALF), s * mm(24))))


def _crease(me, angle):
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.dissolve_degenerate(bm, dist=mm(0.05), edges=bm.edges)
    for e in bm.edges:
        e.smooth = e.is_manifold and e.calc_face_angle(math.pi) < math.radians(angle)
    bm.to_mesh(me)
    bm.free()


def build():
    whole = fuse(_body, _layer(UPPER, UPPER_END, 335), _layer(LOWER, LOWER_END, 330), _rail, _bosses)
    body = made("Frame", whole, shading.FRAME, 0.25, angle=TURNED, segments=1)
    for cut in (_trough, _well, _trigger_slot, _pin_rooms, _control_rooms, _catch_room):
        fine_cut(body, cut)
    _crease(body.data, 38)
