import math

from mathutils import Vector

from weapon_kit import hk, mesh
from weapon_kit.hk_rifle import lower as group
from weapon_kit.hk_rifle import points

from . import frame, shading
from .frame import FRAME, P, made, mm

HALF = frame.HOUSING_HALF
HOUSING = [(1163, 158, 1), (1424, 158, 1), (1424, 194, 2), (1394, 196, 10), (1370, 212, 14),
           (1364, 238, 10), (1350, 249, 8), (1138, 249, 3), (1138, 226, 6), (1161, 208, 6)]
WINDOWS = ((1209, 1225), (1316, 1329))
ARM_PINS = (P(1444, 178), P(1493, 178))
GRIP = hk.Grip([P(*p) for p in group.FRONT_STRAP], [P(*p) for p in group.BACK_STRAP],
               group.GRIP_HALF, **group.GRIP_SHAPE)
# the tang behind the housing: (front, back, half width)
TANG = (((1404, 190), (1425, 191), 6.5), ((1393, 199), (1426, 204), 9.5),
        ((1378, 206), (1410, 215), 11.0), ((1354, 219), (1399, 226), 11.3),
        ((1325, 239), (1393, 239), 11.8))
SCREW = (1393.0, 309.0)


def _housing(bm):
    mesh.slab(bm, points(FRAME, HOUSING), -HALF, HALF, mm(1.8), steps=2)


def _housing_cuts(bm):
    group.pin_hole(bm, P(*group.HOUSING_PIN), mm(3.4))
    group.trigger_slot(bm, FRAME)
    for c0, c1 in WINDOWS:
        for side in (1, -1):
            x0, x1 = sorted((side * (HALF - mm(1.0)), side * (HALF + mm(3))))
            mesh.prism(bm, mesh.fillet([P(c0, 229), P(c1, 229), P(c1, 240), P(c0, 240)], mm(1.3), 2),
                       x0, x1)


def _tang_ring(front, back, half):
    front, back = Vector(P(*front)), Vector(P(*back))
    pts = []
    for k in range(GRIP.count):
        a = 2 * math.pi * k / GRIP.count
        c, s = math.cos(a), math.sin(a)
        n = 2 / 3.0
        u = 0.5 * (1 - math.copysign(abs(c) ** n, c))
        y, z = front + (back - front) * u
        pts.append((math.copysign(abs(s) ** n, s) * mm(half), y, z))
    return pts


def _grip(bm):
    GRIP.build(bm, [_tang_ring(*t) for t in TANG])


def _grip_screw(bm):
    y, z = P(*SCREW)
    x = group.GRIP_HALF - mm(3)
    mesh.lathe(bm, [(0, 0), (0, mm(4.6)), (mm(6.4), mm(4.6)), (mm(7.0), mm(4.0)), (mm(7.0), 0)],
               (-x, y, z), (-1, 0, 0), 18)


def _grip_screw_cuts(bm):
    y, z = P(*SCREW)
    with mesh.transformed(bm, mesh.about((0, y, z), (1, 0, 0), 24)):
        mesh.box(bm, (-group.GRIP_HALF - mm(8), y - mm(6), z - mm(0.6)),
                 (-group.GRIP_HALF - mm(2.4), y + mm(6), z + mm(0.6)))


def _guard(bm):
    line = mesh.fillet([(*P(1180, 243), 0), (*P(1181.5, 262), mm(12)), (*P(1192, 302), mm(9)),
                        (*P(1208, 315.5), mm(7)), (*P(1274, 315.5), mm(14)),
                        (*P(1322, 288), 0)], 0.0, segs=5, closed=False)
    mesh.slab(bm, mesh.strip(line, mm(3.0)), -mm(5.0), mm(5.0), mm(1.2), steps=2)


def build():
    steel = shading.STEEL
    made("TriggerHousing", _housing, steel, 0.3, segments=1, cut=_housing_cuts)
    made("Grip", _grip, shading.FURNITURE, 0.2, segments=1)
    made("GripScrew", _grip_screw, steel, 0.25, segments=1, cut=_grip_screw_cuts)
    made("TriggerGuard", _guard, steel, 0.3, segments=1)
    group.build(made, steel, FRAME, HALF, frame.WELL_HALF, ARM_PINS, frame.ARM_HALF)
