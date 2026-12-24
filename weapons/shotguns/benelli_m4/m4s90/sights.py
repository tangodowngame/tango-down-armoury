"""The rail along the receiver's roof, the ghost ring rear sight, the winged front post, and the
shared CCO as an option on the rail."""
from attachments import cco
from weapon_kit import mesh, rail
from weapon_kit.shotgun import points
from weapon_kit.shotgun.receiver import stadium

from . import frame, shading
from .frame import FRAME, P, Y, Z, made, mm, optic

RAIL = (1109.0, 1463.0)
RAIL_FOOT_ROW = 63.5
FOOT_HALF = mm(8.9)

WING = [(954, 66, 0), (954, 62, 0), (957, 45, 6), (965, 28, 10), (980, 10, 10), (992, 4.5, 6),
        (1003, 6, 6), (1022, 22, 25), (1045, 30.5, 25), (1066, 31.5, 0), (1088, 31.5, 2),
        (1093, 42, 6), (1096, 66, 0)]
WING_X = (mm(9.0), mm(11.6))
BASE = [(955, 66, 0), (957, 50, 1), (1092, 50, 1), (1095, 66, 0)]
WINDOW = (982.0, 1003.0, 18.0, 52.0)
RING = P(992, 22)
RING_R, RING_HOLE, RING_T = mm(5.2), mm(2.6), mm(2.8)
STALK = [(984, 53, 0), (984, 34, 1), (1000, 34, 1), (1000, 53, 0)]
WINDAGE, PIN = P(993, 37), P(1060, 39)

FRAME_PTS = [(2536, 75, 0), (2536, 69, 0.5), (2545, 60, 1), (2549, 47, 3), (2551, 35.5, 0.6),
             (2616, 34, 0.6), (2622, 50, 6), (2632, 60, 6), (2642, 65, 1), (2642, 75, 0)]
FRAME_HALF = mm(7.0)
ARCH = [(2553, 48, 1), (2606, 48, 2), (2615, 61.5, 1.5), (2550, 61.5, 1)]
EAR = [(2550, 36, 0), (2551, 32, 0.5), (2560, 10.5, 1.5), (2578, 11, 6), (2600, 18, 6),
       (2608, 28, 2), (2609, 36, 0)]
EAR_X = (mm(4.6), mm(7.0))
POST = [(2562, 38, 0), (2562, 15, 0.4), (2570, 15, 0.4), (2578, 38, 0)]
POST_HALF = mm(1.5)
SCREW = (2572.0, 42.0, 59.0)

SADDLE_TOP = frame.RAIL_TOP + mm(2.6)
SIGHT_Y = Y(RAIL[1]) - mm(4)
SIGHT_AT = (0.0, SIGHT_Y, SADDLE_TOP + cco.FOOT)


def _rail(bm):
    y0, y1 = Y(RAIL[1]), Y(RAIL[0])
    foot = Z(RAIL_FOOT_ROW)
    with mesh.transformed(bm, mesh.Matrix.Translation((0, 0, frame.RAIL_TOP))):
        rail.rail(bm, y0, y1, foot + mm(1.2) - frame.RAIL_TOP)
    mesh.box(bm, (-FOOT_HALF, y0 + mm(1.3), foot), (FOOT_HALF, y1 - mm(1.3), Z(55.5)))


def _rear(bm):
    mesh.slab(bm, points(FRAME, BASE), -WING_X[0] - mm(0.4), WING_X[0] + mm(0.4), 0.0)
    for side in (1, -1):
        x0, x1 = sorted((side * WING_X[0], side * WING_X[1]))
        mesh.slab(bm, points(FRAME, WING), x0, x1, mm(0.5), steps=1)


def _rear_cuts(bm):
    mesh.prism(bm, stadium(P, *WINDOW, 10.4, 6), -mm(30), mm(30))


def _ghost_ring(bm):
    y, z = RING
    mesh.lathe(bm, [(0, RING_HOLE + mm(0.5)), (0, RING_R - mm(0.4)), (mm(0.4), RING_R),
                    (RING_T - mm(0.4), RING_R), (RING_T, RING_R - mm(0.4)),
                    (RING_T, RING_HOLE + mm(0.5)), (RING_T / 2, RING_HOLE)],
               (0, y - RING_T / 2, z), (0, 1, 0), 24, closed=True)
    mesh.slab(bm, points(FRAME, STALK), -mm(3.4), mm(3.4), mm(0.6), steps=1)


def _rear_screws(bm):
    y, z = WINDAGE
    mesh.cylinder(bm, (-mm(10.4), y, z), (mm(10.4), y, z), mm(3.4), 16)
    y, z = PIN
    mesh.cylinder(bm, (-WING_X[1] - mm(1.1), y, z), (WING_X[1] + mm(1.1), y, z), mm(1.5), 10)


def _rear_screw_cuts(bm):
    """The windage screw's driver slot."""
    y, z = WINDAGE
    for x0, x1 in ((-mm(12), -mm(9.6)), (mm(9.6), mm(12))):
        with mesh.transformed(bm, mesh.about((0, y, z), (1, 0, 0), 40)):
            mesh.box(bm, (x0, y - mm(5), z - mm(0.5)), (x1, y + mm(5), z + mm(0.5)))


def _front(bm):
    mesh.slab(bm, points(FRAME, FRAME_PTS), -FRAME_HALF, FRAME_HALF, mm(0.6), steps=1)
    for side in (1, -1):
        x0, x1 = sorted((side * EAR_X[0], side * (EAR_X[1] - mm(0.6))))
        mesh.slab(bm, points(FRAME, EAR), x0, x1, mm(0.4), steps=1)


def _front_cuts(bm):
    mesh.prism(bm, mesh.fillet(points(FRAME, ARCH), 0.0, 3), -mm(20), mm(20))


def _post(bm):
    """The blade between the ears, on the screw that shows in the arch below."""
    mesh.slab(bm, points(FRAME, POST), -POST_HALF, POST_HALF, mm(0.3), steps=1)
    c, top, foot = SCREW
    z = P(c, foot)[1]
    mesh.lathe(bm, [(0, 0), (0, mm(1.4)), (mm(2.2), mm(2.7)), (P(c, top)[1] - z, mm(2.7)),
                    (P(c, top)[1] - z, 0)], (0, Y(c), z), (0, 0, 1), 12)


def _clamp(bm):
    y0, y1 = (SIGHT_Y + y for y in cco.FOOT_Y)
    rail.saddle(bm, y0, y1, frame.RAIL_TOP, SADDLE_TOP)


def build():
    steel = shading.STEEL
    made("Rail", _rail, shading.ALLOY, 0.25, segments=1)
    made("RearSight", _rear, steel, 0.25, merge=mm(0.12), sharp=35, segments=1, cut=_rear_cuts)
    made("GhostRing", _ghost_ring, steel, 0.2, (0.0, *WINDAGE), segments=1, angle=60)
    made("RearSightScrews", _rear_screws, steel, 0.2, segments=1, cut=_rear_screw_cuts)
    made("FrontSight", _front, steel, 0.25, merge=mm(0.12), sharp=35, segments=1, cut=_front_cuts)
    made("FrontPost", _post, steel, 0.2, segments=1, angle=60)
    clamp = optic("M68Clamp", _clamp, steel, 0.3, SIGHT_AT, segments=1)
    cco.place(frame.M68, frame.PREFIX, SIGHT_AT, parent=clamp)
