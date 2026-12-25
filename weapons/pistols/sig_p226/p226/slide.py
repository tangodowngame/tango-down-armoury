import math

import bpy

from weapon_kit import mesh
from weapon_kit.pistol import attach, fine_cut, fuse, sights

from . import frame, shading
from .frame import P, Y, Z, made, mm, outline

# (column, how far the sides are drawn in, in mm, top row)
STATIONS = ((49.5, 1.1, 59.0), (52, 0.45, 55.5), (57, 0.0, 53.0), (105, 0, 53), (180, 0, 53), (180.7, 0, 53),
            (590, 0, 53), (630, 0, 53), (670, 0, 53), (709, 0, 53), (711.5, 0, 53), (1126, 0, 53),
            (1159, 2.3, 53))
NOSE_BOTTOM, BOTTOM = 145.0, 188.2
LEDGE = (128.0, 139.0)
FLAT_TOP, SHOULDER = mm(8.0), 69.0
NOSE = ((51.5, 243, 0.9), (55, 260, 0.35), (62, 274, 0.0), (74, 283, 0.0), (195, 283, 0.0))

REAR = ((1112, 30, 0), (1120, 53, 0), (1136, 57, 3), (1147, 72, 4), (1154, 106, 4), (1157, 150, 3), (1155, 200, 0),
        (1200, 200, 0), (1200, 30, 0))
PORT_TOP = ((534, 30, 0), (534, 60, 1.5), (546, 72, 2), (712, 72, 0.6), (712, 30, 0))
PORT_RIGHT = ((534, 30, 0), (534, 135, 3.2), (712, 135, 3.2), (712, 30, 0))
CAVITY = (270, 70.0, mm(10.5))
TAPER_X = mm(12.2)

REAR_SIGHT = ((1051, 57, 0), (1051, 32, 1.4), (1063, 25, 1.4), (1093, 25, 0.3), (1104, 57, 0))
FRONT_SIGHT = ((82, 57, 0), (88, 38, 1.4), (100, 30, 1.2), (140, 28.5, 0.3), (150, 57, 0))
REAR_SIGHT_HALF, FRONT_HALF = mm(8.6), mm(1.8)
NOTCH_HALF, NOTCH_ROW = mm(1.6), 40.0

ROLL_PIN = (872, 86)
SERRATIONS = tuple(773 + 25.8 * i for i in range(12))
SERRATION_LEAN = 33.0


def _section(col, inset, top):
    lo, up = frame.SLIDE_HALF, frame.SLIDE_UPPER
    bottom = NOSE_BOTTOM if col <= 180 else BOTTOM
    high, low = LEDGE
    if col <= 105:
        lo -= mm(1.1) * (105 - col) / 55.5
    if col > 590:
        low -= 8.5 * min(1.0, (col - 590) / 121)
    if col > 710:
        up = lo
    lo, up = lo - mm(inset), up - mm(inset)
    right = [(lo - mm(0.35), Z(bottom)), (lo, Z(bottom - 2.2)), (lo, Z(low)), (up, Z(high))]
    for a in (14, 28, 46, 67, 90):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        flat = FLAT_TOP - mm(inset)
        right.append((flat + (up - flat) * c / math.cos(math.radians(14)),
                      Z(SHOULDER + (top - SHOULDER) * (s - 0.242) / 0.758)))
    return [(x, Y(col), z) for x, z in right + [(-x, z) for x, z in reversed(right)]]


def _body(bm):
    mesh.loft(bm, [_section(*s) for s in STATIONS])


def _nose(bm):
    mesh.loft(bm, [frame.lug(c, b, mm(i)) for c, b, i in NOSE])


def _profile(points, x0=-mm(20), x1=mm(20)):
    return lambda bm: mesh.prism(bm, mesh.fillet(outline(points), 0.0, 4), x0, x1)


def _barrel_channel(bm):
    """Room for the barrel, deeper than it is round because the breech end drops."""
    r, cz = mm(8.2), frame.BORE_Z
    arch = [(r * math.cos(math.pi * k / 14), cz + r * math.sin(math.pi * k / 14)) for k in range(15)]
    mesh.extrude_y(bm, [(mm(5), Z(190)), (r, Z(170))] + arch + [(-r, Z(170)), (-mm(5), Z(190))],
                   Y(66), Y(CAVITY[0] + 5))


def _cavity(bm):
    c0, roof, h = CAVITY
    section = [(h, Z(200)), (h, Z(roof + 14)), (h - mm(1), Z(roof + 5)), (h - mm(2.6), Z(roof)),
               (-h + mm(2.6), Z(roof)), (-h + mm(1), Z(roof + 5)), (-h, Z(roof + 14)), (-h, Z(200))]
    mesh.extrude_y(bm, section, Y(c0), frame.BREECH_Y + mm(0.15))


def _channel(bm):
    """The underside of the breech block, with the groove the cocked hammer lies in."""
    mesh.box(bm, (-mm(8.8), Y(715), Z(200)), (mm(8.8), Y(1210), Z(162)))


def _hammer_track(bm):
    mesh.box(bm, (-mm(4.4), Y(715), Z(180)), (mm(4.4), Y(1210), Z(148)))


def _hammer_slot(bm):
    mesh.box(bm, (-mm(4.4), Y(1121), Z(170)), (mm(4.4), Y(1210), Z(98)))


def _bores(bm):
    mesh.cylinder(bm, (0, Y(30), frame.BORE_Z), (0, Y(70), frame.BORE_Z), mm(7.2), 28)
    mesh.cylinder(bm, (0, Y(30), frame.ROD_Z), (0, Y(230), frame.ROD_Z), mm(4.1), 18)


def _notches(bm):
    """The takedown lever's two cut-outs on the left, and the ends of the hollow pin that holds
    the breech block in the folded slide."""
    r = frame.px(67.8)
    y, z = P(286, 238)
    arc = [(y + r * math.cos(math.radians(a)), z + r * math.sin(math.radians(a))) for a in range(20, 161, 10)]
    mesh.prism(bm, arc, TAPER_X, mm(20))
    mesh.prism(bm, [P(660, 196), P(671, 178), P(728, 177), P(729, 196)], TAPER_X, mm(20))
    y, z = P(*ROLL_PIN)
    for side in (1, -1):
        mesh.cylinder(bm, (side * mm(12.0), y, z), (side * mm(15), y, z), mm(0.75), 8)


def _serrations(bm):
    out, deep = frame.SLIDE_HALF + mm(0.3), frame.SLIDE_HALF - mm(0.6)
    top, foot = 56.0, 192.0
    for side in (1, -1):
        for c in SERRATIONS:
            rings = []
            for row in (top, foot):
                y, z = P(c + SERRATION_LEAN * (row - 66) / 122, row)
                rings.append([(side * out, y - mm(0.1), z), (side * out, y + mm(1.75), z),
                              (side * deep, y + mm(0.12), z)])
            mesh.loft(bm, rings)


def _rear_sight(bm):
    sights.block(bm, outline(REAR_SIGHT), REAR_SIGHT_HALF, mm(0.5))


def _rear_notch(bm):
    sights.notch(bm, Y(1120), Y(1030), Z(NOTCH_ROW), NOTCH_HALF, Z(0))


def _front_sight(bm):
    sights.block(bm, outline(FRONT_SIGHT), FRONT_HALF, mm(0.35))


def build():
    slide = made("Slide", fuse(_body, _nose), shading.SLIDE, 0.3, angle=37, segments=1, merge=mm(0.08),
                 first=(_profile(REAR), _profile(PORT_TOP), _profile(PORT_RIGHT, x1=0.0), _cavity,
                        _barrel_channel, _channel, _hammer_track, _hammer_slot, _bores), cut=_notches)
    fine_cut(slide, _serrations)
    attach(made("RearSight", _rear_sight, shading.SLIDE, 0.2, segments=1, cut=_rear_notch), slide)
    attach(made("FrontSight", _front_sight, shading.SLIDE, 0.2, segments=1), slide)
    return bpy.data.objects[slide.name]
