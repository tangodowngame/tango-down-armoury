"""The slide with its stepped nose, front sight and extractor, and the rear sight in its dovetail."""
import math

import bpy

from weapon_kit import mesh
from weapon_kit.pistol import TURNED, attach, controls, fine_cut, fuse, sights

from . import frame, shading
from .frame import FACE_COL, HOUSING_HALF, HOUSING_R, NOSE_HALF, P, Y, Z, left, made, mm, outline, px

HALF, FOOT = frame.SLIDE_HALF, frame.SLIDE_FOOT
STEP = (950.0, 970.0)
ARCH_R = 14.86
ARCH_STEPS = 6
MM = 1 / px(1000)  # picture columns in a millimetre

# where the slide begins and ends at each row, and how far its edges are rounded over there, in mm
REAR = ((88, 182), (106, 170), (119, 162), (156, 152), (181, 148.6), (208, 146))
REAR_ROUND = (2.1, 2.3)

# the upper edge of the hollow below the nose's flats (column, row, half width at its foot in mm)
LEDGE = ((948, 205.5, 9.8), (970, 184.2, 9.75), (977, 180.2, 8.9),
         (988, 177.2, 7.7), (1000, 176.4, HOUSING_HALF), (1240, 176.8, HOUSING_HALF))
HOLLOW = 23.0  # rows

PORT = ((frame.BREECH_COL, 148), (frame.BREECH_COL, 118), (529, 109), (533.5, 101.5), (541, 96), (550, 92.5), (550, 70), (676, 70), (676, 94.5), (684, 98.5),
        (690, 106), (693.5, 116), (694, 131), (690.5, 143), (683, 153), (672, 161), (659, 165.8), (554, 165), (543, 160.5), (533, 155.5))
PORT_LEFT = -mm(0.3)

BREECH_FACE = frame.BREECH_Y + mm(0.12)
ROOM_R, ROOM_DROP = mm(8.5), mm(1.2)
MUZZLE_ROOM = mm(6.85)
CHANNEL_ROW, CHANNEL_HALF = 178.0, mm(8.0)
TRACK_ROW, TRACK_HALF = 158.0, mm(4.25)

EXTRACTOR = ((363.5, 136.5), (519, 138.5), (519, 152), (363.5, 150.5))
SERRATIONS = tuple(474.0 - 9.05 * i for i in range(23))
SERRATION_LEAN = 14.5 / 96.0
SERRATION_ROWS = (119, 220)
TAKEDOWN_NOTCH = ((425, 122), (425, 114.5), (432, 107), (439, 100.5), (443.5, 98.4), (447.5, 99.2), (449.8, 103), (449, 109), (445.5, 114.5), (445.5, 122))
SAFETY_NOTCH = tuple((c + 154, r) for c, r in TAKEDOWN_NOTCH)

FRONT_BLADE = ((1137.5, 96, 0), (1140.5, 68, 0), (1168, 70, 0), (1184, 77, 0), (1188.5, 88.5, 0),
               (1176, 89, 0), (1176, 96, 0))
FRONT_FOOT = ((1137.5, 97, 0), (1137.5, 86.8, 0), (1178.5, 86.8, 0), (1178.5, 97, 0))
FRONT_HALF, FRONT_FOOT_HALF = mm(1.6), mm(5.0)
REAR_SIGHT = ((211.5, 109, 0), (211.5, 106.5, 0), (222.5, 89, 0.3), (223.5, 72, 0.2), (244.5, 72.7, 0.2), (265.5, 105.5, 0), (265.5, 109, 0))
REAR_SIGHT_HALF = mm(7.5)
NOTCH_HALF, NOTCH_ROW = mm(1.6), 86.0


def _top(col):
    """The row of the slide's top line, which falls slowly to the muzzle."""
    return 88.5 + 0.0109 * (col - 200)


def _section(col, half, drop=0.0):
    """(x, z) round the slide at a column, from its left foot over the arch to the right one."""
    r = ARCH_R - drop
    centre = Z(_top(col)) - mm(ARCH_R)
    a0 = math.asin(half / r)
    arch = [(mm(r * math.sin(a)), centre + mm(r * math.cos(a)))
            for a in (a0 - a0 * k / ARCH_STEPS for k in range(2 * ARCH_STEPS + 1))]
    return [(mm(half), Z(FOOT))] + arch + [(-mm(half), Z(FOOT))]


def _rear_col(z):
    row = 400 - z / px(1)
    for (r0, c0), (r1, c1) in zip(REAR, REAR[1:]):
        if row <= r1 or r1 == REAR[-1][0]:
            return c0 + (c1 - c0) * (row - r0) / (r1 - r0)


def _body(bm):
    """The rear is rounded over in side view and in plan; the flats step in to the nose."""
    along, across = REAR_ROUND
    rings = []
    for k in range(3):
        a = math.pi / 2 * k / 2
        ring = _section(190, HALF - across * (1 - math.sin(a)), 0.3 * (1 - math.sin(a)))
        rings.append([(x, Y(_rear_col(z) + along * MM * (1 - math.cos(a))), z) for x, z in ring])
    s0, s1 = STEP
    rings.append([(x, Y(s0), z) for x, z in _section(s0, HALF)])
    depth = HALF - NOSE_HALF
    for t in (0.15, 0.5, 1.0):  # a hollow corner
        half = NOSE_HALF + depth * (1 - math.sqrt(1 - (1 - t) ** 2)) * 0.92
        rings.append([(x, Y(s0 + 1 + (s1 - s0 - 1) * t), z) for x, z in _section(s0 + (s1 - s0) * t, half)])
    for back, inset in ((6, 0.0), (2.5, 0.25), (0, 0.8)):
        col = FACE_COL - back
        rings.append([(x, Y(col), z) for x, z in _section(col, NOSE_HALF - inset, inset * 1.3)])
    loops = mesh.loft(bm, rings, cap=False)
    _close(bm, loops[0], -1)
    bm.faces.new(loops[-1]).smooth = True


def _close(bm, loop, way):
    """Closes the rear straight across, row by row, because its outline is not flat."""
    n = len(loop)
    for i in range(n // 2 - 1):
        bm.faces.new((loop[i], loop[i + 1], loop[n - 2 - i], loop[n - 1 - i])[::way]).smooth = True
    bm.faces.new((loop[n // 2 - 1], loop[n // 2], loop[n // 2 + 1])[::way]).smooth = True


def _housing(bm):
    """The recoil spring's housing below the nose, round underneath. It narrows behind its flats, where it slides into the frame."""
    rings = []
    for col, inset, most in ((930, 0.0, 8.6), (973.5, 0.0, 8.6), (975, 0.0, HOUSING_R), (FACE_COL - 5, 0.0, HOUSING_R), (FACE_COL - 2, 0.25, HOUSING_R),
                             (FACE_COL + 0.4, 0.8, HOUSING_R)):
        r = mm(HOUSING_R - inset)
        arc = [(r * math.cos(a), frame.SPRING_Z + r * math.sin(a)) for a in (-math.pi * k / 12 for k in range(13))]
        rings.append([(max(-mm(most), min(mm(most), x)), Y(col), z) for x, z in [(r, Z(200))] + arc + [(-r, Z(200))]])
    mesh.loft(bm, rings)


def _collar(bm):
    """The domed face round the barrel."""
    y0 = Y(FACE_COL - 12)
    mesh.lathe(bm, [(y0 - Y(FACE_COL - 3), mm(8.35)), (y0 - Y(FACE_COL + 4.0), mm(7.85)),
                    (y0 - Y(FACE_COL + 6.2), mm(7.0))], (0, y0, frame.BORE_Z), (0, -1, 0), 24)


def _front_sight(bm):
    mesh.slab(bm, outline(FRONT_BLADE), -FRONT_HALF, FRONT_HALF, 0.0, segs=2)


def _front_foot(bm):
    mesh.slab(bm, outline(FRONT_FOOT), -FRONT_FOOT_HALF, FRONT_FOOT_HALF, 0.0)


def _hollow(side):
    """The hollow under the flats of the nose, down to the housing's own flats."""
    def build(bm):
        rings = []
        for col, row, foot in LEDGE:
            deep = NOSE_HALF + 0.12 - foot
            ring = [(13.0, row), (NOSE_HALF + 0.12, row)]
            for k in range(1, 4):
                a = math.pi / 2 * k / 3
                ring.append((foot + max(deep, 0.02) * (1 - math.sin(a)), row + HOLLOW * (1 - math.cos(a))))
            ring += [(foot, 262 if foot > 9.7 else 300), (13.0, 262 if foot > 9.7 else 300)]
            rings.append([(side * mm(x), Y(col), Z(r)) for x, r in ring])
        mesh.loft(bm, rings)
    return build


def _port(bm):
    mesh.prism(bm, [(Y(c), Z(r)) for c, r in PORT], -mm(20), PORT_LEFT)


def _room(bm):
    """Room for the barrel, whose rear drops as the slide comes back over it."""
    z = frame.BORE_Z - ROOM_DROP
    arch = [(ROOM_R * math.cos(math.pi * k / 12), z + ROOM_R * math.sin(math.pi * k / 12)) for k in range(13)]
    mesh.extrude_y(bm, [(ROOM_R, Z(FOOT + 20))] + arch + [(-ROOM_R, Z(FOOT + 20))], Y(966), BREECH_FACE)


def _hood_room(bm):
    r = mm(8.75)
    arch = [(r * math.cos(math.pi * k / 10), frame.BORE_Z + r * math.sin(math.pi * k / 10)) for k in range(11)]
    mesh.extrude_y(bm, [(r, Z(190))] + arch + [(-r, Z(190))], Y(708), BREECH_FACE)


def _muzzle_room(bm):
    front = Y(FACE_COL + 6.2)
    mesh.lathe(bm, [(-mm(1), MUZZLE_ROOM + mm(1.2)), (mm(0.2), MUZZLE_ROOM), (Y(955) - front, MUZZLE_ROOM)],
               (0, front, frame.BORE_Z), (0, 1, 0), 20)


def _tilt_room(bm):
    """Room under the barrel, whose rear hangs lower while the slide is open."""
    z = frame.BORE_Z - mm(0.95)
    mesh.cylinder(bm, (0, Y(1150), z), (0, Y(940), z), mm(6.65), 12)


def _spring_room(bm):
    y0 = Y(1230)
    mesh.lathe(bm, [(0.0, mm(2.7)), (Y(1186) - y0, mm(2.7)), (Y(1186) - y0, mm(5.6)), (Y(900) - y0, mm(5.6))], (0, y0, frame.SPRING_Z), (0, 1, 0), 12)


def _channel(bm):
    mesh.box(bm, (-CHANNEL_HALF, Y(BREECH_BACK), Z(230)), (CHANNEL_HALF, Y(176), Z(CHANNEL_ROW)))


BREECH_BACK = 545.0


def _track(bm):
    """The groove the hammer lies in, open at the back."""
    mesh.prism(bm, [(Y(c), Z(r)) for c, r in ((470, 230), (470, TRACK_ROW), (180.5, TRACK_ROW), (180.5, 60), (120, 60), (120, 230))],
               -TRACK_HALF, TRACK_HALF)


def _notches(bm):
    for pts in (TAKEDOWN_NOTCH, SAFETY_NOTCH):
        mesh.prism(bm, [left(*p) for p in pts], mm(9.6), mm(14))


def _pin_holes(bm):
    y, z = P(374, 171)
    for side in (1, -1):
        mesh.cylinder(bm, (side * mm(HALF - 1.6), y, z), (side * mm(HALF + 2), y, z), mm(0.95), 12)
    y = Y(444)
    mesh.cylinder(bm, (-mm(2.6), y, Z(100)), (-mm(2.6), y, Z(70)), mm(0.9), 10)
    mesh.cylinder(bm, (0, frame.BREECH_Y - mm(1), frame.BORE_Z), (0, Y(505), frame.BORE_Z), mm(1.1), 8)


def _serrations(bm):
    deep, out = mm(HALF - 0.55), mm(HALF + 0.3)
    r0, r1 = SERRATION_ROWS
    for side in (1, -1):
        for col in SERRATIONS:
            rings = []
            for row in (r0, r1):
                y, z = P(col - (row - r0) * SERRATION_LEAN, row)
                rings.append([(side * out, y - mm(0.62), z), (side * out, y + mm(0.62), z), (side * deep, y + mm(0.2), z)])
            mesh.loft(bm, rings)


def _extractor_room(bm):
    (c0, r0), (c1, r1), (_, r2), (_, r3) = EXTRACTOR
    g = 2.2
    mesh.prism(bm, [P(c0 - g, r0 - g), P(c1 + 12, r1 - g), P(c1 + 12, r2 + g), P(c0 - g, r3 + g)], -mm(20), -mm(HALF - 1.5))


def _extractor(bm):
    """A long bar with a rounded face."""
    controls.side_slab(bm, outline([(c, r, 0.5) for c, r in EXTRACTOR]), -1, mm(HALF - 2.4), mm(HALF + 0.35), mm(0.9), steps=1)


def _rear_sight(bm):
    sights.block(bm, outline(REAR_SIGHT), REAR_SIGHT_HALF, mm(0.25))


def _notch(bm):
    sights.notch(bm, Y(280), Y(190), Z(NOTCH_ROW), NOTCH_HALF, Z(40))


def build():
    slide = made("Slide", fuse(_body, _housing, _collar, _front_foot, _front_sight), shading.SLIDE, 0.25, angle=52, segments=1,
                 merge=mm(0.05), first=(_hollow(1), _hollow(-1), _channel, _room, _hood_room), cut=_port)
    for cut in (_track, _muzzle_room, _tilt_room, _spring_room, _notches, _extractor_room, _pin_holes, _serrations):
        fine_cut(slide, cut)
    attach(made("RearSight", _rear_sight, shading.SLIDE, 0.2, angle=TURNED, sharp=35, segments=1, cut=_notch), slide)
    attach(made("Extractor", _extractor, shading.STEEL, 0.2, angle=TURNED, segments=1), slide)
    return bpy.data.objects[slide.name]
