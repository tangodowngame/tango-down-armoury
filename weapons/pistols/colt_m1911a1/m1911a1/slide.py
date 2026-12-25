"""The slide with its sights, and the bushing and recoil spring plug at its nose."""
import math

import bpy

from weapon_kit import mesh
from weapon_kit.pistol import TURNED, attach, controls, fine_cut, fuse, sights

from . import frame, shading
from .frame import P, Y, Z, made, mm, outline, px

HALF, FOOT, NOSE = frame.SLIDE_HALF, frame.SLIDE_FOOT, frame.NOSE_COL
ARCH_STEPS = 6
# the arch over the top, from one flat's upper edge to the other's
_top, _edge = px(frame.BORE_ROW - frame.SLIDE_TOP), px(frame.BORE_ROW - frame.FLAT_TOP)
ARCH_C = (HALF ** 2 + _edge ** 2 - _top ** 2) / (2 * (_edge - _top))
ARCH_R = _top - ARCH_C
# (column, how far the sides and the top are drawn in, in mm)
STATIONS = ((240, 0, 0), (NOSE - 16, 0, 0), (NOSE - 9, 0.1, 0.35), (NOSE - 4, 0.35, 0.85), (NOSE, 0.8, 1.6))
TUNNEL = ((1567, 0), (NOSE - 14, 0), (NOSE - 7, 0.35), (NOSE - 3, 0.8), (NOSE, 1.5))
TUNNEL_R = mm(8.45)
# the lower edge of the flat over the hollow: (column, row, how far the hollow follows the tunnel's
# rounded nose in, in mm)
LEDGE = ((1611, 250, 0), (1630, 242.5, 0), (1650, 231, 0), (1675, 220.5, 0), (1700, 213, 0),
         (1725, 208, 0), (1752, 205, 0), (1790, 203.5, 0), (NOSE - 14, 203.5, 0), (NOSE - 7, 203.5, 0.4),
         (NOSE - 3, 203.5, 0.9), (NOSE, 203.5, 1.6), (NOSE + 12, 203.5, 1.6))
SCOOP = ((13.0, 0.0), (11.72, 0.0), (10.3, 0.05), (9.2, 0.27), (8.25, 1.0))

REAR = ((338, 20, 0), (331, 50, 1.5), (312, 72, 4), (299, 95, 6), (285, 128, 10), (273, 168, 20), (266, 205, 20),
        (262, 235, 10), (262, 270, 0), (200, 270, 0), (200, 20, 0))
REAR_SLOT = ((200, 86), (309, 86), (300, 112), (291, 138), (287, 160), (285, 200), (285, 262), (200, 262))
SLOT_HALF = mm(4.8)
PORT = ((860, 20, 0), (866, 52, 2), (884, 80, 0), (897, 105, 3), (908, 121, 4),
        (1118, 121, 6), (1143, 104, 3), (1149, 80, 1.5), (1148, 20, 0))
PORT_LEFT = mm(6.6)
CAVITY = (1560, 232, mm(8.4))
ROOM_R = mm(9.0)
TRACK = (780, 180)
SPRING_R = mm(5.85)
STOP_NOTCH = ((1217, 262), (1208, 243), (1199, 233), (1152, 231), (1152, 262))
SAFETY_NOTCH = ((402, 262), (384, 232), (373, 219), (340, 219), (278, 262))
SERRATIONS = tuple(411.5 + 15.75 * i for i in range(19))

FRONT_SIGHT = (1894, 33, 64)
REAR_SIGHT = ((384, 72, 0), (384, 53, 0), (395, 35, 1), (405, 27, 1.5), (414, 15, 1), (418, 8.5, 0.3),
              (430, 8.5, 0.3), (433, 19, 1.5), (441, 28, 1.5), (451, 34, 1), (463, 53, 0), (463, 72, 0))
REAR_SIGHT_HALF = mm(6.8)
NOTCH_HALF, NOTCH_ROW = mm(1.25), 25.0


def _arch(inset, top, steps=ARCH_STEPS):
    """The arch's points from the left edge over to the right one."""
    half, r = HALF - mm(inset), ARCH_R - mm(top)
    a0 = math.asin(half / r)
    return [(r * math.sin(a), frame.BORE_Z + ARCH_C + r * math.cos(a))
            for a in (a0 - 2 * a0 * k / (2 * steps) for k in range(2 * steps + 1))]


def _body(bm):
    rings = []
    for col, inset, top in STATIONS:
        half = HALF - mm(inset)
        ring = [(half, Z(FOOT))] + _arch(inset, top) + [(-half, Z(FOOT))]
        rings.append([(x, Y(col), z) for x, z in ring])
    mesh.loft(bm, rings)


def _tunnel(bm):
    rings = []
    for col, inset in TUNNEL:
        r = TUNNEL_R - mm(inset)
        arc = [(r * math.cos(a), frame.SPRING_Z + r * math.sin(a)) for a in (-math.pi * k / 12 for k in range(13))]
        rings.append([(x, Y(col), z) for x, z in [(r, Z(240))] + arc + [(-r, Z(240))]])
    mesh.loft(bm, rings)


def _front_sight(bm):
    col, top, r = FRONT_SIGHT
    pts = [(col + r * math.sin(a), top + r - r * math.cos(a)) for a in
           (math.radians(50) * (1 - k / 5) for k in range(11))]
    mesh.prism(bm, [P(*p) for p in pts], -mm(0.95), mm(0.95))


def _scoop(side):
    """The hollow under the flats at the nose, down to the tunnel's own width."""
    def build(bm):
        rings = []
        for col, row, inset in LEDGE:
            deep = 251.5 - row
            ring = [(mm(x - inset * t), Z(row + deep * t)) for x, t in SCOOP]
            rings.append([(side * x, Y(col), z) for x, z in ring + [(mm(8.25 - inset), Z(330)), (mm(13), Z(330))]])
        mesh.loft(bm, rings)
    return build


def _rear(bm):
    mesh.prism(bm, mesh.fillet(outline(REAR), 0.0, 3), -mm(20), mm(20))


def _rear_slot(bm):
    mesh.prism(bm, [P(*p) for p in REAR_SLOT], -SLOT_HALF, SLOT_HALF)


def _port(bm):
    mesh.prism(bm, mesh.fillet(outline(PORT), 0.0, 3), -mm(20), PORT_LEFT)


def _room(bm):
    mesh.cylinder(bm, (0, frame.BREECH_Y + mm(0.15), frame.BORE_Z), (0, Y(1995), frame.BORE_Z), ROOM_R, 20)


def _channel(bm):
    c1, row, half = CAVITY
    mesh.box(bm, (-half, Y(c1), Z(268)), (half, Y(200), Z(row)))


def _under_barrel(bm):
    c1, _, half = CAVITY
    mesh.box(bm, (-half + mm(0.4), Y(c1 - 4), Z(262)), (half - mm(0.4), frame.BREECH_Y, Z(200)))


def _track(bm):
    """The groove the cocked hammer lies in while the slide runs back over it."""
    col, row = TRACK
    mesh.box(bm, (-SLOT_HALF, Y(col), Z(262)), (SLOT_HALF, Y(270), Z(row)))


def _spring_bore(bm):
    mesh.cylinder(bm, (0, Y(1995), frame.SPRING_Z), (0, Y(1540), frame.SPRING_Z), SPRING_R, 16)


def _pockets(bm):
    """The notches for the slide stop and the safety, the little one that lets the slide stop out,
    and the firing pin's hole."""
    for pts in (STOP_NOTCH, SAFETY_NOTCH):
        mesh.prism(bm, [P(*p) for p in pts], mm(9.4), mm(14))
    ring = controls.ring(P(1047, FOOT + 1), mm(1.3), -20, 200, 6)
    mesh.prism(bm, ring, mm(9.4), mm(14))
    mesh.cylinder(bm, (0, Y(300), frame.BORE_Z), (0, Y(250), frame.BORE_Z), mm(1.2), 10)


def _serrations(bm):
    deep, out = HALF - mm(0.6), HALF + mm(0.3)
    z0, z1 = Z(FOOT + 20), Z(72)
    for side in (1, -1):
        for c in SERRATIONS:
            y = Y(c)
            mesh.loft(bm, [[(side * out, y - mm(0.78), z), (side * out, y + mm(0.78), z), (side * deep, y, z)]
                           for z in (z0, z1)])


def _rear_sight(bm):
    sights.block(bm, outline(REAR_SIGHT), REAR_SIGHT_HALF, mm(0.6))


def _notch(bm):
    sights.notch(bm, Y(480), Y(370), Z(NOTCH_ROW), NOTCH_HALF, Z(-10))


def _bushing(bm):
    y0 = Y(1930)
    mesh.lathe(bm, [(y0 - Y(c), mm(r)) for c, r in ((1930, 8.7), (1983, 8.7),
                                                   (1987, 8.3), (1989, 7.85))], (0, y0, frame.BORE_Z), (0, -1, 0), 28)


def _tongue(bm):
    """The bushing's lug, which holds the plug in."""
    w = mm(5.7)
    foot = [(w, Z(262)), (w - mm(0.7), Z(271)), (w - mm(2.0), Z(277)), (0.0, Z(279))]
    ring = [(w, Z(200))] + foot + [(-x, z) for x, z in reversed(foot[:-1])] + [(-w, Z(200))]
    mesh.extrude_y(bm, ring, Y(1988), Y(1973.5))


def _bushing_bore(bm):
    mesh.lathe(bm, [(-mm(2), mm(7.9)), (0.0, mm(7.9)), (mm(0.4), mm(7.5)), (mm(20), mm(7.5))],
               (0, Y(1989), frame.BORE_Z), (0, 1, 0), 28)


def _plug(bm):
    y0 = Y(1988)
    mesh.lathe(bm, [(0.0, mm(5.0)), (mm(0.55), mm(5.6)),
                    (mm(8), mm(5.6)), (mm(8), 0.0)], (0, y0, frame.SPRING_Z), (0, 1, 0), 20)


def _plug_cut(bm):
    mesh.box(bm, (-mm(9), Y(2000), Z(281.5)), (mm(9), Y(1971.5), Z(200)))


def build():
    slide = made("Slide", fuse(_body, _tunnel, _front_sight), shading.SLIDE, 0.3, angle=42, segments=1,
                 merge=mm(0.05),
                 first=(_scoop(1), _scoop(-1), _rear, _rear_slot, _port), cut=_pockets)
    for cut in (_room, _channel, _under_barrel, _track, _spring_bore, _serrations):
        fine_cut(slide, cut)
    attach(made("RearSight", _rear_sight, shading.SLIDE, 0.2, angle=TURNED, sharp=35, segments=1, cut=_notch), slide)
    attach(made("Bushing", fuse(_bushing, _tongue), shading.BARREL, 0.25, (0.0, Y(1989), frame.BORE_Z),
                TURNED, sharp=38, segments=1, cut=_bushing_bore), slide)
    attach(made("SpringPlug", _plug, shading.BARREL, 0.2, (0.0, Y(1989), frame.SPRING_Z), TURNED,
                sharp=38, segments=1, cut=_plug_cut), slide)
    return bpy.data.objects[slide.name]
