from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, mm

FLOOR_TOP_ROW = 400.0
STOPS_ROW = (288.0, 298.0)


def _mag(bm):
    c0, c1 = frame.MAG_BACK_COL, frame.MAG_FRONT_COL
    body = [P(c0, frame.MAG_TOP_ROW), P(c1, frame.MAG_TOP_ROW), P(c1, FLOOR_TOP_ROW),
            P(c0, FLOOR_TOP_ROW)]
    mesh.slab(bm, body, -frame.MAG_HALF, frame.MAG_HALF, mm(1.5))
    floor = [P(c0 - 2, FLOOR_TOP_ROW - 1), P(c1 + 2, FLOOR_TOP_ROW - 1),
             P(c1 + 2, frame.MAG_FLOOR_ROW), P(c0 - 2, frame.MAG_FLOOR_ROW)]
    mesh.slab(bm, floor, -frame.MAG_HALF - mm(1.5), frame.MAG_HALF + mm(1.5), mm(1.2))
    r0, r1 = STOPS_ROW
    y = P(c0, 0)[0]
    for x in (-mm(5.0), mm(5.0)):
        mesh.slab(bm, [(y - mm(0.5), P(0, r0)[1]), (y + mm(1.2), P(0, r0)[1]),
                       (y + mm(1.2), P(0, r1)[1]), (y - mm(0.5), P(0, r1)[1])],
                  x - mm(2.5), x + mm(2.5), mm(0.8))


def build():
    mag = part("UZI_Mag32", "Mag_32", _mag, "UZI_MagSteel", origin=frame.MAG_ORIGIN)
    finish(mag, mm(0.4), segments=1)
    return mag
