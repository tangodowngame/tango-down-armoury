from weapon_kit import mesh
from weapon_kit.shotgun import TURNED, points, shell
from weapon_kit.shotgun import receiver as shotgun

from . import frame, shading
from .frame import FRAME, P, Y, Z, made, mm

HALF = frame.RECEIVER_HALF
FLOOR_ROW, NOSE_ROW, ROOF_ROW = 210.5, 230.8, 61.5
REAR, FRONT = 862.0, 1467.0
# (col, floor row, roof row), level
STATIONS = [(REAR, 210.5, 108.0), (881, 210.5, 97.5), (942, 210.5, 62.4), (948, 210.5, ROOF_ROW),
            (1402, 210.5, ROOF_ROW), (1405.5, 217, ROOF_ROW), (1409, 225, ROOF_ROW),
            (1414, NOSE_ROW, ROOF_ROW), (FRONT, NOSE_ROW, ROOF_ROW)]
# behind this line stands the grip or the stock
JOINT = [(820, 40), (866.2, 40), (917.3, 240), (820, 240)]
HOLLOW = (955.0, 1447.0, 71.5, 203.0)
HOLLOW_HALF = mm(13.5)
PORT = [(1074, 102, 3.8), (1228, 102, 0), (1228, 63.5, 4.5), (1429, 63.5, 4.5),
        (1429, 122.5, 4.5), (1074, 122.5, 3.8)]
LOADING = (1188.0, 1405.0)
LOADING_HALF = mm(12.2)
PINS = ((1151, 165),)

BOLT = (1437.0, 1205.0)
BOLT_ROWS = (138.0, 74.2)
HANDLE = (1366.0, 112.5)
HANDLE_REACH = mm(35.0)
RELEASE = (1366, 163)

PLATE = [(914, 208, 0.5), (1183, 206, 0.5), (1183, 227, 1), (914, 226, 1)]
BLOCK = [(1062, 212, 1), (1174, 212, 0), (1172, 223, 0), (1160, 228, 3), (1130, 233.5, 6),
         (1111, 243, 5), (1098, 256, 5), (1088, 271, 4), (1072, 262, 2), (1070, 245, 3),
         (1062, 229, 2)]
BOW = [(921, 215), (934, 245), (947, 270), (960, 285), (985, 291), (1030, 290), (1062, 284),
       (1080, 268), (1087, 250), (1090, 228)]
WEB = [(914, 214, 0), (950, 214, 0), (944, 236, 1), (940, 250, 1), (934, 248, 1)]
GROUP_HALF, BLOCK_HALF = mm(11.0), mm(8.0)
TRIGGER = [(966, 217), (967, 240), (967.5, 255), (972, 270), (982, 281)]
TRIGGER_WIDTHS = [mm(w) for w in (8.0, 5.4, 4.2, 3.6, 2.4)]
TRIGGER_SLOT = (951.0, 985.0)
SAFETY = P(1084, 219)

LIFTER = (LOADING[1] - 5, LOADING[0] + 5)
LIFTER_HALF = LOADING_HALF - mm(0.7)
# the left wall runs down past the port, dark behind the lifter in the picture
LIP = [(1178, 203, 0), (1414, 203, 0), (1414, 229, 0.5), (1178, 226.8, 0.5)]
LIP_X = (mm(12.6), mm(16.2))
LIFTER_ROW = 209.0
LIFTER_DROP = -4.0


def _receiver(bm):
    shotgun.body(bm, [(Y(c), Z(b), Z(t)) for c, b, t in STATIONS], HALF, mm(7.5), mm(9.0), 4)
    mesh.slab(bm, points(FRAME, LIP), *LIP_X, mm(1.2), steps=1)


def _receiver_cuts(bm):
    mesh.prism(bm, [P(*p) for p in JOINT], -mm(30), mm(30))
    c0, c1, r0, r1 = HOLLOW
    shotgun.hollow(bm, Y(c1), Y(c0), Z(r1), Z(r0), HOLLOW_HALF, mm(7.0))
    mesh.prism(bm, mesh.fillet(points(FRAME, PORT), 0.0, 5), -mm(30), -mm(10))
    shotgun.loading_port(bm, Y(LOADING[1]), Y(LOADING[0]), Z(FLOOR_ROW), LOADING_HALF, mm(8))
    front, back = Y(FRONT + 8), Y(HOLLOW[1] - 8)
    mesh.cylinder(bm, (0, front, frame.BORE_Z), (0, back, frame.BORE_Z), mm(13.0), 32)
    mesh.cylinder(bm, (0, front, frame.TUBE_Z), (0, Y(1398), frame.TUBE_Z),
                  frame.TUBE_R + mm(0.4), 32)


def _pins(bm):
    shotgun.pins(bm, [P(*p) for p in PINS], HALF, mm(2.6), proud=mm(1.2), seat=mm(2.4))


def _release(bm):
    """The bolt release button, right side only."""
    y, z = P(*RELEASE)
    mesh.lathe(bm, [(0.0, 0.0), (0.0, mm(3.8)), (mm(3.6), mm(3.8)), (mm(4.2), mm(3.2)),
                    (mm(4.2), 0.0)], (-HALF + mm(2.4), y, z), (-1, 0, 0), 20)


def _group(bm):
    mesh.slab(bm, points(FRAME, PLATE), -GROUP_HALF, GROUP_HALF, mm(1.0), steps=1)


def _guard(bm):
    mesh.slab(bm, points(FRAME, BLOCK), -BLOCK_HALF, BLOCK_HALF, mm(2.4), steps=2)
    mesh.slab(bm, points(FRAME, WEB), -mm(4.6), mm(4.6), mm(0.8), steps=1)
    line = mesh.fillet([P(*p) for p in BOW], mm(12), segs=9, closed=False)
    mesh.slab(bm, mesh.strip(line, mm(3.6)), -mm(6.0), mm(6.0), mm(1.2), steps=1)


def _group_cuts(bm):
    mesh.box(bm, (-mm(3.7), Y(TRIGGER_SLOT[1]), Z(236)), (mm(3.7), Y(TRIGGER_SLOT[0]), Z(214.5)))


def _trigger(bm):
    shotgun.trigger(bm, [P(*p) for p in TRIGGER], TRIGGER_WIDTHS, mm(3.2), mm(1.2))


def _safety(bm):
    """The cross bolt behind the bow's front, with the red ring that shows when it is off."""
    y, z = SAFETY
    r, face = mm(3.2), GROUP_HALF
    ends = (face + mm(2.0), face + mm(1.2), face + mm(0.4))
    xs = [-x for x in ends] + list(reversed(ends))
    mesh.lathe(bm, [(xs[0], 0.0)] + [(x, r) for x in xs] + [(xs[-1], 0.0)], (0.0, y, z),
               (1, 0, 0), 16)
    for f in bm.faces:
        x = abs(f.calc_center_median().x)
        if ends[2] < x < ends[1]:
            f.material_index = 1


def _bolt(bm):
    shotgun.bolt(bm, Y(BOLT[0]), Y(BOLT[1]), Z(BOLT_ROWS[0]), Z(BOLT_ROWS[1]), mm(12.7), mm(6.4),
                 (Y(HANDLE[0]), Z(HANDLE[1])), HANDLE_REACH, mm(4.6), mm(3.1))


def _bolt_cuts(bm):
    """The dished end of the handle, and the groove along the carrier's shoulder."""
    y, z = Y(HANDLE[0]), Z(HANDLE[1])
    mesh.lathe(bm, [(0.0, 0.0), (0.0, mm(1.6)), (mm(3.0), mm(2.6)), (mm(3.0), 0.0)],
               (-HANDLE_REACH + mm(1.6), y, z), (-1, 0, 0), 16)
    top = Z(98.0)
    mesh.box(bm, (-mm(16), Y(BOLT[0] - 8), top - mm(0.6)),
             (-mm(11.9), Y(BOLT[1] + 8), top + mm(0.6)))


def _tilted(bm):
    """The lifter rests with its fork hanging out of the loading port."""
    return mesh.transformed(bm, mesh.about((0.0, Y(LIFTER[1]), Z(LIFTER_ROW)), (1, 0, 0),
                                           -LIFTER_DROP))


def _lifter(bm):
    with _tilted(bm):
        shotgun.lifter(bm, Y(LIFTER[0]), Y(LIFTER[1]), Z(LIFTER_ROW), LIFTER_HALF)


def _lifter_cuts(bm):
    with _tilted(bm):
        shotgun.lifter_fork(bm, Y(LIFTER[0]), Z(LIFTER_ROW), mm(5.0))


SHELL_AT = (0.0, frame.TUBE_REAR_Y - mm(1.0), frame.TUBE_Z)


def build():
    alloy, steel = shading.ALLOY, shading.STEEL
    made("Receiver", _receiver, alloy, 0.4, merge=mm(0.15), sharp=35, segments=1,
         cut=_receiver_cuts)
    made("ReceiverPins", _pins, steel, 0.2, segments=1)
    made("BoltRelease", _release, steel, 0.2, (0.0, *P(*RELEASE)), TURNED)
    made("TriggerGroup", _group, alloy, 0.3, segments=1, cut=_group_cuts)
    made("TriggerGuard", _guard, alloy, 0.3, segments=1)
    made("Trigger", _trigger, steel, 0.3, (0.0, *P(966, 219)), segments=1)
    made("Safety", _safety, [steel, shading.HULL], 0.2, (0.0, *SAFETY), segments=1)
    made("Bolt", _bolt, shading.BRIGHT, 0.3, (0.0, Y(BOLT[0]), frame.BORE_Z), segments=1,
         merge=mm(0.15), cut=_bolt_cuts)
    made("Lifter", _lifter, shading.BRIGHT, 0.25, (0.0, Y(LIFTER[1]), Z(LIFTER_ROW) + mm(1)),
         segments=1, cut=_lifter_cuts)
    made("Shell", shell.build(SHELL_AT), [shading.BRASS, shading.HULL], 0.2, SHELL_AT, TURNED)
