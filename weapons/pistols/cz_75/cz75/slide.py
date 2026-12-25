"""The slide, low between the frame's rails, with its full-height nose and its sights."""
import math

import bpy
import numpy as np

from weapon_kit import mesh
from weapon_kit.pistol import attach, controls, fine_cut, sights

from . import frame, shading
from .frame import P, Y, Z, made, mm

# rows of the levelled picture
TOP, STEP, SLOPE_TOP = 61.5, 64.5, 70.5
TOP_HALF, SLOPE_HALF = 4.4, 4.9
FLAT_TOP, FOOT = 121.5, 255.0
LEDGE, NOSE_CREASE, NOSE_FOOT = 201.0, 220.5, 367.0
MAIN, NOSE, TUNNEL = (frame.SLIDE_HALF * 1000, frame.NOSE_HALF * 1000, frame.TUNNEL_HALF * 1000)
NOSE_END = 370.0
# (column, half width in mm) where the nose widens to the rest of the slide
SHOULDER = ((318, NOSE), (327, 8.85), (336, 9.45), (347, 10.4), (357, MAIN))

# where the slide begins and ends at each row, and how far its edges are rounded over there:
# (row, column, along in mm, across in mm)
FRONT = ((61.5, 62, 0.6, 0.4), (70, 49, 1.6, 0.8), (80, 37, 2.4, 1.2), (99, 26, 3.0, 1.5), (118, 22, 1.8, 0.9), (140, 20, 0.5, 0.5),
         (200, 20, 0.4, 0.4), (221, 25, 0.5, 0.5), (243, 30, 0.6, 0.6), (270, 31, 0.6, 0.6), (310, 32, 0.6, 0.6), (330, 34, 0.7, 0.7),
         (345, 38, 0.8, 0.8), (357, 47, 0.8, 0.8), (367, 63, 0.6, 0.4))
REAR = ((61.5, 1730, 0.9, 0.15), (73, 1745, 1.2, 0.5), (91, 1760, 1.8, 1.4), (108, 1769, 2.6, 2.2), (121.5, 1776, 2.7, 2.4),
        (147, 1786, 2.7, 2.4), (167, 1792.5, 2.7, 2.4), (190, 1794.5, 2.7, 2.4), (255, 1793, 2.7, 2.4))
ROUND = 3

PORT = ((836, 40, 0), (836, 58, 0), (838, 128, 0), (850, 149, 2.2), (1164, 149, 2.2), (1164, 40, 0))
PORT_LEFT = mm(4.2)
BREECH_COL = 1165.0
CAVITY = (872, 75.5, mm(9.1))
CHANNEL_ROW, CHANNEL_HALF = 223.0, mm(7.9)
TRACK_ROW, TRACK_HALF, SLOT_HALF = 190.0, mm(3.85), mm(3.95)
BARREL_ROOM = mm(7.2)

SERRATIONS = tuple(1340.0 + 18.13 * i for i in range(16))
SERRATION_LEAN = 32.0 / 95.0
ROLL_PIN = P(1480, 133)
EXTRACTOR = ((1168, 116), (1322, 116), (1322, 148), (1168, 148))

REAR_SIGHT = ((1551, 84), (1580, 5), (1621, 2), (1645, 84))
REAR_SIGHT_HALF = (mm(8.6), mm(6.6))
NOTCH_HALF, NOTCH_ROW = mm(1.6), 26.0
FRONT_SIGHT = ((44, 82, 0), (51, 65, 0), (65, 41, 0.2), (119, 37, 0.2), (129, 66, 0), (129, 82, 0))
FRONT_SIGHT_HALF = mm(1.6)
SIGHT_PIN = P(82, 90)


def _slope(half):
    """The row at which the sloping shoulder reaches a half width."""
    return SLOPE_TOP + (FLAT_TOP - SLOPE_TOP) * (half - SLOPE_HALF) / (MAIN - SLOPE_HALF)


def _section(half, nose):
    """The right half's (half width in mm, row), top to bottom."""
    top = [(TOP_HALF, TOP), (SLOPE_HALF, STEP), (SLOPE_HALF, SLOPE_TOP), (half, _slope(half))]
    top += [(half, r) for r in (165, LEDGE)]
    if not nose:
        return top + [(half, r) for r in (208, 230, 251)] + [(x, FOOT) for x in (half - 0.4, 7.2, 6.4, 5.4, 4.4, 3.2, 2.0, 1.2)]
    n = NOSE
    under = [(n, LEDGE + 0.5), (n, NOSE_CREASE), (8.05, 228), (7.72, 243), (TUNNEL, 257), (TUNNEL, 311)]
    return top + under + [(7.2, 333), (6.1, 350), (4.5, 361.5), (2.6, 367), (1.2, NOSE_FOOT)]


def _ring(section, cols, inset=None):
    inset = inset or [0.0] * len(section)
    right = [(mm(x - i), Y(c), Z(r)) for (x, r), c, i in zip(section, cols, inset)]
    return right + [(-x, y, z) for x, y, z in reversed(right)]


def _end(section, table, way, steps=ROUND):
    """The rings that round an end over, from the outermost in."""
    rows, cols, along, across = (np.array(v, float) for v in zip(*table))
    at = [[float(np.interp(r, rows, v)) for _, r in section] for v in (cols, along, across)]
    rings = []
    for k in range(steps + 1):
        a = math.pi / 2 * k / steps
        rings.append(_ring(section, [c + way * n * (1 - math.cos(a)) / frame.px(1000) for c, n in zip(at[0], at[1])],
                           [n * (1 - math.sin(a)) for n in at[2]]))
    return rings


def _body(bm):
    rings = _end(_section(NOSE, True), FRONT, 1.0, 2)
    for col, half in SHOULDER + ((NOSE_END, MAIN),):
        section = _section(half, True)
        rings.append(_ring(section, [col] * len(section)))
    main = _section(MAIN, False)
    rings.append(_ring(main, [NOSE_END + 11] * len(main)))
    rings.append(_ring(main, [1690.0] * len(main)))
    loops = mesh.loft(bm, rings + _end(main, REAR, -1.0)[::-1], cap=False)
    _close(bm, loops[0], len(main), -1)
    _close(bm, loops[-1], main.index((MAIN, 251)) + 1, 1)


def _close(bm, loop, rungs, way):
    """Closes an end straight across, row by row, because its outline is not flat."""
    faces = [(loop[i], loop[i + 1], loop[-2 - i], loop[-1 - i]) for i in range(rungs - 1)]
    if rungs < len(loop) // 2:
        faces.append(loop[rungs - 1:len(loop) - rungs + 1])
    for verts in faces:
        bm.faces.new(verts[::way]).smooth = True


def _tunnel_bore(bm):
    mesh.cylinder(bm, (0, Y(80), frame.SPRING_Z), (0, Y(410), frame.SPRING_Z), mm(4.9), 14)


def _barrel_room(bm):
    """Round at the muzzle, and deeper behind it because the breech end drops."""
    r, z = BARREL_ROOM, frame.BORE_Z
    front, rim = Y(21.5), mm(0.4)
    mesh.lathe(bm, [(-mm(1), r + rim + mm(1)), (rim, r), (Y(105) - front, r)], (0, front, z), (0, 1, 0), 28)


def _barrel_channel(bm):
    r, z = BARREL_ROOM + mm(0.35), frame.BORE_Z
    arch = [(r * math.cos(math.pi * k / 14), z + r * math.sin(math.pi * k / 14)) for k in range(15)]
    mesh.extrude_y(bm, [(r, Z(238))] + arch + [(-r, Z(238))], Y(90), Y(450))


def _block_room(bm):
    """The barrel's square breech end passes under here, dropped, as the slide comes back over it."""
    half = [(mm(8.95), Z(275)), (mm(8.95), Z(124)), (mm(6.8), Z(102)), (mm(4.35), Z(85.5))]
    mesh.extrude_y(bm, half + [(-x, z) for x, z in reversed(half)], Y(440), Y(CAVITY[0] + 4))


def _cavity(bm):
    c0, roof, h = CAVITY
    left = [(h, Z(275)), (h, Z(roof + 57)), (mm(4.3), Z(roof + 22)), (mm(4.3), Z(roof))]
    right = [(-mm(4.3), Z(roof)), (mm(2.2) - h, Z(roof + 14)), (-h, Z(roof + 34)), (-h, Z(275))]
    mesh.extrude_y(bm, left + right, Y(c0), Y(BREECH_COL))


def _port(bm):
    pts = [(Y(c), Z(r), mm(k)) for c, r, k in PORT]
    mesh.prism(bm, mesh.fillet(pts, 0.0, 4), -mm(20), PORT_LEFT)


def _channel(bm):
    mesh.box(bm, (-CHANNEL_HALF, Y(BREECH_COL - 6), Z(275)), (CHANNEL_HALF, Y(1712), Z(CHANNEL_ROW)))


def _track(bm):
    """The groove the cocked hammer lies in while the slide runs back over it."""
    mesh.box(bm, (-TRACK_HALF, Y(BREECH_COL + 30), Z(280)), (TRACK_HALF, Y(1850), Z(TRACK_ROW)))


def _hammer_slot(bm):
    mesh.box(bm, (-SLOT_HALF, Y(1741), Z(205)), (SLOT_HALF, Y(1850), Z(20)))


def _sight_scoop(bm):
    y, z = SIGHT_PIN
    for side in (1, -1):
        mesh.cylinder(bm, (side * mm(4.0), y, z), (side * mm(12), y, z), mm(2.2), 12)


def _pin_holes(bm):
    y, z = ROLL_PIN
    for side in (1, -1):
        mesh.cylinder(bm, (side * mm(9.1), y, z), (side * mm(13), y, z), mm(1.55), 10)
    mesh.cylinder(bm, (0, Y(1150), frame.BORE_Z), (0, Y(1175), frame.BORE_Z), mm(1.1), 8)


def _serrations(bm):
    deep, out = mm(MAIN - 0.55), mm(MAIN + 0.3)
    for side in (1, -1):
        for col in SERRATIONS:
            rings = []
            for row in (110, 226):
                y, z = P(col + (row - 113) * SERRATION_LEAN, row)
                rings.append([(side * out, y - mm(0.45), z), (side * out, y + mm(0.95), z), (side * deep, y + mm(0.4), z)])
            mesh.loft(bm, rings)


def _extractor(bm):
    """The gap round the extractor, on the right."""
    (c0, r0), (c1, _), (_, r1), _ = EXTRACTOR
    y0, y1, top, foot, gap = Y(c0), Y(c1), Z(r0), Z(r1), mm(0.32)
    mesh.prism(bm, [(y0, top), (y1, top), (y1, foot), (y0, foot), (y0, foot + gap), (y1 - gap, foot + gap),
                    (y1 - gap, top - gap), (y0, top - gap)], -mm(13), -mm(MAIN - 0.7))


def _rear_sight(bm):
    """Tapered from the side and from behind, its foot standing on the slide's shoulders."""
    wide, narrow = REAR_SIGHT_HALF
    a, b, c, d = (P(*p) for p in REAR_SIGHT)
    foot = P(1598, 104)[1]
    rings = []
    for t in (-0.25, 0.0, 1.0):
        y0, y1 = a[0] + (b[0] - a[0]) * max(t, 0), d[0] + (c[0] - d[0]) * max(t, 0)
        z = a[1] + (b[1] - a[1]) * t if t >= 0 else foot
        x = wide + (narrow - wide) * max(t, 0)
        bulge = mm(0.5)
        rings.append([(x, y0, z), (x + bulge, (y0 + y1) / 2, z), (x, y1, z), (-x, y1, z), (-x - bulge, (y0 + y1) / 2, z),
                      (-x, y0, z)])
    mesh.loft(bm, rings)


def _notch(bm):
    sights.notch(bm, Y(1500), Y(1700), Z(NOTCH_ROW), NOTCH_HALF, Z(-20))


def _front_sight(bm):
    sights.block(bm, frame.outline(FRONT_SIGHT), FRONT_SIGHT_HALF, mm(0.25))


def _sight_pin(bm):
    y, z = SIGHT_PIN
    for side in (1, -1):
        controls.dome(bm, (y, z), side, mm(3.0), mm(5.6), mm(0.75), mm(0.2), 6)


def _roll_pin(bm):
    y, z = ROLL_PIN
    for side in (1, -1):
        mesh.lathe(bm, [(0.0, mm(1.0)), (mm(2.1), mm(1.0)), (mm(2.1), mm(0.6)), (mm(1.6), mm(0.6)), (mm(1.6), 0.0)],
                   (side * mm(8.6), y, z), (side, 0, 0), 8)


def build():
    slide = made("Slide", _body, shading.SLIDE, 0.3, angle=45, segments=1, merge=mm(0.05), cut=_port,
                 first=(_channel, _track, _hammer_slot, _barrel_channel, _block_room, _cavity))
    for cut in (_barrel_room, _tunnel_bore, _sight_scoop, _serrations, _pin_holes, _extractor):
        fine_cut(slide, cut)
    attach(made("RearSight", _rear_sight, shading.SLIDE, 0.25, segments=1, cut=_notch), slide)
    attach(made("FrontSight", _front_sight, shading.SLIDE, 0.2, segments=1), slide)
    attach(made("SlidePins", lambda bm: [f(bm) for f in (_sight_pin, _roll_pin)], shading.STEEL, 0.1, angle=179.0,
                segments=1), slide)
    return bpy.data.objects[slide.name]
