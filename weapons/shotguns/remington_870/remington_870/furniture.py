from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, Q, R, Y, Z, mm
from .shading import name

FOREND_REAR, FOREND_FRONT = 569.5, 737.0
FOREND_STATIONS = (
    (569.5, 28.5, 69.8, mm(21.8)), (571.5, 26.8, 70.5, mm(22.6)), (574.0, 26.8, 70.5, mm(23.0)),
    (650.0, 26.8, 70.5, mm(23.0)), (720.0, 26.8, 70.5, mm(23.0)), (726.0, 27.3, 70.0, mm(22.8)),
    (730.5, 28.2, 69.0, mm(22.2)), (734.0, 29.5, 68.2, mm(21.2)), (736.0, 31.5, 67.0, mm(19.8)),
    (737.0, 34.0, 65.5, mm(18.0)),
)
FOREND_BOTTOM_R = mm(16.0)
FOREND_TOP_R = mm(3.0)
BAR_REAR_COL = 1170
BAR_HALF_H = mm(3.0)
BAR_T = mm(1.6)
BAR_IN = mm(14.0)

STOCK_TOP = ((35.5, 56.6), (49, 56), (69, 55), (99, 52), (129, 49), (159, 47), (189, 44),
             (205, 43), (215, 44), (225, 47), (235, 49.5), (242, 50), (249, 48), (259, 44),
             (269, 39), (279, 34), (289, 29), (299, 25))
STOCK_FRONT = ((833.5, 47), (861.0, 159), (849.0, 162))
STOCK_BELLY = ((309, 67), (299, 68), (289, 70), (279, 75), (269, 81), (259, 90), (249, 104),
               (244, 115), (239, 120), (229, 119), (219, 117), (209, 114), (199, 110),
               (179, 114), (149, 126), (119, 138), (89, 150), (59, 162), (44.5, 169.6))
PAD = ((35.5, 56.6), (19, 58), (13, 59), (10, 66), (12, 120), (17, 170), (20, 178.3),
       (44.5, 169.6))
STOCK_WIDTHS = ((250, frame.STOCK_HALF + 0.001), (520, frame.mm(19.0)),
                (650, frame.WRIST_HALF), (880, frame.WRIST_HALF))
STUD = (86.7, 152.0)


def _forend(bm):
    rings = []
    for c, top, bottom, half in FOREND_STATIONS:
        y, z1 = R(c, top)
        _, z0 = R(c, bottom)
        rings.append(mesh.rounded_rect(y, half, z0, z1, FOREND_BOTTOM_R, FOREND_TOP_R,
                                       corner=5))
    mesh.loft(bm, rings)
    with mesh.material(1):
        z = frame.TUBE_Z + frame.TUBE_R * 0.55
        front = R(FOREND_REAR, 0.0)[0] - mm(10.0)
        for side in (-1, 1):
            x0 = side * BAR_IN
            x1 = side * (BAR_IN + BAR_T)
            mesh.box(bm, (min(x0, x1), front, z - BAR_HALF_H),
                     (max(x0, x1), Y(BAR_REAR_COL), z + BAR_HALF_H))


def _forend_cuts(bm):
    y0, y1 = R(FOREND_REAR, 0.0)[0] + mm(5.0), R(FOREND_FRONT, 0.0)[0] - mm(6.0)
    mesh.cylinder(bm, (0, y0, frame.BORE_Z), (0, y1, frame.BORE_Z),
                  frame.BARREL_R_BREECH + mm(1.0), 40)


def _stock(bm):
    outline = ([Q(c, r) for c, r in STOCK_TOP] + [P(c, r) for c, r in STOCK_FRONT]
               + [Q(c, r) for c, r in STOCK_BELLY])
    mesh.slab(bm, outline, -frame.STOCK_HALF, frame.STOCK_HALF, mm(9.0))


def _stock_cuts(bm):
    z0, z1 = Z(-60), Z(420)
    for side in (-1, 1):
        rings = []
        for c, half in STOCK_WIDTHS:
            x0, x1 = side * half, side * (half + mm(30.0))
            rings.append([(x0, Y(c), z0), (x1, Y(c), z0), (x1, Y(c), z1), (x0, Y(c), z1)])
        mesh.loft(bm, rings)


def _pad(bm):
    w = frame.STOCK_HALF + mm(0.6)
    mesh.slab(bm, [Q(c, r) for c, r in PAD], -w, w, mm(7.0))


def _stud(bm):
    y, z = Q(*STUD)
    mesh.cylinder(bm, (0, y, z + mm(4.0)), (0, y, z - mm(5.0)), mm(3.2), 12)
    mesh.cylinder(bm, (-mm(3.2), y, z - mm(3.0)), (mm(3.2), y, z - mm(3.0)), mm(1.0), 8)


def build():
    furn = name("Furniture")
    forend = finish(part("R870_Forend", "Base", _forend, [furn, name("Steel")],
                         origin=frame.PUMP_PIVOT), mm(0.6), cut=_forend_cuts)
    stock = finish(part("R870_Stock", "Base", _stock, furn), mm(1.0), cut=_stock_cuts)
    pad = finish(part("R870_Pad", "Base", _pad, name("Rubber")), mm(1.0))
    stud = finish(part("R870_StockStud", "Base", _stud, name("Steel")), mm(0.3))
    return forend, stock, pad, stud
