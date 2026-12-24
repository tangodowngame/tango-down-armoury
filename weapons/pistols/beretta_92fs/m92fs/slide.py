import math

import bpy

from weapon_kit import mesh
from weapon_kit.pistol import attach, controls, fine_cut, fuse, sights

from . import frame, shading
from .frame import P, Y, Z, made, mm, outline, px

ARCH_STEPS = 6
FLAT_LEDGE, NOSE_LEDGE = 177.0, 121.0
NOSE_HALF = mm(10.6)
SCOOP = (1752.0, 1862.0)
# the shoulder between the arch over the barrel and the flat: (half width in mm, row), behind the
# scoop and at the nose
SHOULDER = (((13.0, 173.5), (11.4, 157.0), (10.2, 141.0)), ((10.2, 119.5), (9.85, 117.5), (9.5, 115.0)))
LEDGE = ((1752, 177), (1775, 163), (1800, 148), (1825, 133), (1850, 123), (1880, 121), (1928, 121))
STATIONS = (170, 215, 246, 700, 1300, 1752, 1766, 1782, 1800, 1822, 1842, 1862, 1890, 1918, 1927)
BOTTOM = 290.3

REAR = ((300, 20), (300, 43), (285, 57), (268, 85), (240, 132), (212, 168), (184, 215), (176, 245),
        (178, 276), (190, 300), (90, 300), (90, 20))
OPENING = ((868, 20), (870, 43), (876, 62), (878, 118), (884, 138), (896, 157), (1098, 157),
           (1112, 137), (1738, 137), (1764, 129), (1784, 114), (1798, 92), (1803, 72), (1797, 60),
           (1797, 20))
CAVITY_HALF, CAVITY_ROW = mm(8.7), 196.0
TRACK_HALF, TRACK_ROW = mm(4.4), 150.0
ROOM_R = mm(8.3)
NOSE_BORE = mm(7.85)
TUBE = (1757, 1920)
TUBE_HALF, TUBE_ROW = mm(8.7), 383.0
ROD_HOLE = mm(4.1)
FRONT_SIGHT = ((1822, 54, 0), (1822, 45, 0), (1833, 11, 0.3), (1852, 13, 2), (1880, 22, 3),
               (1916, 43, 1), (1918, 60, 0))
FRONT_HALF = mm(1.7)

REAR_SIGHT = ((352, 67, 0), (359, 43, 0), (370, 9, 0.8), (380, 2, 0.6), (396, 2, 0.8), (407, 14, 0.8),
              (420, 45, 0), (427, 67, 0))
REAR_SIGHT_HALF = mm(7.4)
NOTCH_HALF, NOTCH_ROW = mm(1.55), 26.0

EXTRACTOR = (552, 877, 81, 116)
SWING = 175
POCKET_X = mm(12.4)
SERRATIONS = tuple(529 + 17.45 * i for i in range(20))
SERRATION_LEAN = 23


def _at(table, x):
    for (a, u), (b, v) in zip(table, table[1:]):
        if x <= b:
            return u + (v - u) * max(0.0, (x - a) / (b - a))
    return table[-1][1]


def _half(col):
    if col < 246:
        return frame.SLIDE_HALF - mm(1.6) * (246 - col) / 76
    t = min(1.0, max(0.0, (col - SCOOP[0]) / (SCOOP[1] - SCOOP[0])))
    return NOSE_HALF + (frame.SLIDE_HALF - NOSE_HALF) * (1 - t) ** 2


def _section(col):
    """The slide's outline across the gun, from the bottom edge up and over the barrel."""
    half, ledge = _half(col), _at(LEDGE, col)
    t = (FLAT_LEDGE - ledge) / (FLAT_LEDGE - NOSE_LEDGE)
    right = [(half - mm(0.9), Z(BOTTOM)), (half, Z(BOTTOM - 10)), (half, Z(ledge))]
    for (x0, r0), (x1, r1) in zip(*SHOULDER):
        right.append((min(half - mm(0.3), mm(x0 + (x1 - x0) * t)), Z(r0 + (r1 - r0) * t)))
    r = mm(9.75) - mm(0.45) * t - mm(0.9) * max(0.0, (col - 1918) / 9)
    start = math.radians(2 + 10 * t)
    for i in range(ARCH_STEPS + 1):
        a = start + (math.pi / 2 - start) * i / ARCH_STEPS
        right.append((r * math.cos(a), frame.BORE_Z + r * math.sin(a)))
    ring = right + [(-x, z) for x, z in reversed(right[:-1])]
    return [(x, Y(col), z) for x, z in ring]


def _u(col, half, row, steps=6):
    """A U open at the top: the tube under the barrel that holds the recoil rod."""
    cz = Z(row) + half
    pts = [(half, Z(272))]
    pts += [(half * math.cos(a), cz + half * math.sin(a))
            for a in (-math.pi * k / (2 * steps) for k in range(2 * steps + 1))]
    return [(x, Y(col), z) for x, z in pts + [(-half, Z(272))]]


def _body(bm):
    mesh.loft(bm, [_section(c) for c in STATIONS])


def _tube(bm):
    mesh.loft(bm, [_u(c, TUBE_HALF - mm(d), TUBE_ROW - d / 0.1089)
                   for c, d in ((TUBE[0], 0.0), (1908, 0.0), (1916, 0.35), (TUBE[1], 1.0))])


def _front_sight(bm):
    sights.block(bm, outline(FRONT_SIGHT), FRONT_HALF, mm(0.4))


def _profile(points):
    return lambda bm: mesh.prism(bm, [P(*p) for p in points], -mm(20), mm(20))


def _room(bm):
    """The room for the barrel and its block, open below."""
    r, h, z = ROOM_R, CAVITY_HALF, frame.BORE_Z
    arch = [(r * math.cos(math.pi * k / 16), z + r * math.sin(math.pi * k / 16)) for k in range(17)]
    section = [(h, Z(300)), (h, z - mm(2))] + arch + [(-h, z - mm(2)), (-h, Z(300))]
    mesh.extrude_y(bm, section, Y(1745), frame.BREECH_Y)


def _channel(bm):
    mesh.box(bm, (-CAVITY_HALF, Y(862), Z(300)), (CAVITY_HALF, Y(80), Z(CAVITY_ROW)))


def _hammer_track(bm):
    """The groove the cocked hammer lies in while the slide runs back over it."""
    mesh.box(bm, (-TRACK_HALF, Y(660), Z(CAVITY_ROW + 8)), (TRACK_HALF, Y(80), Z(TRACK_ROW)))


def _bores(bm):
    mesh.cylinder(bm, (0, Y(1960), frame.BORE_Z), (0, Y(1735), frame.BORE_Z), NOSE_BORE, 28)
    mesh.cylinder(bm, (0, Y(1960), frame.ROD_Z), (0, Y(1740), frame.ROD_Z), ROD_HOLE, 16)


def _pockets(bm):
    """The extractor's slot, and on each side the sweep of the safety lever, sunk in the flat."""
    c0, c1, r0, r1 = EXTRACTOR
    r = px((r1 - r0) / 2)
    y, z = P(c0, (r0 + r1) / 2)
    slot = controls.ring((y - r, z), r, -90, 90, 6) + [P(c1 + 12, r0), P(c1 + 12, r1)]
    mesh.prism(bm, slot, -mm(14), -mm(6.6))
    fan = [P(300, 150)] + controls.ring(frame.SAFETY_PIN, px(SWING), 182, 282, 12) + [P(300, 200)]
    for x0, x1 in controls.both(POCKET_X, mm(16)):
        mesh.prism(bm, fan, x0, x1)


def _serrations(bm):
    top, foot = 170.0, 292.0
    deep, out = frame.SLIDE_HALF - mm(0.55), frame.SLIDE_HALF + mm(0.2)
    for side in (1, -1):
        for c in SERRATIONS:
            rings = []
            for row, shift in ((top, 0.0), (foot, -SERRATION_LEAN)):
                y, z = P(c + shift, row)
                rings.append([(side * out, y - mm(0.62), z), (side * out, y + mm(0.62), z),
                              (side * deep, y, z)])
            mesh.loft(bm, rings)


def _extractor(bm):
    c0, c1, r0, r1 = EXTRACTOR
    y0, z = Y(c1 - 5), frame.BORE_Z
    a0, a1 = (math.asin(px(frame.BORE_ROW - r) / mm(9.75)) for r in (r1 - 4, r0 + 4))
    section = [(mm(7.75), 0.0), (mm(9.9), 0.0)]
    base = mesh.axis_angle((0, 1, 0), (-1, 0, 0))
    up = 1.0 if math.sin(mesh.axis_angle((0, 1, 0), (0, 0, 1)) - base) > 0 else -1.0
    length = px(c1 - c0 - 14)
    profile = [(0.0, section[0][0]), (0.0, section[1][0]), (length, section[1][0]),
               (length, section[0][0])]
    lo, hi = sorted((base + up * a0, base + up * a1))
    mesh.lathe_arc(bm, profile, (0.0, y0, z), (0, 1, 0), lo, hi, 4)
    # the ends of the pin that holds the firing pin block: too small to be an object of their own
    for side in (1, -1):
        controls.dome(bm, P(480, 75), side, mm(5.6), mm(7.5), mm(0.9), mm(0.3), 8)


def _rear_sight(bm):
    sights.block(bm, outline(REAR_SIGHT), REAR_SIGHT_HALF, mm(0.6))


def _rear_notch(bm):
    sights.notch(bm, Y(440), Y(340), Z(NOTCH_ROW), NOTCH_HALF, Z(-10))


def build():
    slide = made("Slide", fuse(_body, _tube, _front_sight), shading.SLIDE, 0.35, angle=42, segments=1, merge=mm(0.05),
                 first=(_profile(REAR), _profile(OPENING), _room, _channel, _hammer_track, _bores), cut=_pockets)
    fine_cut(slide, _serrations)
    for name, build_part, width, kw in (("Extractor", _extractor, 0.25, {}),
                                        ("RearSight", _rear_sight, 0.2, {"cut": _rear_notch})):
        attach(made(name, build_part, shading.SLIDE, width, segments=1, **kw), slide)
    return bpy.data.objects[slide.name]
