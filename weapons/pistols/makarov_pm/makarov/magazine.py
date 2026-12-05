from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, mm

FLOOR = [(195, 1546), (600, 1546), (612, 1518), (650, 1515), (672, 1545), (668, 1568),
         (260, 1568), (238, 1561), (198, 1556)]
FLOOR_HALF = mm(7.6)
BODY_TOP, BODY_BOTTOM = 470, 1515
BODY_DEPTH_PX = 371
BODY_HALF = mm(6.4)


def _front(row):
    return 761 - (row - 880) * frame.MAG_RAKE - 45


def _body(bm):
    body = [(_front(BODY_TOP), BODY_TOP), (_front(BODY_BOTTOM), BODY_BOTTOM),
            (_front(BODY_BOTTOM) - BODY_DEPTH_PX, BODY_BOTTOM),
            (_front(BODY_TOP) - BODY_DEPTH_PX, BODY_TOP)]
    mesh.slab(bm, [P(c, r) for c, r in body], -BODY_HALF, BODY_HALF, mm(1.0))


def _floor(bm):
    mesh.slab(bm, [P(c, r) for c, r in FLOOR], -FLOOR_HALF, FLOOR_HALF, mm(1.2))


def build():
    m = part("MAK_Magazine", "Mag_8", lambda bm: (_body(bm), _floor(bm)), "MAK_Blued",
             origin=(0.0,) + P(160, 1546))
    finish(m, mm(0.3), segments=1)
    return m
