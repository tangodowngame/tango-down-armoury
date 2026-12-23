from weapon_kit import mesh
from weapon_kit.hk_rifle import lower as group
from weapon_kit.hk_rifle import points
from weapon_kit.hk_rifle import receiver as rifle

from . import frame, furniture, lower, shading
from .frame import CAP, FRAME, GROUP, P, Y, Z, made, mm

WELL = [(401, 71, 2), (470.5, 71, 2), (468, 92, 4), (462.2, 116.5, 2), (457, 115.5, 1),
        (402, 92.5, 3)]
PANEL = [(412.5, 77.5, 4), (456.5, 77.5, 4), (458, 98, 4), (452.5, 108.3, 4), (411, 91, 5)]
PANEL_X = frame.WELL_HALF + mm(1.2)
BRIDGE = [(1136, 158, 1), (1172, 158, 1), (1172, 247, 1), (1128, 247, 1)]
BRIDGE_HALF = mm(10.4)
POCKET = [(403.2, 121), (460.8, 121), (464.6, 66), (404.6, 66)]
POCKET_HALF = mm(12.2)
CHANNEL = (Y(411), Y(617), frame.BORE_Z - mm(3.0), frame.BORE_Z + mm(8.6), mm(3.4))
CLAWS = ((Y(478.5), Y(494)), (Y(543), Y(558.5)))
SLOT = (Y(222), Y(353))
SLEEVE = (Y(343), Y(392))
TUBE_FRONT = frame.FRONT.Y(300)
# the cocking piece shows in the slot in two lengths, under the handle's pin and behind it
PIECES = ((Y(237), Y(248)), (Y(262), Y(352)))
ARMS = [(1466, 155, 1), (1541, 155, 1), (1541, 190, 2), (1466, 190, 2)]
CAP_FALL = 0.6
CARRIER_Y = frame.BREECH_Y + mm(22)
PRESS = rifle.Press(frame.SECTION, frame.BORE_Z, frame.BORE_Z + mm(6))


def _receiver(bm):
    rifle.shell(bm, PRESS, frame.RECEIVER_FRONT, CAP)
    mesh.slab(bm, points(FRAME, WELL), -frame.WELL_HALF, frame.WELL_HALF, mm(1.5), steps=2)
    mesh.slab(bm, points(GROUP, BRIDGE), -BRIDGE_HALF, BRIDGE_HALF, mm(1.0), steps=1)
    for side in (1, -1):
        x0, x1 = sorted((side * (frame.WELL_HALF - mm(1.2)), side * PANEL_X))
        mesh.slab(bm, points(FRAME, PANEL), x0, x1, mm(1.0), steps=1)


def _receiver_cuts(bm):
    rifle.channel(bm, frame.RECEIVER_HALF, *CHANNEL)
    group.pin_hole(bm, GROUP.P(*group.HOUSING_PIN), mm(4.6))
    mesh.prism(bm, [P(*p) for p in POCKET], -POCKET_HALF, POCKET_HALF)
    rifle.hollow(bm, Y(396), CAP.Y(1428), frame.BORE_Z, frame.TUBE_Z)
    rifle.port(bm, frame.RECEIVER_HALF, Y(413), Y(467), Z(51.5), Z(37.5))
    rifle.claw_dents(bm, CLAWS, Z(42), Z(35))


def _cap(bm):
    rifle.end_cap(bm, PRESS, CAP, furniture.STOCK.cap_edge, ARMS, frame.ARM_HALF, CAP_FALL)


def _cap_cuts(bm):
    rifle.channel(bm, frame.RECEIVER_HALF, *CHANNEL, inset=rifle.CAP_GROW)
    for at in lower.ARM_PINS:
        group.pin_hole(bm, at, mm(4.4))
    rifle.cap_dimples(bm, frame.DIMPLES)


def _tube(bm):
    nose = tuple(frame.FRONT.Y(c) - TUBE_FRONT for c in (355, 370))
    rifle.cocking_tube(bm, TUBE_FRONT, frame.TUBE_Z, frame.TUBE_R, nose,
                       tuple(y - TUBE_FRONT for y in SLEEVE))


def _pieces(bm):
    for y0, y1 in PIECES:
        rifle.cocking_piece(bm, y0, y1, frame.TUBE_Z)


def _carrier(bm):
    rifle.carrier(bm, CARRIER_Y, CAP.Y(1330), Y(399), frame.BORE_Z, frame.TUBE_Z)


def build():
    steel = shading.STEEL
    made("Receiver", _receiver, steel, 0.6, segments=1, cut=_receiver_cuts)
    made("EndCap", _cap, steel, 0.5, merge=mm(0.15), segments=1, cut=_cap_cuts)
    made("CockingTube", _tube, steel, 0.4, segments=1,
         cut=lambda bm: rifle.cocking_slot(bm, *SLOT, frame.TUBE_Z))
    made("CockingPiece", _pieces, shading.CARRIER, 0.3, segments=1)
    made("CockingHandle", lambda bm: rifle.cocking_handle(bm, frame.HANDLE, frame.TUBE_Z),
         [steel, shading.FURNITURE], 0.12, rifle.handle_pivot(frame.HANDLE), segments=1)
    made("BoltCarrier", _carrier, shading.CARRIER, 0.2, (0.0, CARRIER_Y, frame.BORE_Z), segments=1)
