"""The slide with its stepped nose, front sight, extractor and pins, the rear sight in its dovetail, and
the round bushing."""
import math

import bpy

from weapon_kit import mesh, scene
from weapon_kit.pistol import TURNED, attach, controls, fine_cut, fuse, sights
from weapon_kit.union import union

from . import frame, shading
from .frame import NOSE_COL, P, Y, Z, made, mm, outline, right

HALF, FOOT, TUNNEL = frame.SLIDE_HALF, frame.SLIDE_FOOT, frame.TUNNEL_HALF

# the top across the slide: a wide arch, turning down tighter to the flats
ARCH_R, ARCH_HALF, FLAT_TURN = 19.2, 9.2, 72.0
ARCH_STEPS, CORNER_STEPS = 4, 4

# the back of the slide in side view: (column, row, corner radius in mm)
REAR = ((1750, 40, 0), (1750, 67.6, 0), (1800, 71.5, 10), (1851, 81, 12), (1893, 105, 16), (1931, 146, 20), (1964, 197, 24), (1986, 243, 24),
        (1994, 284, 0), (1994, 330, 0), (2060, 330, 0), (2060, 40, 0))
HAMMER_SLOT = ((1766, 40), (1766, 330), (2060, 330), (2060, 40))
SLOT_HALF = mm(4.1)
# the groove the hammer lies in while the slide is back
TRACK = (1430, 1780, 206.0)

# the lower edge of the nose's flats over the hollow: (column, row, half width at the hollow's foot)
LEDGE = ((452, 287, 10.4), (442, 280.6, 9.5), (425, 250, 9.1), (405, 226.4, 9.0), (380, 211, 9.0), (350, 204.4, 9.0), (330, 203, 9.0), (NOSE_COL + 6, 203, 9.0), (10, 203, 9.0))
# the housing's upper corner: (row, how far in from its side in mm)
SHOULDER = ((283, 0.0), (272, 0.75), (255, 1.6))

PORT = ((299.6, 10, 0), (299.6, 64.6, 0.5), (311, 67.6, 1.6), (391, 67.6, 2.6), (408, 61, 3.0), (411.4, 50, 2.5), (411.4, 10, 0))
PORT_LEFT = mm(1.6)

BREECH_FACE = Y(frame.BREECH_COL) + mm(0.12)
ROOM_R, ROOM_FRONT = mm(9.45), 800.0
PASSAGE_FRONT, PASSAGE_R, PASSAGE_HALF, PASSAGE_DROP = 372.0, 9.35, 8.25, 1.2
CHANNEL = (560, 1800, 240.0, mm(7.3))
TUNNEL_END = 548.0

EXTRACTOR = ((206, 57.8, 0.4), (303.4, 57.8, 0.2), (303.4, 63.4, 0.2), (206, 63.4, 0.4))
EXTRACTOR_ROOM = ((203, 56.8), (304.6, 56.8), (304.6, 65.8), (203, 65.8))
STOP_NOTCH = ((842, 290), (842, 281.6), (853, 272), (866, 262), (880, 256), (893, 253.6), (904, 256), (912, 261), (918, 270), (920.6, 281), (920.6, 290))
SERRATIONS = tuple(47.4 + 6.17 * i for i in range(24))
SERRATION_ROWS = (115.5, 279.0)

FRONT_SIGHT = ((140, 72, 0), (138.6, 37, 0.3), (80, 41.6, 0.8), (67, 72, 0))
FRONT_HALF = mm(1.1)
REAR_SIGHT = ((1696, 92, 0), (1696.6, 80, 0), (1700, 55, 0), (1704, 20, 0.5), (1708.6, 2, 0.9), (1728, 1.4, 0.9), (1731.6, 30, 0), (1735, 54, 0.2), (1741, 57.4, 0.4),
              (1746.4, 84, 0), (1746.4, 92, 0))
REAR_SIGHT_HALF = mm(6.2)
NOTCH_HALF, NOTCH_ROW = mm(1.25), 26.0


def _arch(drop=0.0, inset=0.0):
    """Half the top from the left flat's upper edge to the middle, as (x, z)."""
    a1 = math.asin(ARCH_HALF / ARCH_R)
    x1, sag = ARCH_HALF, ARCH_R * (1 - math.cos(a1))
    a2 = math.radians(FLAT_TURN)
    r = (HALF - x1) / (math.sin(a2) - math.sin(a1))
    corner = [(x1 + r * (math.sin(a) - math.sin(a1)), sag + r * (math.cos(a1) - math.cos(a)))
              for a in (a2 + (a1 - a2) * k / CORNER_STEPS for k in range(CORNER_STEPS))]
    top = [(ARCH_R * math.sin(a), ARCH_R * (1 - math.cos(a))) for a in (a1 - a1 * k / ARCH_STEPS for k in range(ARCH_STEPS + 1))]
    k = (HALF - inset) / HALF
    return [(mm(x * k), Z(frame.TOP) - mm(z + drop)) for x, z in corner + top]


def _section(foot, drop=0.0, inset=0.0):
    half = _arch(drop, inset)
    x = half[0][0]
    return [(x, Z(foot))] + half + [(-a, z) for a, z in reversed(half[:-1])] + [(-x, Z(foot))]


def _body(bm):
    rings = [[(x, Y(c), z) for x, z in _section(FOOT, drop, inset)]
             for c, drop, inset in ((2010, 0, 0), (NOSE_COL + 6, 0, 0), (NOSE_COL, 0.6, 0.6))]
    mesh.loft(bm, rings)


def _tunnel(bm):
    """The recoil spring's housing below the nose, flat at the sides and rounded underneath."""
    rings = []
    for col, inset in ((TUNNEL_END, 0.0), (NOSE_COL + 6, 0.0), (NOSE_COL, 0.6)):
        half = TUNNEL - inset
        shoulder = [(mm(half - inwards), Z(row)) for row, inwards in SHOULDER]
        arc = frame.belly(half, 5.2 - inset * 0.7)
        rings.append([(x, Y(col), z) for x, z in shoulder[::-1] + arc + [(-x, z) for x, z in shoulder]])
    mesh.loft(bm, rings)


def _front_sight(bm):
    mesh.slab(bm, outline(FRONT_SIGHT), -FRONT_HALF, FRONT_HALF, 0.0, segs=2)


def _hollow(side):
    """The hollow under the flats of the nose, with a rounded inner corner."""
    def build(bm):
        rings = []
        for col, row, half in LEDGE:
            deep = HALF + 0.2 - half
            ring = [(13.0, row), (HALF + 0.2, row)]
            for k in range(1, 4):
                a = math.pi / 2 * k / 3
                ring.append((half + deep * (1 - math.sin(a)) ** 1.6, row + 9.0 * (1 - math.cos(a))))
            ring += [(half, 330), (13.0, 330)]
            rings.append([(side * mm(x), Y(col), Z(r)) for x, r in ring])
        mesh.loft(bm, rings)
    return build


def _rear(bm):
    mesh.prism(bm, mesh.fillet(outline(REAR), 0.0, 6), -mm(20), mm(20))


def _hammer_slot(bm):
    mesh.prism(bm, [P(*p) for p in HAMMER_SLOT], -SLOT_HALF, SLOT_HALF)


def _port(bm):
    mesh.prism(bm, mesh.fillet(outline(PORT, right), 0.0, 4), -mm(20), PORT_LEFT)


def _room(bm):
    """Room for the barrel, whose rear drops as the slide comes back over it."""
    arch = [(ROOM_R * math.cos(math.pi * k / 10), frame.BORE_Z + ROOM_R * math.sin(math.pi * k / 10)) for k in range(11)]
    mesh.extrude_y(bm, [(ROOM_R, Z(320))] + arch + [(-ROOM_R, Z(320))], Y(ROOM_FRONT), BREECH_FACE)


def _hood_room(bm):
    r = mm(9.3)
    arc = [(r * math.sin(a), frame.BORE_Z + r * math.cos(a)) for a in (math.radians(40 - 20 * k) for k in range(5))]
    mesh.extrude_y(bm, arc + [(arc[-1][0], Z(122)), (arc[0][0], Z(122))], Y(1140), Y(frame.HOOD_COL) + mm(0.2))


def _passage(bm):
    """The way through the nose for the barrel's hood, once it has dropped out of its lock."""
    r, half, z = mm(PASSAGE_R), mm(PASSAGE_HALF), frame.BORE_Z - mm(PASSAGE_DROP)
    a0 = math.asin(half / r)
    arch = [(r * math.sin(a), z + r * math.cos(a)) for a in (a0 - 2 * a0 * k / 8 for k in range(9))]
    mesh.extrude_y(bm, [(half, Z(268))] + arch + [(-half, Z(268))], Y(PASSAGE_FRONT), Y(ROOM_FRONT + 4))


def _nose_room(bm):
    """The bore of the nose, down into the spring's tunnel."""
    r = mm(7.6)
    arch = [(r * math.cos(math.pi * k / 8), frame.BORE_Z + r * math.sin(math.pi * k / 8)) for k in range(9)]
    mesh.extrude_y(bm, [(r, Z(270))] + arch + [(-r, Z(270))], Y(24), Y(ROOM_FRONT + 6))


def _channel(bm):
    c0, c1, row, half = CHANNEL
    mesh.box(bm, (-half, Y(c0), Z(330)), (half, Y(c1), Z(row)))


def _track(bm):
    c0, c1, row = TRACK
    mesh.box(bm, (-SLOT_HALF, Y(c0), Z(330)), (SLOT_HALF, Y(c1), Z(row)))


def _stop_notch(bm):
    mesh.prism(bm, [P(*p) for p in STOP_NOTCH], mm(9.75), mm(14))


def _pin_holes(bm):
    """The firing pin's hole and those of its retainer and the extractor's pin."""
    y, z = frame.CROSS_PIN
    for side in (1, -1):
        mesh.cylinder(bm, (side * mm(HALF - 1.8), y, z), (side * mm(HALF + 2), y, z), mm(1.72), 10)
    mesh.cylinder(bm, (0, Y(1150) - mm(1), frame.BORE_Z), (0, Y(1190), frame.BORE_Z), mm(1.1), 8)
    mesh.cylinder(bm, (0, Y(1740), frame.BORE_Z), (0, Y(1790), frame.BORE_Z), mm(1.5), 10)


def _serrations(bm):
    deep, out = mm(HALF - 0.62), mm(HALF + 0.3)
    top, foot = SERRATION_ROWS
    for side in (1, -1):
        for c in SERRATIONS:
            y = Y(right(c, 80)[0])
            mesh.loft(bm, [[(side * out, y - mm(0.78), Z(row)), (side * out, y + mm(0.78), Z(row)), (side * deep, y, Z(row + inwards))]
                           for row, inwards in ((foot, -4), (top, 6))])


def _extractor_room(bm):
    mesh.prism(bm, [P(*right(*p)) for p in EXTRACTOR_ROOM], -mm(20), -mm(HALF - 1.6))


def _extractor(bm):
    controls.side_slab(bm, outline(EXTRACTOR, right), -1, mm(HALF - 2.4), mm(HALF - 0.1), mm(0.35), steps=1)


def _pins(bm):
    controls.slotted_screw(bm, frame.CROSS_PIN, 1, mm(HALF - 2.4), mm(HALF - 0.25), mm(1.6), 60.0, mm(0.55), segs=5)
    controls.dome(bm, frame.CROSS_PIN, -1, mm(HALF - 2.4), mm(HALF - 0.35), mm(1.45), mm(0.55), 9)
    x = -mm(6.4)
    y, z = P(*right(267.4, 35))
    mesh.lathe(bm, [(0.0, mm(1.1)), (mm(2.4), mm(1.1)), (mm(2.8), mm(0.7)), (mm(2.95), 0.0)], (x, y, z - mm(2.2)), (0, 0, 1), 9)


def _rear_sight(bm):
    sights.block(bm, outline(REAR_SIGHT), REAR_SIGHT_HALF, mm(0.3))


def _notch(bm):
    sights.notch(bm, Y(1680), Y(1760), Z(NOTCH_ROW), NOTCH_HALF, Z(-30))


def _bushing_ring(grow, col):
    """The bushing's plate from in front: round over the barrel, rounded under the spring."""
    r, half, sag = mm(10.4 + grow), 9.7 + grow, 4.7 + grow * 0.5
    a0 = math.acos(mm(half) / r)
    arc = [(r * math.cos(a), frame.BORE_Z + r * math.sin(a)) for a in (math.pi - a0 - (math.pi - 2 * a0) * k / 12 for k in range(13))]
    return [(x, Y(col), z) for x, z in frame.belly(half, sag, 4) + arc]


def _bushing(bm):
    mesh.loft(bm, [_bushing_ring(grow, col) for grow, col in ((0.0, 30), (0.0, 17), (-0.35, 12.6), (-1.1, 10))])


def _boss(bm):
    y0 = Y(40)
    mesh.lathe(bm, [(0.0, mm(7.35)), (Y(9) - y0, mm(7.35)), (Y(5) - y0, mm(7.0)), (Y(3) - y0, mm(6.5))], (0, Y(40), frame.BORE_Z), (0, 1, 0), 26)


def _bushing_bore(bm):
    mesh.lathe(bm, [(Y(-20), mm(6.75)), (Y(3.4), mm(6.75)), (Y(6), mm(6.45)), (Y(60), mm(6.45))], (0, 0, frame.BORE_Z), (0, 1, 0), 26)


def _bushing_hole(bm):
    mesh.lathe(bm, [(Y(0), mm(3.6)), (Y(10), mm(3.3)), (Y(13), mm(3.0)), (Y(60), mm(3.0))], (0, 0, frame.SPRING_Z), (0, 1, 0), 14)


def _plunger(bm):
    """The end of the recoil spring's guide in the bushing's lower hole."""
    mesh.lathe(bm, [(Y(17), mm(1.7)), (Y(20), mm(2.6)), (Y(70), mm(2.6))], (0, 0, frame.SPRING_Z), (0, 1, 0), 12)


def _join(ob, build):
    """Adds a shape to a finished part, before its fine cuts."""
    union(ob, build)
    fine_cut(ob, _nose_room)
    helper = bpy.data.objects[scene.CUT_PREFIX + ob.name + "_Union"]
    me = helper.data
    bpy.data.objects.remove(helper)
    bpy.data.meshes.remove(me)


def build():
    slide = made("Slide", fuse(_body, _front_sight), shading.SLIDE, 0.3, angle=42, segments=1, merge=mm(0.05),
                 first=(_rear, _hammer_slot, _hollow(1), _hollow(-1)), cut=_port)
    _join(slide, _tunnel)
    for cut in (_room, _passage, _hood_room, _channel, _track, _stop_notch, _extractor_room, _pin_holes, _serrations):
        fine_cut(slide, cut)
    attach(made("RearSight", _rear_sight, shading.SLIDE, 0.2, angle=TURNED, sharp=35, segments=1, cut=_notch), slide)
    attach(made("Extractor", _extractor, shading.STEEL, 0.2, angle=TURNED, segments=1), slide)
    attach(made("SlidePins", _pins, shading.PINS, 0.2, angle=TURNED, segments=1), slide)
    attach(made("Bushing", fuse(_bushing, _boss), shading.STEEL, 0.2, angle=TURNED, sharp=38, segments=1, first=(_bushing_hole,), cut=_bushing_bore), slide)
    attach(made("SpringGuide", _plunger, shading.STEEL, 0.2, angle=TURNED, segments=1), slide)
    return bpy.data.objects[slide.name]
