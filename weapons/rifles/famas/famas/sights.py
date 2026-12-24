"""The sights, which stand on the floor of the hollow handle, and the folded grenade sight on
the housing below it."""
from weapon_kit import mesh

from . import frame, shading
from .frame import P, Y, Z, made, mm, pts

LINE_Z = Z(64)
POST_Y, APERTURE_Y = Y(1562), Y(738)
FLOOR = 84


def _front(bm):
    y = POST_Y
    mesh.box(bm, (-mm(5), y - mm(7), Z(FLOOR + 3)), (mm(5), y + mm(7), Z(77)))
    rings = []
    for z, w, d in ((Z(78), mm(1.6), mm(2.4)), (LINE_Z, mm(0.9), mm(1.2))):
        rings.append([(-w, y - d, z), (w, y - d, z), (w, y + d, z), (-w, y + d, z)])
    mesh.loft(bm, rings)


def _rear(bm):
    y = APERTURE_Y
    mesh.box(bm, (-mm(5.5), y - mm(6), Z(FLOOR + 3)), (mm(5.5), y + mm(5), Z(78)))
    leaf = [(-mm(5.2), Z(80)), (mm(5.2), Z(80)), (mm(5.2), LINE_Z + mm(1.2)),
            (mm(3.4), LINE_Z + mm(3.6)), (-mm(3.4), LINE_Z + mm(3.6)), (-mm(5.2), LINE_Z + mm(1.2))]
    mesh.extrude_y(bm, leaf, y - mm(1.1), y + mm(1.1))


def _rear_cuts(bm):
    y = APERTURE_Y
    mesh.lathe(bm, [(-mm(4), 0), (-mm(4), mm(1.2)), (mm(0.2), mm(1.2)), (mm(1.6), mm(2.6)),
                    (mm(4), mm(2.6)), (mm(4), 0)], (0, y, LINE_Z), (0, 1, 0), 14)


BAR = pts((1292, 165, 1), (1296, 163, 0.5), (1503, 167.5, 1), (1505, 183, 1), (1340, 181.5, 1),
          (1339, 197, 0.8), (1292, 196, 1))
SCREWS = ((1320, 156, 163.5, 11), (1358, 191.5, 201, 11))


def _grenade(bm):
    mesh.slab(bm, BAR, -mm(5.2), mm(5.2), mm(0.6), steps=1)
    mesh.slab(bm, pts((1288, 197.5), (1372, 199.5), (1372, 206), (1288, 206)), -mm(6), mm(6), mm(0.4),
              steps=1)
    for col, top, low, r in SCREWS:
        h, r = Z(top) - Z(low), frame.px(r)
        mesh.lathe(bm, [(-mm(1), 0), (-mm(1), r), (h - mm(0.6), r), (h, r - mm(0.6)), (h, 0)],
                   (0, Y(col), Z(low)), (0, 0, 1), 12)
    mesh.box(bm, (-mm(3), Y(1330), Z(198.5)), (mm(3), Y(1302), Z(195)))


def _grenade_cuts(bm):
    for side in (1, -1):
        x0, x1 = sorted((side * mm(4.0), side * mm(8)))
        mesh.prism(bm, [P(*p) for p in ((1330, 169), (1490, 172), (1490, 178), (1330, 176))], x0, x1)


def build():
    made("FrontSight", _front, shading.STEEL, 0.2, segments=1)
    made("RearSight", _rear, shading.STEEL, 0.2, segments=1, cut=_rear_cuts)
    made("GrenadeSight", _grenade, shading.STEEL, 0.25, segments=1, cut=_grenade_cuts)
