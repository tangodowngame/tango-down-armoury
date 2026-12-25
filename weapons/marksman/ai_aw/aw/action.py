"""The flat-sided receiver and its rail, the bolt and the shroud that carries it and the safety, the trigger and the magazine catch."""
import math

from mathutils import Vector

from weapon_kit import mesh
from weapon_kit import rail as accessory_rail
from weapon_kit.shapes import crease, side_slab, turned

from . import frame, shading
from .frame import BORE_Z, BREECH_Y, P, RECEIVER, Y, Z, made, mm, pts

REAR, FRONT, TANG = 478.0, 707.0, 430.5
BRIDGE = 503.5  # where the right side ends, for the handle to come down behind
FLOOR = -16.5
SECTION = [(17.5, FLOOR), (17.5, 8.0), (10.4, 14.4)]
PORT = [(540, 133.8, 2.2), (623, 133.8, 2.2), (623, 157, 2.2), (540, 157, 2.2)]
RACE = mm(9.9)

BOLT_R, COLLAR_R = mm(9.4), mm(11.2)
SHROUD = [(432, 1.6), (433.8, 0.0), (447.6, 0.0), (448.2, 1.2), (450.6, 1.2), (451.2, 0.0), (474.6, 0.0), (476, 0.8)]
SHROUD_HALF, SHROUD_ROWS = 13.6, (132.7, 156.6)
# (x in mm, column, row, radius in mm) down the middle of the handle
ARM = [(-7.0, 495, 153, 5.4), (-15.0, 495, 157, 5.4), (-21.5, 495, 163.0, 5.3), (-28.0, 493.6, 169.8, 5.1),
       (-34.0, 489.8, 176.4, 4.7), (-38.6, 484.4, 182.0, 4.3), (-42.0, 478.5, 186.6, 4.3)]
KNOB, KNOB_R = (-46.0, 472.2, 191.9), mm(12.1)

SAFETY = (471.2, 13.9)  # column and x of the pin it turns on
WING = [(470, 142.4, 1), (451.6, 143.0, 1.4), (450.8, 155.4, 1.4), (470, 156.0, 1)]
TRIGGER_LINE = [(467, 209), (464.6, 217), (460.4, 225), (459.9, 233), (463, 241), (468.6, 246.6), (474.6, 249.4)]
TRIGGER_PIVOT = P(468, 207)
CATCH = [(516.4, 238, 0), (517.6, 257.8, 0.8), (521.6, 257.8, 0.8), (521.8, 238, 0)]
CATCH_PIVOT = P(519, 239)


def _receiver(bm):
    sec = SECTION + [(-x, z) for x, z in reversed(SECTION)]
    mesh.extrude_y(bm, [(mm(x), BORE_Z + mm(z)) for x, z in sec], Y(FRONT), Y(REAR))
    mesh.slab(bm, pts([(TANG, 157.4, 2), (REAR + 4, 157.4, 0), (REAR + 4, 171.5, 0), (TANG, 171.5, 1)]), -mm(14.6), mm(14.6),
              mm(1.2), steps=1)


def _receiver_cuts(bm):
    turned(bm, [(Y(FRONT + 2), mm(14.7)), (Y(FRONT - 4), mm(14.7))], BORE_Z, 24)
    turned(bm, [(BREECH_Y - mm(4), RACE), (Y(BRIDGE - 4), RACE)], BORE_Z, 28)
    turned(bm, [(Y(BRIDGE), mm(11.9)), (Y(TANG - 2), mm(11.9))], BORE_Z, 28)
    side_slab(bm, -1, pts(PORT), -mm(5.5), mm(40))
    # behind the bridge only the left wall and the roof are left
    mesh.box(bm, (-mm(40), Y(BRIDGE), Z(157.0)), (mm(11.7), Y(REAR - 6), BORE_Z + mm(11.9)))
    mesh.box(bm, (-mm(40), Y(BRIDGE), Z(162)), (-mm(14.2), Y(REAR - 6), Z(125)))
    mesh.box(bm, (-mm(40), Y(BRIDGE), Z(185)), (-mm(14.2), Y(REAR + 6), Z(157.0)))
    mesh.box(bm, (-mm(40), Y(BRIDGE), Z(185)), (-mm(6.6), Y(483.6), Z(150)))
    # the roof stops short on the right so that the handle can lift past it
    mesh.box(bm, (-mm(40), Y(BRIDGE), BORE_Z), (-mm(5.2), Y(REAR - 1), BORE_Z + mm(30)))
    mesh.box(bm, (-mm(12.3), Y(622.6), Z(190)), (mm(12.3), Y(526.8), Z(151)))


def _rail(bm):
    c0, c1 = frame.RAIL_COLS
    foot = frame.RECEIVER_TOP - mm(0.2) - frame.RAIL_TOP
    before = set(bm.verts)
    accessory_rail.rail(bm, Y(c1), Y(c0), foot, plain=(mm(39), mm(10)))
    for v in bm.verts:
        if v not in before:
            v.co.z += frame.RAIL_TOP


def _tube(bm, line, segs):
    """A round bar along (point, radius) stations."""
    at = [Vector(p) for p, _ in line]
    rings, u = [], None
    for i, (p, (_, r)) in enumerate(zip(at, line)):
        t = (at[min(i + 1, len(at) - 1)] - at[max(i - 1, 0)]).normalized()
        u = Vector((0, 1, 0)) if u is None else u
        u = (u - t * u.dot(t)).normalized()
        v = t.cross(u)
        rings.append([p + (u * math.cos(a) + v * math.sin(a)) * r for a in (2 * math.pi * k / segs for k in range(segs))])
    mesh.loft(bm, rings)


def _bolt(bm):
    with mesh.material(1):
        turned(bm, [(BREECH_Y + mm(1.4), mm(5.6)), (BREECH_Y + mm(1.4), mm(8.6)), (BREECH_Y + mm(2.2), BOLT_R),
                    (Y(500), BOLT_R)], BORE_Z, 28)
    turned(bm, [(Y(502.4), mm(10.6)), (Y(501.6), COLLAR_R), (Y(474), COLLAR_R)], BORE_Z, 24)
    _tube(bm, [((mm(x), *P(c, r)), mm(k)) for x, c, r, k in ARM], 14)
    x, c, r = KNOB
    line = [(-KNOB_R, 0.0)] + [(-KNOB_R * math.cos(math.pi * k / 14), KNOB_R * math.sin(math.pi * k / 14)) for k in range(1, 14)]
    a, b = Vector((mm(ARM[-1][0]), *P(*ARM[-1][1:3]))), Vector((mm(x), *P(c, r)))
    mesh.lathe(bm, line + [(KNOB_R, 0.0)], b, (b - a), 28)


def _shroud(bm):
    top, foot = SHROUD_ROWS
    mesh.loft(bm, [mesh.rounded_rect(Y(c), mm(SHROUD_HALF - d), Z(foot) + mm(d), Z(top) - mm(d), mm(2), mm(6), corner=3)
                   for c, d in SHROUD])
    with mesh.material(1):
        y = Y(433)
        mesh.lathe(bm, [(0, mm(2.2)), (Y(423.6) - y, mm(2.2)), (Y(423) - y, mm(1.7))], (0, y, Z(148.4)), (0, 1, 0), 12)


def _safety(bm):
    c, x = SAFETY
    y = Y(c)
    mesh.lathe(bm, [(0, mm(2.9)), (mm(0.5), mm(3.3)), (mm(12.0), mm(3.3)), (mm(12.6), mm(2.8))], (-mm(x), y, Z(153.8)),
               (0, 0, 1), 14)
    side_slab(bm, -1, pts(WING), mm(x + 1.0), mm(x + 3.0), mm(0.5))
    side_slab(bm, -1, pts([(457, 144.9, 1), (453.3, 144.9, 1), (453.3, 153.4, 1), (457, 153.4, 1)]), mm(x + 2.4), mm(x + 5.0),
              mm(0.6))


def _trigger(bm):
    line = mesh.fillet([(*P(c, r), mm(9)) for c, r in TRIGGER_LINE], 0.0, segs=4, closed=False)
    widths = [mm(3.4)] * (len(line) - 1) + [mm(2.2)]
    mesh.slab(bm, [(*p, 0.0) for p in mesh.strip(line, widths)], -mm(4.2), mm(4.2), mm(0.8), steps=1)


def _catch(bm):
    mesh.slab(bm, pts(CATCH), -mm(6.2), mm(6.2), mm(0.6), steps=1)


def build():
    steel = shading.STEEL
    made("Receiver", _receiver, shading.RECEIVER_STEEL, 0.35, angle=40, merge=mm(0.14), segments=1, cut=_receiver_cuts)
    crease(made("TopRail", _rail, steel, 0.25, angle=179, segments=1), 25)
    # the shroud slides and carries the bolt, which turns inside it
    shroud = crease(made("BoltShroud", _shroud, [steel, shading.BRIGHT], 0.2, (0.0, Y(454), BORE_Z), 179, segments=1), 40)
    crease(made("Bolt", _bolt, [steel, shading.BRIGHT], 0.2, (0.0, Y(490), BORE_Z), 179, segments=1, parent=shroud), 40)
    crease(made("Safety", _safety, shading.BOLTS, 0.2, (-mm(SAFETY[1]), Y(SAFETY[0]), Z(149.7)), 179, segments=1, parent=shroud), 40)
    crease(made("Trigger", _trigger, steel, 0.2, (0.0, *TRIGGER_PIVOT), 179, segments=1), 50)
    crease(made("MagCatch", _catch, steel, 0.2, (0.0, *CATCH_PIVOT), 179, segments=1), 50)
