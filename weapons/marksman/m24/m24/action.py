"""The round receiver, the turning bolt and the shroud behind it, the safety, the trigger, and the two bases for the scope."""
import math

from mathutils import Vector

from magazines import round762
from weapon_kit import mesh
from weapon_kit.shapes import crease, oval, side_slab, turned

from . import frame, shading
from .frame import BORE_Z, BREECH_Y, P, RECEIVER, Y, Z, made, mm, pts

REAR, BRIDGE, RING, FRONT = 504.0, 556.5, 673.5, 731.0  # the bridge ends and the ring begins at the port
SIDES = 40
RACE, BOLT_R = mm(9.4), mm(8.85)
WALL_TOP = 11.8  # of the left wall beside the port, over the bore
PORT_FOOT = -4.8
# half width at the top edge, height over the bore, at a column down the tang
TANG = [(510, 11.9, -1.0), (486, 11.9, -1.8), (470, 10.6, -4.8), (458, 9.1, -7.6), (452, 6.4, -9.3), (449.6, 3.0, -10.0)]
TROUGH = 12.4  # the radius the bolt's collar needs to run back over it

SHROUD = [(451.6, 6.0), (452.6, 7.4), (455.6, 8.7), (457, 8.9), (474.6, 8.9), (476, 9.6), (480.6, 11.5), (481.6, 11.8), (486.4, 11.8), (487, 11.4)]
SHROUD_FOOT = -9.4
# (x in mm, column, row, half thickness along the rifle, half thickness across it, both in mm) down the middle of the handle
ARM = [(-7.0, 495.4, 135.0, 3.6, 4.0), (-12.0, 495.4, 138.2, 4.0, 4.0), (-19.0, 494.6, 145.0, 4.7, 3.7), (-25.0, 493.4, 153.0, 4.6, 3.6),
       (-31.0, 491.0, 162.0, 4.1, 3.6), (-36.0, 488.8, 170.2, 3.9, 3.7), (-39.0, 487.4, 175.6, 4.4, 4.3)]
KNOB = [(-2.6, 3.2), (0.6, 6.6), (2.4, 8.4), (4.6, 9.4), (6.4, 9.75), (6.8, 9.3), (7.8, 9.3), (8.2, 9.75), (11.2, 9.5), (14.0, 8.4), (16.4, 6.4), (18.0, 3.6),
        (18.5, 0.0)]

SAFETY_AT = P(476, 157)
LEVER = [(481, 158, 2), (481, 146, 2), (470, 141.4, 5), (455, 141.6, 4), (447.5, 137.4, 2), (443.6, 140.2, 2), (451, 146.6, 4), (470, 146.6, 4), (474, 158, 2)]
LEVER_X = (12.5, 14.9)
BALL = (-15.2, 445, 138.8, 3.5)  # x in mm, column, row, radius in mm
TRIGGER_LINE = [(477.5, 203), (473.4, 210), (468, 214), (464.4, 220), (463.6, 227), (466, 234), (471, 239.2)]
TRIGGER_PIVOT = P(476, 201)

RAIL = [(7.6, 22.2), (10.4, 20.4), (10.4, 18.4), (8.0, 16.4)]  # x and height over the bore
BASES = {"FrontBase": ((675.8, 729.0), (686.0,), RAIL + [(9.8, 15.4), (9.8, 13.3)]),
         "RearBase": ((506.6, 554.4), (523.0,), RAIL + [(8.0, 15.5), (10.8, 14.4), (10.8, 9.5)])}
CROSS = mm(4.0)


def _receiver(bm):
    r = RECEIVER
    ring = [[(k * math.cos(a), Y(c), BORE_Z + k * math.sin(a)) for a in (2 * math.pi * (i + 0.5) / SIDES for i in range(SIDES))]
            for c, k in ((REAR, r - mm(0.6)), (REAR + 0.8, r), (FRONT - 0.8, r), (FRONT, r - mm(0.6)))]
    mesh.loft(bm, ring)


def _receiver_cuts(bm):
    turned(bm, [(BREECH_Y - mm(3), RACE), (Y(470), RACE)], BORE_Z, 32)
    turned(bm, [(Y(FRONT + 3), mm(12.1)), (Y(FRONT - 6), mm(12.1))], BORE_Z, 32)
    y0, y1 = Y(RING), Y(BRIDGE)
    # the port: open over the top and down the right side
    ring = [(-mm(40), PORT_FOOT), (mm(6.0), PORT_FOOT), (mm(8.4), PORT_FOOT + 4), (mm(9.0), WALL_TOP), (mm(40), WALL_TOP), (mm(40), 40), (-mm(40), 40)]
    mesh.extrude_y(bm, [(x, BORE_Z + mm(z)) for x, z in ring], y0, y1)
    # the magazine opens up into it from below
    mesh.box(bm, (-mm(9.6), Y(662), Z(170)), (mm(9.6), Y(554), Z(139)))
    # the bridge is ground lower than the ring
    over = [(-mm(30), 6.0), (-mm(17.0), 6.0), (-mm(13.4), 10.4), (-mm(7.4), 13.0), (0, 13.6), (mm(7.4), 13.0), (mm(13.4), 10.4), (mm(17.0), 6.0),
            (mm(30), 6.0), (mm(30), 30), (-mm(30), 30)]
    mesh.extrude_y(bm, [(x, BORE_Z + mm(z)) for x, z in over], Y(BRIDGE + 4), Y(REAR - 3))
    # the vent in the ring's right side
    mesh.cylinder(bm, (-mm(10), *P(704, 128.2)), (-mm(20), *P(704, 128.2)), mm(1.5), 12)


def _tang(bm):
    """The tail that the receiver runs back in, hollowed for the bolt."""
    rings = []
    for c, w, z in TANG:
        half = [(w, -14.0), (w, None), *((w * k / 5, None) for k in (4.6, 4, 3, 2, 1, 0))]
        half = [(x, min(z, -math.sqrt(TROUGH ** 2 - x * x)) if v is None else v) for x, v in half]
        rings.append([(mm(x), Y(c), BORE_Z + mm(v)) for x, v in half + [(-x, v) for x, v in reversed(half[:-1])]])
    mesh.loft(bm, rings)


def _tang_cuts(bm):
    """Let down on the right for the root of the bolt's handle."""
    mesh.box(bm, (-mm(30), Y(515), Z(150)), (-mm(6.2), Y(485), Z(100)))


def _base(cols, cuts, section):
    def build(bm):
        ring = section + [(-x, z) for x, z in reversed(section)]
        mesh.loft(bm, [[(mm(x), Y(c), BORE_Z + mm(z)) for x, z in ring] for c in cols])

    def cut(bm):
        for c in cuts:
            mesh.box(bm, (-mm(20), Y(c) - CROSS / 2, frame.BASE_TOP - mm(2.6)), (mm(20), Y(c) + CROSS / 2, frame.BASE_TOP + mm(5)))
        for c in (cols[0] + 6.5, cols[1] - 6.5):
            mesh.cylinder(bm, (0, Y(c), frame.BASE_TOP - mm(1.7)), (0, Y(c), frame.BASE_TOP + mm(3)), mm(3.3), 16)
    return build, cut


def _bars(bm, line):
    """An oval bar along (x, column, row, half along, half across) stations."""
    at = [Vector((mm(x), *P(c, r))) for x, c, r, _, _ in line]
    rings = []
    for i, (p, (*_, a, b)) in enumerate(zip(at, line)):
        t = (at[min(i + 1, len(at) - 1)] - at[max(i - 1, 0)]).normalized()
        u = (Vector((0, 1, 0)) - t * t.y).normalized()
        v = t.cross(u)
        rings.append([p + u * mm(a) * math.copysign(abs(math.cos(k)) ** 0.75, math.cos(k)) + v * mm(b) * math.copysign(abs(math.sin(k)) ** 0.75, math.sin(k))
                      for k in (2 * math.pi * (j + 0.5) / 16 for j in range(16))])
    mesh.loft(bm, rings)
    return at


def _bolt(bm):
    with mesh.material(1):
        turned(bm, [(BREECH_Y + mm(0.4), mm(5.2)), (BREECH_Y + mm(0.4), mm(7.6)), (BREECH_Y + mm(1.2), BOLT_R), (Y(501), BOLT_R)], BORE_Z, 32)
    turned(bm, [(Y(503.2), mm(9.4)), (Y(502.4), mm(11.8)), (Y(488.4), mm(11.8)), (Y(487.6), mm(11.2))], BORE_Z, 32)
    at = _bars(bm, ARM)
    mesh.lathe(bm, [(mm(t), mm(r)) for t, r in KNOB], at[-1], at[-1] - at[-2], 24)


def _shroud(bm):
    """Turned, with its foot cut flat to run over the tang."""
    rings = []
    for c, r in SHROUD:
        rings.append([(mm(r) * math.cos(a), Y(c), BORE_Z + mm(max(SHROUD_FOOT, r * math.sin(a)))) for a in (2 * math.pi * (i + 0.5) / 32 for i in range(32))])
    mesh.loft(bm, rings)
    with mesh.material(1):
        y = Y(452)
        mesh.lathe(bm, [(-mm(1), mm(4.8)), (mm(1.4), mm(4.8)), (mm(2.3), mm(3.9)), (mm(2.3), 0.0)], (0, y, BORE_Z), (0, 1, 0), 20)


def _safety(bm):
    """A bent lever up the right side of the tang, with a ball for the thumb."""
    a, b = LEVER_X
    mesh.slab(bm, pts(LEVER), -mm(b), -mm(a), mm(0.5), steps=1)
    x, c, row, r = BALL
    r = mm(r)
    line = [(-r, 0.0)] + [(-r * math.cos(math.pi * k / 8), r * math.sin(math.pi * k / 8)) for k in range(1, 8)] + [(r, 0.0)]
    mesh.lathe(bm, line, (mm(x), *P(c, row)), (1, 0, 0), 16)


def _trigger(bm):
    line = mesh.fillet([(*P(c, r), mm(9)) for c, r in TRIGGER_LINE], 0.0, segs=5, closed=False)
    widths = [mm(3.6)] * (len(line) - 1) + [mm(2.4)]
    mesh.slab(bm, [(*p, 0.0) for p in mesh.strip(line, widths)], -mm(3.6), mm(3.6), mm(0.9), steps=2)


def _follower(bm):
    """Two cartridges at the top of the magazine, seen when the bolt is back, and the plate they lie on."""
    y = Y(558)
    r = round762.DIAMETER / 2
    top = (-mm(2.6), BORE_Z - mm(8.95) - r)
    below = (mm(4.0), top[1] - math.sqrt(round762.DIAMETER ** 2 - mm(6.6) ** 2))
    for x, z in (top, below):
        round762.build(bm, (x, y, z), (0, -1, 0), (0, 0, 1), 0, 1, sides=14)
    with mesh.material(2):
        mesh.box(bm, (-mm(10), Y(659), below[1] - r - mm(2)), (mm(10), Y(549), below[1] - r + mm(0.6)))


def _filled(bm):
    import bmesh
    _follower(bm)
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=20)


def build():
    steel, dark = shading.STEEL, shading.PHOSPHATE
    made("Receiver", _receiver, shading.RECEIVER, 0.3, angle=179, sharp=32, merge=mm(0.14), segments=1, cut=_receiver_cuts)
    made("Tang", _tang, dark, 0.2, angle=179, sharp=35, segments=1, cut=_tang_cuts)
    for name, spec in BASES.items():
        body, cut = _base(*spec)
        made(name, body, shading.BASE, 0.3, angle=40, merge=mm(0.12), segments=1, cut=cut)
    # the shroud only slides; the bolt is its child and turns inside it
    shroud = crease(made("BoltShroud", _shroud, [steel, shading.BOLT], 0.2, (0.0, Y(470), BORE_Z), 179, segments=1), 35)
    crease(made("Bolt", _bolt, [steel, shading.BOLT], 0.2, (0.0, Y(495), BORE_Z), 179, segments=1, parent=shroud), 38)
    crease(made("Safety", _safety, steel, 0.2, (-mm(13.7), *SAFETY_AT), 179, segments=1), 45)
    crease(made("Trigger", _trigger, steel, 0.2, (0.0, *TRIGGER_PIVOT), 179, segments=1), 50)
    crease(made("Rounds", _filled, [shading.BRASS, shading.COPPER, dark], 0.1, angle=179, segments=1), 50)
