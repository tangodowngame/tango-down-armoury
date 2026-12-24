from weapon_kit import mesh
from weapon_kit.hk_rifle import lower as group
from weapon_kit.hk_rifle import points
from weapon_kit.hk_rifle import receiver as rifle

from . import frame, furniture, lower, shading
from .frame import FRAME, P, Y, Z, fixed, made, mm

WELL = [(983, 152, 2), (1147, 152, 2), (1140, 200, 4), (1128, 250, 2), (1118, 247.5, 1),
        (985, 195, 3)]
PANEL = [(1003, 163, 5), (1121, 163, 5), (1126, 214, 5), (1111, 226, 6), (1008, 190, 7)]
PANEL_X = frame.WELL_HALF + mm(1.2)
BRIDGE = [(1136, 155, 1), (1172, 155, 1), (1172, 247, 1), (1128, 247, 1)]
BRIDGE_HALF = mm(10.4)
POCKET = [(990, 262), (1124.5, 262), (1131, 140), (996.5, 140)]
POCKET_HALF = mm(13.4)
CHANNEL = (Y(1000), Y(1516), Z(138.5), Z(118.5), mm(3.4))
CLAWS = ((Y(1200), Y(1235)), (Y(1338), Y(1371)))
SLOT = (Y(556), Y(868))
TUBE_FRONT = Y(300)
ARMS = [(1421, 157, 1), (1541, 157, 1), (1541, 198, 2), (1421, 198, 2)]
CARRIER_Y = frame.BREECH_Y + mm(22)
PRESS = rifle.Press(frame.SECTION, frame.BORE_Z, Z(118))


def _receiver(bm):
    rifle.shell(bm, PRESS, Y(frame.RECEIVER_FRONT), FRAME)
    mesh.slab(bm, points(FRAME, WELL), -frame.WELL_HALF, frame.WELL_HALF, mm(1.5), steps=2)
    mesh.slab(bm, points(FRAME, BRIDGE), -BRIDGE_HALF, BRIDGE_HALF, mm(1.0), steps=1)
    for side in (1, -1):
        x0, x1 = sorted((side * (frame.WELL_HALF - mm(2.5)), side * PANEL_X))
        mesh.slab(bm, points(FRAME, PANEL), x0, x1, mm(1.0), steps=1)


def _receiver_cuts(bm):
    rifle.channel(bm, frame.RECEIVER_HALF, *CHANNEL)
    group.pin_hole(bm, P(*group.HOUSING_PIN), mm(4.6))
    mesh.prism(bm, [P(*p) for p in POCKET], -POCKET_HALF, POCKET_HALF)
    rifle.hollow(bm, Y(966), Y(1428), frame.BORE_Z, frame.TUBE_Z)
    rifle.port(bm, frame.RECEIVER_HALF, Y(1000), Y(1152), Z(105), Z(75))
    rifle.claw_dents(bm, CLAWS, Z(85), Z(71))


def _cap(bm):
    rifle.end_cap(bm, PRESS, FRAME, furniture.STOCK.cap_edge, ARMS, frame.ARM_HALF)


def _cap_cuts(bm):
    rifle.channel(bm, frame.RECEIVER_HALF, *CHANNEL, inset=rifle.CAP_GROW)
    for at in lower.ARM_PINS:
        group.pin_hole(bm, at, mm(4.4))
    rifle.cap_dimples(bm, FRAME)


def _tube(bm):
    at = lambda col: Y(col) - TUBE_FRONT
    rifle.cocking_tube(bm, TUBE_FRONT, frame.TUBE_Z, frame.TUBE_R, (at(355), at(370)),
                       (at(846), at(962)))


def _carrier(bm):
    rifle.carrier(bm, CARRIER_Y, Y(1330), Y(972), frame.BORE_Z, frame.TUBE_Z)


def build():
    steel = shading.STEEL
    made("Receiver", _receiver, steel, 0.6, segments=1, cut=_receiver_cuts)
    fixed("EndCap", _cap, steel, 0.6, segments=1, cut=_cap_cuts)
    made("CockingTube", _tube, steel, 0.4, segments=1,
         cut=lambda bm: rifle.cocking_slot(bm, *SLOT, frame.TUBE_Z))
    made("CockingPiece", lambda bm: rifle.cocking_piece(bm, Y(590), Y(735), frame.TUBE_Z),
         shading.CARRIER, 0.3, segments=1)
    made("CockingHandle", lambda bm: rifle.cocking_handle(bm, FRAME, frame.TUBE_Z),
         [steel, shading.FURNITURE], 0.12, rifle.handle_pivot(FRAME), segments=1)
    made("BoltCarrier", _carrier, shading.CARRIER, 0.2, (0.0, CARRIER_Y, frame.BORE_Z), segments=1)
