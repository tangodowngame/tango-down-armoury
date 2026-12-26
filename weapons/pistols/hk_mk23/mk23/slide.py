"""The slide: a wide body with a long panel let into each side of its front half."""
import math

import bpy

from weapon_kit import mesh
from weapon_kit.pistol import attach, fine_cut, fuse, sights

from . import frame, shading
from .frame import P, Y, Z, made, mm, outline

TOP, FLAT_TOP, FOOT_EDGE, FOOT = 32.2, 54.2, 105.0, 111.5
TOP_HALF, HALF, FOOT_HALF, PANEL = 7.2, frame.SLIDE_HALF, 13.2, frame.PANEL_HALF
# (row, column of the rear end)
REAR = ((TOP, 654.5), (36, 657), (41, 659.6), (49, 662), (FLAT_TOP, 664), (83, 675), (92, 679), (FOOT_EDGE, 683), (FOOT, 681))

# the panel's edge at the slide's side and on its own floor: (column, row)
PANEL_OUT = ((30, 89.5), (404, 89.5), (411, 88.6), (418, 86.4), (425, 82.5), (425, 20), (30, 20))
PANEL_IN = ((30, 83), (400, 83), (404.5, 82.6), (409, 81.6), (413, 79.5), (413, 20), (30, 20))

# the corners taken off the front: half width in mm at the front, and the column where it ends
NOSE_HALF, NOSE_END = 11.4, 67.0

PORT = (330.0, 414.5)
PORT_LEFT, PORT_RIGHT = 43.0, 64.0
BREECH_COL = 424.6
CHANNEL_ROW, CHANNEL_HALF = 97.0, mm(8.6)
MUZZLE_ROOM, ROD_ROOM = mm(8.1), mm(3.7)

SERRATIONS = tuple(517.0 + 14.45 * i for i in range(10))
SERRATION_LEAN = 17.0 / 57.0
LAND, GROOVE = 0.25, 0.95
STOP_NOTCH = (301.0, 328.0, 104.5)

FRONT_BOSS = ((46.4, 34, 0), (46.4, 24.6, 0.2), (56.2, 24.6, 0.2), (56.2, 34, 0))
FRONT_RAMP = ((81.2, 34, 0), (81.2, 25.3, 0), (87, 28.4, 0), (93, 31, 0), (99, 32.6, 0), (99, 34, 0))
REAR_RAMP = ((555, 34, 0), (555, 32.8, 0), (567, 29.4, 0), (578, 25.9, 0), (583.6, 23.6, 0), (583.6, 34, 0))
REAR_BOSS = ((634.5, 34, 0), (634.5, 24.4, 0.2), (650.5, 24.4, 0.3), (652.8, 34, 0))
FRONT_SIGHT = ((57.4, 33.5, 0), (57.4, 24.0, 0), (53.4, 24.0, 0), (59, 12, 0.3), (80, 11.8, 0.3), (80, 33.5, 0))
FRONT_SIGHT_HALF = mm(1.9)
FRONT_FOOT = ((57.4, 33.5, 0), (57.4, 25.4, 0.2), (80, 25.4, 0.2), (80, 33.5, 0))
# the rear sight's side view, its half width falling from the foot to the top
REAR_SIGHT = ((585, 33.5), (585, 21.8), (603.5, 21), (609.8, 9.2), (628.6, 9), (629.4, 21), (633, 25.6), (633, 33.5))
REAR_SIGHT_HALF = (8.2, 7.0)
NOTCH_HALF, NOTCH_ROW = mm(1.75), 15.2
SIGHT_HOLES = (P(67.5, 20), P(619, 17.5))


def _half_at(row):
    """Half the slide's width on the slope from its flat top to its side."""
    return TOP_HALF + (HALF - TOP_HALF) * (row - TOP) / (FLAT_TOP - TOP)


def _body(bm):
    def x(row):
        if row <= FLAT_TOP:
            return _half_at(row)
        return HALF if row <= FOOT_EDGE else FOOT_HALF
    right = [(mm(x(r)), r, c) for r, c in REAR]
    whole = right + [(-h, r, c) for h, r, c in reversed(right)]
    front, rear = mesh.loft(bm, [[(h, Y(frame.NOSE_COL), Z(r)) for h, r, _ in whole], [(h, Y(c), Z(r)) for h, r, c in whole]],
                            cap=False)
    bm.faces.new(front[::-1]).smooth = True
    for i in range(len(right) - 1):  # the rear is bent, so it is closed row by row
        bm.faces.new((rear[i], rear[i + 1], rear[-2 - i], rear[-1 - i])).smooth = True


def _boss(points, half):
    """The raised part of the slide before or behind a sight, made with the sight and let into the slide."""
    return lambda bm: mesh.slab(bm, outline(points), -mm(half), mm(half), 0.0)


def _panels(bm):
    for s in (1, -1):
        far = [(o[0] + (o[0] - i[0]) * 1.5, o[1] + (o[1] - i[1]) * 1.5) for o, i in zip(PANEL_OUT, PANEL_IN)]
        mesh.loft(bm, [[(s * mm(x), *P(*p)) for p in ring]
                       for x, ring in ((PANEL, PANEL_IN), (HALF, PANEL_OUT), (HALF + 1.5 * (HALF - PANEL), far))])


def _nose(bm):
    """The front corners, taken off square to the top."""
    y0, y1 = Y(frame.NOSE_COL), Y(NOSE_END)
    lean = mm(HALF - NOSE_HALF) / (y1 - y0)
    d = mm(2)
    for s in (1, -1):
        plan = [(mm(NOSE_HALF) - d * lean, y0 - d), (mm(HALF) + d * lean, y1 + d), (mm(HALF) + mm(4), y0 - d)]
        mesh.loft(bm, [[(s * x, y, Z(r)) for x, y in plan] for r in (120, 20)])


def _barrel_room(bm):
    """Round at the muzzle, and high behind it because the hood drops only a little as it opens."""
    r, z = MUZZLE_ROOM, frame.BORE_Z
    front = Y(frame.NOSE_COL)
    mesh.lathe(bm, [(-mm(1), r + mm(1.5)), (mm(0.5), r), (Y(120) - front, r)], (0, front, z), (0, 1, 0), 28)


def _channel_front(bm):
    r, z = MUZZLE_ROOM + mm(0.3), frame.BORE_Z
    arch = [(r * math.cos(math.pi * k / 12), z + r * math.sin(math.pi * k / 12)) for k in range(13)]
    mesh.extrude_y(bm, [(r, Z(125))] + arch + [(-r, Z(125))], Y(78), Y(200))


def _hood_room(bm):
    half = [(mm(10.0), Z(125)), (mm(10.0), Z(47.5)), (mm(8.35), Z(39.6))]
    mesh.extrude_y(bm, half + [(-x, z) for x, z in reversed(half)], Y(170), Y(BREECH_COL))


def _rod_room(bm):
    mesh.cylinder(bm, (0, Y(30), frame.ROD_Z), (0, Y(100), frame.ROD_Z), ROD_ROOM, 18)


def _port(bm):
    c0, c1 = (Y(c) for c in PORT)
    left, right = mm(_half_at(PORT_LEFT)), mm(16)
    foot = Z(PORT_RIGHT)
    mesh.loft(bm, [[(left, y, Z(PORT_LEFT)), (left, y, Z(15)), (-right, y, Z(15)), (-right, y, foot), (-mm(7), y, foot),
                    (-mm(7), y, Z(PORT_LEFT))] for y in (c0, c1)])


def _channel(bm):
    mesh.box(bm, (-CHANNEL_HALF, Y(BREECH_COL - 4), Z(125)), (CHANNEL_HALF, Y(640), Z(CHANNEL_ROW)))


def _hammer_slot(bm):
    mesh.box(bm, (-mm(4.9), Y(642), Z(125)), (mm(4.9), Y(700), Z(47.5)))


def _track(bm):
    """The groove the cocked hammer lies in while the slide runs back over it."""
    mesh.box(bm, (-mm(4.7), Y(500), Z(125)), (mm(4.7), Y(700), Z(90)))


def _stop_notch(bm):
    c0, c1, row = STOP_NOTCH
    mesh.box(bm, (mm(9.5), Y(c0), Z(125)), (mm(20), Y(c1), Z(row)))


def _serrations(bm):
    """One cutter a side: a shallow bed with a deep, narrow groove in front of each land."""
    c = SERRATIONS
    line = [(c[0], LAND)]
    for at in c[1:]:
        line += [(at - 1.4, LAND), (at + 0.5, GROOVE), (at + 1.5, GROOVE * 0.9)]
        line += [(at + 2.6, LAND)] if at != c[-1] else [(at + 2.6, -0.6)]
    line += [(c[0], -0.6)]
    for s in (1, -1):
        mesh.loft(bm, [[(s * mm(HALF - deep), *P(col + (row - 54) * SERRATION_LEAN, row)) for col, deep in line]
                       for row in (30, 109.8)])


def _extractor(bm):
    """The gap round the extractor, on the right behind the port."""
    y0, y1, top, foot, gap = Y(PORT[1] - 1), Y(474), Z(57), Z(69), mm(0.35)
    mesh.prism(bm, [(y0, top), (y1, top), (y1, foot), (y0, foot), (y0, foot + gap), (y1 - gap, foot + gap),
                    (y1 - gap, top - gap), (y0, top - gap)], -mm(20), -mm(HALF - 0.8))


def _pin_hole(bm):
    mesh.cylinder(bm, (0, Y(BREECH_COL - 4), frame.BORE_Z), (0, Y(BREECH_COL + 8), frame.BORE_Z), mm(1.1), 8)


def _rear_sight(bm):
    rows = [r for _, r in REAR_SIGHT]
    low, high = max(rows), min(rows)

    def half(row):
        foot, top = REAR_SIGHT_HALF
        return mm(foot + (top - foot) * (low - row) / (low - high))
    mesh.loft(bm, [[(s * half(r), *P(c, r)) for c, r in REAR_SIGHT] for s in (1, -1)])


def _notch(bm):
    sights.notch(bm, Y(560), Y(660), Z(NOTCH_ROW), NOTCH_HALF, Z(0))


def _front_sight(bm):
    sights.block(bm, outline(FRONT_SIGHT), FRONT_SIGHT_HALF, mm(0.2))


def _front_foot(bm):
    mesh.slab(bm, outline(FRONT_FOOT), -mm(4.9), mm(4.9), 0.0)


def _side_holes(at, x):
    def build(bm):
        y, z = at
        for s in (1, -1):
            mesh.cylinder(bm, (s * mm(x - 0.7), y, z), (s * mm(x + 3), y, z), mm(0.85), 12)
    return build


def build():
    slide = made("Slide", _body, shading.SLIDE, 0.3, angle=24, segments=1, merge=mm(0.05), cut=_port,
                 first=(_panels, _nose, _channel, _track, _hammer_slot, _channel_front, _hood_room))
    for cut in (_barrel_room, _rod_room, _stop_notch, _serrations, _extractor, _pin_hole):
        fine_cut(slide, cut)
    rear = made("RearSight", fuse(_rear_sight, _boss(REAR_RAMP, 6.3), _boss(REAR_BOSS, 6.3)), shading.SLIDE, 0.25, angle=30, segments=1, cut=_notch)
    front = made("FrontSight", fuse(_front_foot, _front_sight, _boss(FRONT_BOSS, 4.9), _boss(FRONT_RAMP, 4.9)), shading.SLIDE, 0.2, angle=30, segments=1)
    for sight, at, x in ((rear, SIGHT_HOLES[1], 7.4), (front, SIGHT_HOLES[0], 1.9)):
        fine_cut(sight, _side_holes(at, x))
        attach(sight, slide)
    return bpy.data.objects[slide.name]
