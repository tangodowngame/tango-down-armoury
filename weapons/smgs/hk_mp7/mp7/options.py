"""The add-ons: the red dot sight on a clamp of its own, and the shared rifle suppressor with the bush that fits it
to this gun's narrow collar."""
from attachments import cco
from attachments.cans import RifleCan
from weapon_kit import mesh, rail
from weapon_kit.maker import TURNED
from weapon_kit.shapes import crease

from . import frame, shading
from .frame import Y, made, mm

SADDLE_TOP = frame.RAIL_TOP + mm(2.6)
SIGHT_Z = SADDLE_TOP + cco.FOOT
SIGHT_Y = Y(742) - cco.LENGTH / 2

CAN_REAR = Y(151.0)
SEAT = CAN_REAR - frame.MUZZLE_Y
COLLAR_R = mm(7.7)


def _saddle(bm):
    y0, y1 = (SIGHT_Y + y for y in cco.FOOT_Y)
    rail.saddle(bm, y0, y1, frame.RAIL_TOP, SADDLE_TOP)


def _bush(bm):
    r = RifleCan.THROAT_R - mm(0.1)
    y1 = CAN_REAR - mm(1.4)
    prof = [(0, COLLAR_R), (0, r), (mm(9), r), (mm(9), mm(9.6)), (mm(11.2), mm(9.6)), (mm(11.2), COLLAR_R)]
    mesh.lathe(bm, prof, (0, y1 - mm(9), frame.BORE_Z), (0, 1, 0), 28, closed=True)


def build():
    saddle = made.into(frame.SIGHT)("M68Saddle", _saddle, shading.RAIL, 0.4, segments=1, angle=60)
    cco.place(frame.SIGHT, frame.PREFIX, (0.0, SIGHT_Y, SIGHT_Z), parent=saddle)
    crease(made.into(frame.SUPPRESSOR)("CanBush", _bush, shading.HIDER, 0.2, segments=1, angle=TURNED))
    RifleCan.place(frame.SUPPRESSOR, frame.PREFIX, (0.0, frame.MUZZLE_Y, frame.BORE_Z), SEAT)
