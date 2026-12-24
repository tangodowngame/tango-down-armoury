"""The forend and the steel collar behind it. The M4 loads itself, so neither moves."""
import math

from weapon_kit import mesh
from weapon_kit.shotgun.furniture import at, wrap_groove

from . import frame, shading
from .frame import Y, Z, made, mm

REAR, FRONT = 1467.2, 1989.0
TOP_ROW = 101.6
# (col, floor row, half width in mm), level
STATIONS = [(REAR, 238.6, 19.4), (1470, 239.6, 20.0), (1520, 241.2, 20.4), (1600, 242.4, 20.5),
            (1800, 241.8, 20.5), (1900, 240.4, 20.3), (1984, 238.4, 19.9), (1989, 236.8, 19.2)]
CORNER, TOP_R = mm(15.0), mm(4.0)
COLLAR = (1467.5, 1482.6, 120.5)
CHANNEL = mm(12.95)
BREECH_COL, BREECH_R = 1570.0, mm(14.3)
RIBS, RIB_FIRST, RIB_PITCH = 18, 1588.0, 16.1
RIB_WIDTH, RIB_DEPTH, RIB_TOP, RIB_STOP = mm(3.0), mm(1.3), 143.2, 52.0


def _forend(bm):
    mesh.loft(bm, [mesh.rounded_rect(Y(c), mm(h), Z(r), Z(TOP_ROW), CORNER, TOP_R, 6)
                   for c, r, h in STATIONS])


def _channel(bm, c0, c1):
    """The room for barrel and tube, open above."""
    arc = [(CHANNEL * math.cos(a), frame.TUBE_Z + CHANNEL * math.sin(a))
           for a in (-math.pi * k / 16 for k in range(17))]
    over = Z(60)
    mesh.extrude_y(bm, [(CHANNEL, over)] + arc + [(-CHANNEL, over)], Y(c1), Y(c0))


def _breech(bm, c0, c1):
    """Room for the barrel's thick rear end."""
    mesh.cylinder(bm, (0, Y(c1), frame.BORE_Z), (0, Y(c0), frame.BORE_Z), BREECH_R, 32)


def _forend_cuts(bm):
    _channel(bm, REAR - 8, FRONT + 8)
    _breech(bm, REAR - 8, BREECH_COL)
    mesh.box(bm, (-mm(40), Y(COLLAR[1] - 0.5), Z(260)), (mm(40), Y(REAR - 8), Z(COLLAR[2] - 1)))
    for i in range(RIBS):
        c = RIB_FIRST + RIB_PITCH * i
        y = Y(c)
        wrap_groove(bm, y - RIB_WIDTH / 2, y + RIB_WIDTH / 2, mm(at(STATIONS, c, 2)),
                    Z(at(STATIONS, c)), CORNER, RIB_DEPTH, Z(RIB_TOP), RIB_STOP)


def _collar(bm):
    c0, c1, top = COLLAR
    mesh.loft(bm, [mesh.rounded_rect(Y(c), h, Z(239.2), Z(top), CORNER, mm(2.0), 6)
                   for c, h in ((c0, mm(19.8)), (c1, mm(19.8)))])


def _collar_cuts(bm):
    _channel(bm, COLLAR[0] - 8, COLLAR[1] + 8)
    _breech(bm, COLLAR[0] - 8, COLLAR[1] + 8)


def build():
    made("Forend", _forend, shading.FURNITURE, 0.4, merge=mm(0.15), sharp=35, segments=1,
         cut=_forend_cuts)
    made("ForendCollar", _collar, shading.STEEL, 0.3, merge=mm(0.15), segments=1,
         cut=_collar_cuts)
