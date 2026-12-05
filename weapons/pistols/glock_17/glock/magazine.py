from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, Z, mm
from .shading import name

FLOORPLATE = ((951, 836), (1182, 836), (1197, 858), (1200, 872), (1195, 884), (992, 882),
              (970, 879), (958, 872), (951, 857))
BODY_HALF = mm(11.0)
PLATE_HALF = mm(12.0)
BODY_DEPTH = mm(32.0)
BODY_TOP_ROW = 232
BODY_BOTTOM_ROW = 846


def _body(bm):
    zb, zt = Z(BODY_BOTTOM_ROW), Z(BODY_TOP_ROW)
    yb, yt = frame.mag_front(zb), frame.mag_front(zt)
    side = [(yb, zb), (yb + BODY_DEPTH, zb), (yt + BODY_DEPTH, zt), (yt, zt)]
    mesh.slab(bm, side, -BODY_HALF, BODY_HALF, mm(2.0))
    mesh.slab(bm, [P(c, r) for c, r in FLOORPLATE], -PLATE_HALF, PLATE_HALF, mm(1.5))


ROUND = [(0, 0), (0, mm(4.6)), (mm(0.35), mm(4.95)), (mm(1.1), mm(4.95)), (mm(1.1), mm(4.0)),
         (mm(1.7), mm(4.0)), (mm(2.2), mm(4.85)), (mm(19.15), mm(4.8)), (mm(19.15), mm(4.5)),
         (mm(22.5), mm(4.5)), (mm(25.4), mm(3.9)), (mm(27.6), mm(2.9)), (mm(29.0), mm(1.6)),
         (mm(29.7), 0)]
ROUND_X = mm(-1.6)
ROUND_RISE = mm(1.6)


def top_round(bm, segs=12):
    zt = Z(BODY_TOP_ROW)
    base = frame.mag_front(zt) + mm(0.8) + mm(29.7)
    centre = (ROUND_X, base, zt + ROUND_RISE)
    mouth = next(i for i, (t, _) in enumerate(ROUND) if t > mm(19.1)) + 1
    with mesh.material(1):
        mesh.lathe(bm, ROUND[:mouth] + [(ROUND[mouth - 1][0], 0)], centre, (0, -1, 0), segs)
    with mesh.material(2):
        mesh.lathe(bm, [(ROUND[mouth][0], 0)] + ROUND[mouth:], centre, (0, -1, 0), segs)


def _all(bm):
    _body(bm)
    top_round(bm)


def build():
    ob = part("G17_Magazine", "Mag_17", _all,
              [name("Magazine"), name("Brass"), name("Gilding")], origin=frame.MAG_CATCH)
    ob["rub"] = 0.7
    return finish(ob, mm(0.3), angle=50)
