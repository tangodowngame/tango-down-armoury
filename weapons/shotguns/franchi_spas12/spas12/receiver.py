from weapon_kit import mesh
from weapon_kit.shotgun import points, shell
from weapon_kit.shotgun import receiver as shotgun

from . import frame, shading
from .frame import FRAME, P, Y, Z, made, mm

HALF = frame.RECEIVER_HALF
FLOOR_ROW = 104.0
FRONT = 598.0
STATIONS = [(364, 104, 42.2), (368, 104, 41.0), (384, 104, 36.7), (569, 104, 36.7),
            (578, 108.6, 36.7), (FRONT, 108.6, 36.7)]
# behind this line stands the grip
REAR = [(340, 20), (366.3, 20), (383.5, 104), (383.5, 120), (340, 120)]
HOLLOW = (391.0, FRONT + 4, 40.6, 101.6)
HOLLOW_HALF = mm(14.0)
PORT = [(436, 59.6, 3.4), (492, 59.6, 0), (492, 43.5, 9), (576, 43.5, 9), (576, 67.4, 1.5),
        (436, 67.4, 3.4)]
LOADING = (497.0, 572.0)
LOADING_HALF = mm(12.2)
PINS = ((398, 91), (453, 91))
RELEASE = [(575, 86.4, 4), (592, 86.4, 4), (592, 95.8, 4), (575, 95.8, 4)]

BOLT = (571.0, 494.0)
BOLT_ROWS = (67.0, 42.4)
HANDLE = (552.0, 63.5)
HANDLE_REACH = mm(31.0)

PLATE = [(383.5, 102.8, 0.5), (489, 102.8, 0.5), (489, 108.2, 1), (383.5, 108.2, 1)]
BLOCK = [(444.5, 103.2, 1), (489, 103.2, 0.5), (487.5, 113, 3), (483, 122, 3), (449, 131.7, 2),
         (444.5, 126, 2)]
BOW = [(387.5, 106), (390.5, 124), (395, 138.4), (409, 142.8), (422, 145.8), (433, 143.8),
       (441.5, 136.8), (446.5, 127)]
GROUP_HALF = mm(11.0)
TRIGGER = [(398.5, 103), (398.6, 113), (400, 123), (403.3, 131), (408.3, 137)]
TRIGGER_WIDTHS = [mm(w) for w in (7.0, 6.4, 5.2, 4.0, 2.8)]
TRIGGER_SLOT = (390.5, 406.0)
LEVER = [(471, 105, 1), (489, 105, 0), (507, 104.9, 1), (509, 107.5, 1.5), (504, 110.2, 1),
         (490, 111.4, 2), (485, 113, 2), (473, 113, 3)]
LEVER_AXIS = P(478.5, 108.5)


def _receiver(bm):
    shotgun.body(bm, [(Y(c), Z(b), Z(t)) for c, b, t in STATIONS], HALF, mm(2.5), mm(10.5), 4)


def _receiver_cuts(bm):
    mesh.prism(bm, [P(*p) for p in REAR], -mm(30), mm(30))
    c0, c1, r0, r1 = HOLLOW
    shotgun.hollow(bm, Y(c1), Y(c0), Z(r1), Z(r0), HOLLOW_HALF, mm(8.5))
    mesh.prism(bm, mesh.fillet(points(FRAME, PORT), 0.0, 5), -mm(30), -mm(10))
    shotgun.loading_port(bm, Y(LOADING[1]), Y(LOADING[0]), Z(FLOOR_ROW), LOADING_HALF, mm(8))
    mesh.box(bm, (-mm(6), Y(TRIGGER_SLOT[1] + 3), Z(108)),
             (mm(6), Y(TRIGGER_SLOT[0]) - mm(1.6), Z(98)))


def _pins(bm):
    shotgun.pins(bm, [P(*p) for p in PINS], HALF, proud=mm(1.7), seat=mm(2.4))


def _release(bm):
    mesh.slab(bm, points(FRAME, RELEASE), -HALF - mm(1.7), -HALF + mm(1.5), mm(0.6), steps=1)


def _group(bm):
    mesh.slab(bm, points(FRAME, PLATE), -GROUP_HALF, GROUP_HALF, mm(0.6), steps=1)
    mesh.slab(bm, points(FRAME, BLOCK), -GROUP_HALF, GROUP_HALF, mm(2.0), steps=2)
    line = mesh.fillet([P(*p) for p in BOW], mm(12), segs=9, closed=False)
    mesh.slab(bm, mesh.strip(line, mm(2.6)), -mm(5.0), mm(5.0), mm(0.9), steps=1)


def _group_cuts(bm):
    mesh.box(bm, (-mm(3.6), Y(TRIGGER_SLOT[1]), Z(110)), (mm(3.6), Y(TRIGGER_SLOT[0]), Z(100)))


def _trigger(bm):
    shotgun.trigger(bm, [P(*p) for p in TRIGGER], TRIGGER_WIDTHS, mm(3.1), mm(1.2))


def _lever(bm):
    mesh.slab(bm, points(FRAME, LEVER), -HALF - mm(1.6), -GROUP_HALF + mm(1.0), mm(0.8), steps=1)


def _bolt(bm):
    shotgun.bolt(bm, Y(BOLT[0]), Y(BOLT[1]), Z(BOLT_ROWS[0]), Z(BOLT_ROWS[1]), mm(13.2), mm(8.0),
                 P(*HANDLE), HANDLE_REACH)


def _bolt_cuts(bm):
    for row in (52.0, 57.0):
        z = Z(row)
        mesh.box(bm, (-mm(16), Y(BOLT[0] + 9), z - mm(0.7)),
                 (-mm(12.2), Y(BOLT[1] - 9), z + mm(0.7)))


LIFTER = (LOADING[1] - 1.5, LOADING[0] + 1.5)
LIFTER_HALF = LOADING_HALF - mm(0.7)


def _lifter(bm):
    shotgun.lifter(bm, Y(LIFTER[0]), Y(LIFTER[1]), Z(FLOOR_ROW) + mm(0.4), LIFTER_HALF)


def _lifter_cuts(bm):
    shotgun.lifter_fork(bm, Y(LIFTER[0]), Z(FLOOR_ROW), mm(5.0))


SHELL_AT = (0.0, frame.TUBE_REAR_Y - mm(1.0), frame.TUBE_Z)


def build():
    alloy, steel = shading.ALLOY, shading.STEEL
    made("Receiver", _receiver, alloy, 0.5, merge=mm(0.15), segments=1, cut=_receiver_cuts)
    made("ReceiverPins", _pins, steel, 0.2, segments=1)
    made("BoltRelease", _release, steel, 0.2, segments=1)
    made("TriggerGroup", _group, alloy, 0.3, segments=1, cut=_group_cuts)
    made("Trigger", _trigger, steel, 0.3, (0.0, *P(399, 103)), segments=1)
    made("Safety", _lever, steel, 0.2, (0.0, *LEVER_AXIS), segments=1)
    made("Bolt", _bolt, shading.BRIGHT, 0.3, (0.0, Y(BOLT[0]), frame.BORE_Z), segments=1,
         merge=mm(0.15), cut=_bolt_cuts)
    made("Lifter", _lifter, steel, 0.25, (0.0, Y(LIFTER[1]), Z(FLOOR_ROW) + mm(1)), segments=1,
         cut=_lifter_cuts)
    made("Shell", shell.build(SHELL_AT), [shading.BRASS, shading.HULL], 0.2, SHELL_AT, 179.0)
