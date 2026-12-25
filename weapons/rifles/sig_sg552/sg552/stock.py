"""The skeleton stock. It folds to the right about the pin on the receiver's rear block."""
from weapon_kit import mesh
from weapon_kit.shapes import Contour, board, crease, inside, lerp_line, side_slab, smooth

from . import frame, shading
from .frame import HINGE, K, Y, Z, made, mm, pts

P = K.P
# column, row, corner radius, edge radius (both mm)
OUTER = [(428, 78.2, 6, 5.4), (408, 79.4, 8, 6.5), (395, 84.6, 20, 7), (372, 93.2, 40, 8), (345, 101.4, 60, 8), (315, 106.8, 60, 8),
         (280, 109.3, 60, 8), (150, 111.0, 0, 8), (60, 112.5, 0, 7), (30, 113.2, 8, 7), (31, 300, 12, 7), (54, 325.4, 9, 7),
         (72, 322.8, 8, 7), (90, 312.4, 0, 7), (180, 258.6, 0, 7), (290, 193.2, 40, 7), (318, 184.4, 40, 7), (345, 181.2, 40, 6),
         (411, 180.2, 0, 4), (428, 179.8, 6, 4)]
WINDOW = [(101, 146.0, 6, 5), (170, 150.6, 0, 6), (237, 155.6, 5, 6), (244.4, 163.6, 5, 6), (244.4, 180.2, 5, 6), (236, 185.6, 8, 6),
          (170, 224.6, 0, 6), (96, 268.4, 6, 4), (69.8, 268.4, 6, 4), (69.8, 166.4, 9, 4)]
HALF = [(44, 14.6), (70, 14.0), (110, 13.2), (240, 13.2), (300, 14.4), (350, 15.4), (410, 15.7)]
LOWER_LESS = 1.6
EYE, EYE_R = (83.6, 257.0), 5.1
WEB = [(62, 236, 0), (70, 236, 2), (75, 241.8, 5), (85, 242.4, 8), (94, 246.6, 8), (101, 255.4, 6), (114, 260.6, 0), (114, 276, 0),
       (62, 276, 0)]
SLING = [(62.4, 121.6, 1.5), (81.2, 121.6, 1.5), (81.2, 147, 1.5), (62.4, 147, 1.5)]
# clears the selector when the stock is folded
RELIEF = [(330, 170, 0), (356, 142.4, 1.5), (391.6, 142.4, 3), (396.8, 148, 3), (396.8, 200, 0), (330, 200, 0)]
RELIEF_X = mm(13.2)
KNUCKLE = (122.4, 166.4)
KNUCKLE_R = mm(6.2)
# column, top row, half width in mm, crown radius in mm
COLLAR = [(412.0, 78.6, 15.8, 6.5), (412.9, 77.4, 16.5, 7.0), (420, 72.6, 16.7, 7.0), (429, 69.8, 16.7, 7.0), (434, 69.4, 16.6, 6.6), (436.3, 69.8, 16.0, 6.0)]
PAD = [(43.4, 113.0, 0.8), (31, 115.4, 4), (22.0, 121.4, 4), (21.4, 131, 10), (25.4, 170, 60), (28.0, 215, 60), (27.6, 258, 60),
       (24.6, 298, 40), (22.8, 318, 6), (30.5, 327.6, 6), (43, 330.6, 6), (57.4, 328.2, 3), (42.2, 303, 1.5)]
RIBS = [(20.9 + 7.0 * (1 - ((r - 226) / 100.0) ** 2), r) for r in range(135, 321, 15)]


def _half(side, y, z):
    c, r = 520 - y / K.px(1), 213 - z / K.px(1)
    low = smooth((r - 176) / 26.0) * smooth((300 - c) / 50.0) * smooth((c - 60) / 40.0)
    return mm(lerp_line(HALF, c) - LOWER_LESS * low)


def _contour(points, into, segs):
    return Contour([(*P(c, r), mm(k), mm(e)) for c, r, k, e in points], into, segs, longest=mm(30))


def _stock(bm):
    grid = [P(c, r) for c in range(90, 420, 40) for r in (126, 131)] + [P(c, r) for c in (270, 310, 350, 390) for r in (150, 168)]
    board(bm, _contour(OUTER, mm(0.1), 3), [_contour(WINDOW, -mm(0.1), 4)], _half, lambda side, y, z, r: r, grid, steps=2)
    mesh.slab(bm, pts(WEB), -mm(4.6), mm(4.6), mm(0.9), steps=1)
    foot = Z(180.0)
    rings = [mesh.rounded_rect(Y(c), mm(h), foot + (mm(1.0) if i in (0, len(COLLAR) - 1) else 0), Z(top), mm(2.5), mm(k), corner=4)
             for i, (c, top, h, k) in enumerate(COLLAR)]
    mesh.loft(bm, rings)
    x, y = HINGE
    r0, r1 = KNUCKLE
    mesh.lathe(bm, [(0, KNUCKLE_R - mm(0.5)), (mm(0.5), KNUCKLE_R), (Z(r0) - Z(r1) - mm(0.5), KNUCKLE_R), (Z(r0) - Z(r1), KNUCKLE_R - mm(0.5))],
               (x, y, Z(r1)), (0, 0, 1), 20)
    # the hinge arm, thinner behind so that it lies flat beside the receiver when folded
    plan = [(-mm(12.0), y), (x - mm(5.2), y), (x - mm(5.2), Y(431)), (x - mm(2.0), Y(425)), (x - mm(2.0), Y(419)), (-mm(12.0), Y(419))]
    mesh.loft(bm, [[(a, b, Z(r)) for a, b in plan] for r in (r1, r0)])


def _stock_cuts(bm):
    mesh.cylinder(bm, (-mm(20), *P(*EYE)), (mm(20), *P(*EYE)), mm(EYE_R), 20)
    for side in (1, -1):
        side_slab(bm, side, pts(SLING), mm(2.5), mm(30))
    side_slab(bm, -1, pts(RELIEF), RELIEF_X, mm(30))
    x, y = HINGE
    mesh.lathe(bm, [(0, mm(3.0)), (Z(110) - Z(180), mm(3.0))], (x, y, Z(180)), (0, 0, 1), 14)
    # two finger grooves across the hinge arm
    for r in (131.6, 141):
        mesh.box(bm, (-mm(40), Y(436.4), Z(r + 1.1)), (x - mm(4.4), Y(414), Z(r - 1.1)))


def _latch(bm):
    """The release button in the left of the collar."""
    line = pts([(414.6, 143, 6), (424, 135.6, 7), (433.8, 135.6, 0.8), (433.8, 166.6, 0.8), (424, 166.6, 7), (414.6, 159, 6)])
    side_slab(bm, 1, line, mm(14), mm(18.0), mm(0.9), steps=2, segs=4)


def _bar(bm):
    y, z = P(72, 132.6)
    for side in (1, -1):
        mesh.cylinder(bm, (side * mm(9.6), y - mm(7), z), (side * mm(9.6), y + mm(7), z), mm(2.0), 10)


def _pad(bm):
    mesh.slab(bm, pts(PAD), -mm(15.4), mm(15.4), mm(4.2), steps=2, segs=2)
    for c, r in RIBS:
        y, z = P(c + 2.0, r)
        mesh.lathe(bm, [(0, mm(0.6)), (mm(1.4), mm(1.75)), (mm(21.6), mm(1.75)), (mm(23), mm(0.6))], (-mm(11.5), y, z), (1, 0, 0), 6)


def build():
    x, y = HINGE
    stock = made("Stock", _stock, shading.POLYMER, 0.2, (x, y, Z(144)), angle=179, sharp=40, segments=1, cut=_stock_cuts)
    made("StockLatch", _latch, shading.STEEL, 0.2, (mm(17.5), *P(425, 151)), segments=1, parent=stock)
    crease(made("SlingBar", _bar, shading.STEEL, 0.1, angle=179, segments=1, parent=stock), 40)
    crease(made("ButtPad", _pad, shading.RUBBER, 0.2, angle=179, segments=1, parent=stock), 50)
