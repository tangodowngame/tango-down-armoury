"""The laminated stock with its big hole, the pistol grip, and the hinged butt plate."""

from weapon_kit import mesh
from weapon_kit.ak import furniture as ak
from weapon_kit.shapes import Contour, across, board, crease, lerp_line

from . import shading
from .frame import B, b, made, mm

# column, row, corner radius, edge radius, both in mm
OUTER = [(18.6, 66.2, 0, 2.0), (42, 64.6, 0, 9.0), (100, 65.8, 0, 9.5), (152, 67.3, 0, 9.5), (163, 67.6, 14, 8.5),
         (173.5, 74.2, 26, 7.5), (184, 77.2, 14, 6.5), (217.2, 77.6, 0, 1.6), (217.2, 112.0, 0, 1.6), (180, 113.4, 30, 6.5),
         (160, 118.4, 34, 7.5), (147, 135, 30, 7.5), (138.4, 154.8, 7, 6.5), (126.6, 155.2, 10, 6.5), (108, 140.4, 26, 7.5),
         (54, 140.0, 24, 7.5), (38, 154.8, 16, 6.5), (18.6, 154.4, 0, 2.0)]
HOLE = [(56.5, 83.0, 30, 7.0), (141.6, 83.2, 13, 7.0), (141.6, 97.6, 9, 7.0), (130.6, 115.6, 12, 7.0), (47.6, 115.2, 18, 7.0)]
HALF = [(18, 17.6), (60, 17.8), (120, 17.4), (165, 17.0), (217, 16.6)]

GRIP = [((273.8, 112.8), (230.4, 112.8), 12.8), ((273.8, 119.6), (232.2, 119.2), 13.4), ((272.6, 125.6), (233.8, 124.2), 13.7),
        ((267.4, 129.4), (233.8, 127.4), 13.5), ((261.6, 133.2), (232.8, 131.4), 13.1), ((258.0, 140), (230.8, 138.6), 12.9),
        ((254.8, 152), (227.4, 150), 13.2), ((252.0, 165), (223.8, 163), 13.9), ((250.6, 174), (221.2, 172.2), 14.5),
        ((251.6, 178.6), (220.0, 176.6), 14.8), ((253.3, 182.4), (220.2, 180), 14.7), ((252.8, 185.8), (222.2, 183.2), 13.6),
        ((250.0, 187.8), (226, 185.4), 11.4), ((246.6, 188.9), (232, 187.2), 7.8), ((243.0, 189.2), (237.6, 188.5), 3.6)]

PLATE = [(19.0, 65.4, 0), (15.6, 65.4, 1), (16.0, 100, 0), (16.8, 155.4, 1), (19.0, 155.4, 0)]
TAB = [(17.6, 137.0, 0), (34.4, 137.0, 6), (38.0, 142.6, 7), (34.4, 148.4, 6), (17.6, 148.4, 0)]
TAB_SCREW = (33.2, 142.6)
REST_PIVOT = B.P(18.2, 59.6)
# the shoulder rest lies along the plate, dished for the shoulder
REST = [(15.2, 63.5, 0), (9.4, 60.5, 4), (8.2, 67.5, 8), (10.4, 84, 60), (11.4, 104, 60), (12.0, 128, 40), (12.2, 150, 4),
        (15.2, 153.2, 1.8)]


def _pixels(y, z):
    return B.grip_col - y / B.px(1), B.grip_row - z / B.px(1)


def _half(side, y, z):
    col, _ = _pixels(y, z)
    return mm(lerp_line(HALF, col))


def _contour(points, into, segs=5):
    return Contour([(*B.P(c, r), mm(k), mm(e)) for c, r, k, e in points], into, segs)


def _grid():
    out = []
    for col in range(26, 216, 13):
        for row in range(72, 154, 13):
            out.append(B.P(col, row))
    return out


def _stock(bm):
    board(bm, _contour(OUTER, mm(0.1)), [_contour(HOLE, -mm(0.1), 5)], _half, lambda side, y, z, r: r, _grid(), steps=3)


def _tang(bm):
    """The strap let into the top of the stock, and the pins through it."""
    mesh.slab(bm, b([(183.5, 80, 0), (186, 75.9, 1), (216.0, 76.2, 0), (216.0, 80, 0)]), -mm(6), mm(6), mm(0.5), steps=1)
    mesh.lathe(bm, [(0, mm(3.0)), (mm(1.2), mm(3.0)), (mm(1.8), mm(2.0))], (0, B.Y(192), B.Z(76.2)), (0, 0, 1), 12)
    for col, row in ((187.6, 104.6), (199, 87.6)):
        for s in (1, -1):
            across(bm, B.P(col, row), mm(1.9), s * mm(14), s * mm(18.2), 10, mm(0.3))


def _plate(bm):
    mesh.slab(bm, b(PLATE), -mm(17.8), mm(17.8), mm(0.8), steps=1)
    for s in (1, -1):
        mesh.slab(bm, b(TAB), *sorted((s * mm(16), s * mm(18.9))), mm(0.5), steps=1, segs=4)
        y, z = B.P(*TAB_SCREW)
        mesh.lathe(bm, [(mm(17), mm(4.0)), (mm(19.8), mm(4.0)), (mm(20.4), mm(3.2))], (0, y, z), (s, 0, 0), 12)
    # the strap over the comb that carries the hinge, and the knurled sling loop's stem
    mesh.slab(bm, b([(16.4, 67.4, 0), (16.4, 60, 2), (22, 58.6, 2), (27, 63.6, 2), (40.4, 63.4, 1), (40.4, 66.8, 0)]), -mm(8.4),
              mm(8.4), mm(0.7), steps=1)
    mesh.cylinder(bm, (0, B.Y(41.6), B.Z(60.4)), (0, B.Y(28.6), B.Z(60.4)), mm(4.6), 18)
    y, z = REST_PIVOT
    mesh.cylinder(bm, (-mm(8.2), y, z), (mm(8.2), y, z), mm(7.4), 20)


def _plate_slots(bm):
    for s in (1, -1):
        y, z = B.P(*TAB_SCREW)
        x0, x1 = sorted((s * mm(19.5), s * mm(23)))
        mesh.box(bm, (x0, y - mm(0.6), z - mm(5)), (x1, y + mm(0.6), z + mm(5)))


def _rest(bm):
    mesh.slab(bm, b(REST), -mm(17.2), mm(17.2), mm(1.3), steps=1, segs=4)
    y, z = REST_PIVOT
    for s in (1, -1):
        mesh.lathe(bm, [(mm(8.9), mm(7.0)), (mm(9.1), mm(8.0)), (mm(14.8), mm(8.0)), (mm(15.4), mm(7.2)), (mm(15.6), mm(3.0))],
                   (0, y, z), (s, 0, 0), 18)


def _rest_cuts(bm):
    """Room for the plate's own knuckle."""
    y, z = REST_PIVOT
    mesh.cylinder(bm, (-mm(8.6), y, z), (mm(8.6), y, z), mm(8.6), 20)


def build():
    stock = crease(made("Stock", _stock, shading.WOOD, 0.2, angle=179.0, segments=1), 40)
    crease(made("StockFittings", _tang, shading.WORN, 0.2, angle=179.0, segments=1, parent=stock), 38)
    plate = made("ButtPlate", _plate, shading.BLUED, 0.25, segments=1, cut=_plate_slots, sharp=38.0, parent=stock)
    made("ShoulderRest", _rest, shading.BLUED, 0.25, (0.0, *REST_PIVOT), segments=1, cut=_rest_cuts, sharp=38.0, parent=plate)
    stations = [(B.P(*p), B.P(*q), mm(h)) for p, q, h in GRIP]
    crease(made("Grip", lambda bm: ak.grip(bm, stations, count=24), shading.GRIP, 0.3, angle=179.0, segments=1), 60)
