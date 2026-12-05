from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, Y, Z, mm

REAR_COL = 1012
FRONT_COL = 1965
BODY_TOP_ROW = 318
PORT = (1490, 1790, 396, 470)
RAIL_HALF = mm(10.6)


def _body(bm):
    h = frame.UPPER_HALF
    side = [P(REAR_COL, BODY_TOP_ROW), P(FRONT_COL, BODY_TOP_ROW), P(FRONT_COL, 492),
            P(REAR_COL, 492)]
    mesh.slab(bm, side, -h, h, mm(3.0))
    for c in (985, 1872):
        y, z = P(c, 515)
        mesh.cylinder(bm, (-mm(6.0), y, z), (mm(6.0), y, z), mm(7.0), 16)
    y0, z0 = P(1372, 360)
    y1, z1 = P(1470, 410)
    mesh.cylinder(bm, (-h - mm(1.0), y0, z0), (-h - mm(1.0), y1, z1), mm(8.0), 16)
    mesh.slab(bm, [P(1460, 330), P(1500, 330), P(1500, 440), P(1470, 440)], -h - mm(3.5),
              -h + mm(1.0), mm(1.2))


def _rail(bm):
    y0, y1 = Y(REAR_COL + 8), Y(FRONT_COL - 4)
    top, base = frame.RAIL_TOP_Z, Z(BODY_TOP_ROW) - mm(1.0)
    neck = top - mm(3.0)
    mesh.extrude_y(bm, [(-mm(7.8), base), (mm(7.8), base), (mm(7.8), neck - mm(1.2)),
                        (RAIL_HALF, neck), (RAIL_HALF, neck + mm(0.6)),
                        (mm(8.6), neck + mm(0.6))], y0, y1)
    n = int(abs(y1 - y0) / mm(10.0))
    for i in range(n):
        ya = y1 + mm(10.0) * i + mm(2.6)
        mesh.box(bm, (-mm(8.6), ya, neck + mm(0.6)), (mm(8.6), ya + mm(5.0), top))
    mesh.box(bm, (-mm(8.6), y1, neck), (mm(8.6), y0, neck + mm(1.2)))


def _port_cut(bm):
    c0, c1, r0, r1 = PORT
    mesh.prism(bm, [P(c0, r0), P(c1, r0), P(c1, r1), P(c0, r1)], -frame.UPPER_HALF - mm(5),
               -mm(4.0))
    mesh.cylinder(bm, (0, Y(REAR_COL - 20), frame.BORE_Z), (0, Y(FRONT_COL - 20), frame.BORE_Z),
                  mm(9.5), 16)


def _port_cover(bm):
    c0, c1, r0, r1 = PORT
    h = frame.UPPER_HALF
    mesh.slab(bm, [P(c0 - 4, r0 - 4), P(c1 + 4, r0 - 4), P(c1 + 4, r1 + 4), P(c0 - 4, r1 + 4)],
              -h - mm(1.2), -h + mm(0.2), mm(0.5))
    y, z = P((c0 + c1) // 2, (r0 + r1) // 2)
    mesh.box(bm, (-h - mm(2.4), y - mm(3.0), z - mm(2.0)), (-h, y + mm(3.0), z + mm(2.0)))


def _charging_handle(bm):
    z = Z(352)
    y_rear = Y(960)
    mesh.slab(bm, [(y_rear, z - mm(4.5)), (y_rear - mm(9), z - mm(4.5)),
                   (y_rear - mm(9), z + mm(4.5)), (y_rear, z + mm(4.5))], -mm(16), mm(16),
              mm(1.8))
    mesh.slab(bm, [(y_rear - mm(2), z - mm(4.5)), (y_rear - mm(14), z - mm(4.5)),
                   (y_rear - mm(14), z + mm(4.0)), (y_rear - mm(2), z + mm(4.0))], mm(14),
              mm(23), mm(1.5))
    mesh.box(bm, (-mm(4.5), y_rear - mm(170), z - mm(3.5)), (mm(4.5), y_rear - mm(8), z + mm(3)))


def _carrier(bm):
    y0 = frame.BOLT_FACE_Y
    mesh.lathe(bm, [(0, mm(6.5)), (mm(6), mm(6.5)), (mm(6), mm(8.9)), (mm(118), mm(8.9)),
                    (mm(118), mm(0))], (0, y0, frame.BORE_Z), (0, 1, 0), 16)
    mesh.box(bm, (-mm(3.5), y0 + mm(30), frame.BORE_Z + mm(7)), (mm(3.5), y0 + mm(75),
                                                                 frame.BORE_Z + mm(13)))


def _forward_assist(bm):
    h = frame.UPPER_HALF
    y0, z0 = P(1372, 360)
    mesh.cylinder(bm, (-h - mm(1.0), y0 - mm(4), z0 - mm(2)), (-h - mm(1.0), y0 + mm(10),
                                                               z0 + mm(5)), mm(6.5), 16)


def build():
    up = part("M4_Upper", "Base", _body, "M4_Anodised")
    finish(up, mm(0.6), segments=1, cut=_port_cut)
    rail = part("M4_Rail", "Base", _rail, "M4_Anodised", parent=up)
    finish(rail, mm(0.3), segments=1)
    c0, c1, r0, r1 = PORT
    cover = part("M4_PortCover", "Base", _port_cover, "M4_Anodised",
                 origin=(-frame.UPPER_HALF, Y((c0 + c1) // 2), Z(r1 + 4)), parent=up)
    finish(cover, mm(0.3), segments=1)
    ch = part("M4_ChargingHandle", "Base", _charging_handle, "M4_Anodised",
              origin=(0.0, Y(960), Z(352)), parent=up)
    finish(ch, mm(0.4), segments=1)
    bc = part("M4_BoltCarrier", "Base", _carrier, "M4_Steel",
              origin=(0.0, frame.BOLT_FACE_Y, frame.BORE_Z), parent=up)
    finish(bc, mm(0.4), segments=1)
    fa = part("M4_ForwardAssist", "Base", _forward_assist, "M4_Steel",
              origin=(-frame.UPPER_HALF - mm(1.0), Y(1372), Z(360)), parent=up)
    finish(fa, mm(0.4), segments=1)
    return up
