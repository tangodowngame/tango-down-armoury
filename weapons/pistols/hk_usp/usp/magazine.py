import math

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, Z, mm
from .shading import name

FLOORPLATE = ((811, 750), (814, 734), (1044, 734), (1044, 766), (822, 766))
BODY_HALF = mm(11.5)
BODY_DEPTH = mm(32.0)
BODY_TOP_ROW = 342
STRAP = ((752, 460), (822, 730))


def _body(bm):
    (y0, z0), (y1, z1) = (P(c, r) for c, r in STRAP)
    lean = (y1 - y0) / (z0 - z1)
    zb, zt = Z(742), Z(BODY_TOP_ROW)
    yb = y1 + (z1 - zb) * lean + mm(4.0) / math.cos(math.atan(lean))
    yt = yb - (zt - zb) * lean
    side = [(yb, zb), (yb + BODY_DEPTH, zb), (yt + BODY_DEPTH, zt), (yt, zt)]
    mesh.slab(bm, side, -BODY_HALF, BODY_HALF, mm(2.0))
    mesh.slab(bm, [P(c, r) for c, r in FLOORPLATE], -mm(13.5), mm(13.5), mm(1.5))


def build():
    ob = part("USP_Magazine", "Mag_13", _body, name("Magazine"), origin=frame.MAG_CATCH)
    return finish(ob, mm(0.3))
