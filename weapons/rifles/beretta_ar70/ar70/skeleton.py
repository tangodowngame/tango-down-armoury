"""The SC70/90's skeleton stock. It turns about the pin on the right of the block behind the receiver."""
from weapon_kit import mesh
from weapon_kit.shapes import Contour, board, side_slab, smooth

from . import frame, shading
from .frame import HINGE, P, SKELETON, Y, Z, made, mm, pts

# column, row, corner radius, edge radius (both mm)
OUTER = [(782, 60.8, 4.5, 2.5), (793.4, 62.4, 9, 4), (801.4, 73.4, 13, 7), (1018, 73.4, 0, 7), (1031, 74.2, 7, 5), (1033.4, 92, 20, 5), (1032.6, 130, 0, 5),
         (1036, 180, 12, 4.5), (1031.4, 188.6, 7, 4.5), (1016, 188.6, 10, 5), (1003, 180.6, 15, 5), (941, 143.6, 20, 5), (921, 130, 30, 5), (902, 123.4, 30, 5),
         (880, 122.6, 0, 5), (800, 122.6, 0, 5), (782, 124.6, 4, 3.4)]
WINDOWS = ([(801, 93.4, 8.6, 5), (892, 93.4, 8, 5), (897, 103, 9, 5), (892, 112.4, 8, 4), (801, 112.4, 8.6, 4)],
           [(925, 93.4, 6, 5), (1006, 93.4, 10, 5), (1006, 148, 9, 4), (995, 161.6, 9, 4), (938, 117.6, 9, 4), (922, 108, 9, 5)])
TUBE, ARM, WEB = 10.6, 8.0, 7.4
PLATE_X = (-mm(10.6), mm(14.6))
KNUCKLE = (79.0, 107.0)
KNUCKLE_R = mm(5.2)
PIN = (62.0, 124.0)


def _half(side, y, z):
    c, r = 694 + y / frame.px(1), 172 - z / frame.px(1)
    low = smooth((r - 88) / 10.0) * smooth((1016 - c) / 14.0) * smooth((c - 788) / 10.0)
    return mm(TUBE - (TUBE - ARM) * low)


def _contour(points, into, segs):
    return Contour([(*P(c, r), mm(k), mm(e)) for c, r, k, e in points], into, segs, longest=mm(34))


def _stock(bm):
    grid = [P(c, r) for c in range(812, 1010, 36) for r in (81, 86)] + [P(c, r) for c, r in ((908, 100), (911, 112), (793, 85), (793, 105))]
    board(bm, _contour(OUTER, mm(0.1), 5), [_contour(w, -mm(0.1), 6) for w in WINDOWS], _half, lambda side, y, z, r: r, grid, steps=2)
    # the plate that meets the hinge block, wider to the left where nothing folds against it
    x0, x1 = PLATE_X
    mesh.slab(bm, pts((777.6, 57.4, 1.5), (787.6, 57.4, 2.5), (789.4, 62), (789.4, 122), (787.6, 126.0, 2.5), (777.6, 126.0, 1.5)), x0, x1, mm(1.8), steps=2, segs=3)
    x, y = HINGE
    r0, r1 = KNUCKLE
    mesh.lathe(bm, [(0, KNUCKLE_R - mm(0.5)), (mm(0.5), KNUCKLE_R), (Z(r0) - Z(r1) - mm(0.5), KNUCKLE_R), (Z(r0) - Z(r1), KNUCKLE_R - mm(0.5))],
               (x, y, Z(r1)), (0, 0, 1), 20)
    plan = [(x - mm(4.4), y), (x + mm(3.4), y), (x + mm(4.4), Y(778.4)), (-mm(8), Y(781.6)), (-mm(8), Y(787)), (-mm(12.4), Y(787)), (x - mm(1.6), Y(779)),
            (x - mm(4.4), Y(773))]
    mesh.loft(bm, [[(a, b, Z(r)) for a, b in plan] for r in (r1 - 0.8, r0 + 0.8)])


def _slot(bm):
    """A slot for the sling down either side of the butt, and the joint of the plate behind it."""
    for side in (1, -1):
        side_slab(bm, side, pts((1011.6, 97, 2.2), (1016.4, 97, 2.2), (1018.6, 156, 2.2), (1013.8, 156, 2.2)), mm(5), mm(20), segs=3)
        side_slab(bm, side, pts((1022.4, 60), (1023.5, 60), (1024.6, 200), (1023.5, 200)), mm(TUBE - 1.0), mm(20))


def _block(bm):
    rings = []
    for col, inset in ((748.4, 0.6), (750.6, 0.6), (755.6, 0.6), (756.2, 2.0), (759.0, 2.0), (759.6, 0.4), (763.8, 0.4), (764.4, 2.0), (767.2, 2.0),
                       (767.8, 0.4), (771.8, 0.4), (772.4, 2.0), (775.2, 2.0), (775.8, 0.4), (778.0, 0.4), (779.0, 1.3)):
        rings.append(mesh.rounded_rect(Y(col), mm(19.4 - inset), Z(122.6) + mm(inset), Z(63.0) - mm(inset), mm(4), mm(9), corner=4))
    mesh.loft(bm, rings)
    x, y = HINGE
    for a, b in ((64.4, KNUCKLE[0] - 1.6), (KNUCKLE[1] + 1.6, 121.6)):
        mesh.lathe(bm, [(0, KNUCKLE_R - mm(0.5)), (mm(0.5), KNUCKLE_R), (Z(a) - Z(b) - mm(0.5), KNUCKLE_R), (Z(a) - Z(b), KNUCKLE_R - mm(0.5))],
                   (x, y, Z(b)), (0, 0, 1), 20)


def _block_cuts(bm):
    """Room for the stock's knuckle, and for the arm behind it, stretched out or folded."""
    x, y = HINGE
    r0, r1 = KNUCKLE
    mesh.box(bm, (-mm(40), Y(745), Z(r1 + 1.2)), (-mm(14.6), Y(785), Z(r0 - 1.2)))


def _pin(bm):
    x, y = HINGE
    n = Z(PIN[0]) - Z(PIN[1])
    mesh.lathe(bm, [(0, 0), (0, mm(2.4)), (mm(0.6), mm(3.0)), (n - mm(0.6), mm(3.0)), (n, mm(2.4)), (n, 0)], (x, y, Z(PIN[1])), (0, 0, 1), 14)


def _latch(bm):
    """The catch on the block's top left that lets the stock go."""
    mesh.slab(bm, pts((754.6, 58.4, 1.5), (766.4, 58.4, 1.5), (772.6, 61.4, 1), (772.6, 66), (754.6, 66)), -mm(4.4), mm(8.6), mm(1.2), steps=1, segs=2)
    mesh.lathe(bm, [(0, 0), (0, mm(3.2)), (mm(1.0), mm(4.0)), (mm(3.6), mm(4.0)), (mm(4.6), mm(3.2)), (mm(4.6), 0)], (mm(2.2), Y(760.4), Z(59.4)), (0, 0, 1), 16)


def build():
    x, y = HINGE
    part = made.into(SKELETON)
    stock = part("SkeletonStock", _stock, shading.POLYMER, 0.2, (x, y, Z(93)), angle=179, sharp=44, segments=1, cut=_slot)
    assert stock
    part("HingeBlock", _block, shading.RECEIVER, 0.2, segments=1, angle=179, sharp=36, cut=_block_cuts)
    part("HingePin", _pin, shading.STEEL, 0.1, segments=1, angle=179)
    part("StockLatch", _latch, shading.STEEL, 0.2, segments=1)
