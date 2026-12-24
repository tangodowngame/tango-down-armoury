"""The stock with its open magazine well and bolt run, the plate round the well, the cheek
piece, the butt pad and the housing over the burst selector."""
import math

from weapon_kit import mesh
from weapon_kit.maker import TURNED

from . import cuts, frame, shading
from .frame import P, Y, Z, made, mm, pts

PIN_COL, PIN_ROW = frame.STOCK_PIN


def _arc(r, *degrees):
    return [(PIN_COL + r * math.cos(math.radians(a)), PIN_ROW + r * math.sin(math.radians(a)))
            for a in degrees]


REAR = [(99.4, 480), (90.4, 434), (99.2, 370), (97.2, 330), (88.2, 262), (57.6, 196), (60.8, 152)]
OUTLINE = pts(*REAR, (253, 152, 2), (309, 207, 3), (676, 206.5), (709, 209), (709, 281),
              (664, 362), *_arc(40, 50, 70, 90, 110, 130), (596, 361), (584, 358.8),
              (447, 358.8, 4), (428.5, 391.5, 0.6), (215, 391.5, 3), (145, 465, 0.8), (153, 470, 0.8),
              (150, 480, 1.5))
ARM = pts((673.2, 187, 2), (694.2, 187, 1), (694.2, 206, 1), (713, 206, 2), (713, 282.5, 1.5),
          *_arc(43, 33, 52, 72, 90, 108, 125), (600, 364, 3), (586, 357.6, 3), (484, 357.6, 0.8),
          (476, 343, 1), (556, 342, 4), (568, 330, 4), (574, 313, 5), (662, 283, 6),
          (672.6, 270, 5))
PLATE = pts((449, 352, 1), (429.5, 393.8, 0.6), (471, 394.8, 2), (578, 460, 2), (615.8, 460, 0.6),
            (606, 384, 2), (598, 366, 3), (594, 352, 1))
PORT = pts((391, 268, 4), (396, 279.5, 2.5), (651.5, 279.5, 4), (651.5, 228, 3), (420, 231.5, 4))
WELL = [(454.3, 280), (459.3, 490), (619.0, 490), (615.0, 280)]
SEAT = [(451, 351), (451, 490), (622, 490), (622, 351)]
CAVITY = pts((150, 222, 1), (655, 222, 1), (655, 298, 1), (150, 298, 1))
SLING = pts((60, 289, 1.5), (82, 286, 1.5), (93, 370, 1.5), (70, 375, 1.5))
COVER = pts((151, 465, 0.5), (238, 384, 2), (342, 384, 2), (351, 390, 0.6), (425, 390.0), (425, 396),
            (350, 414), (255, 441), (157, 468.5, 0.5))
LAP = [(134, 446), (215, 372), (262, 372), (262, 410), (172, 462)]
PAD = pts((60, 152.5, 1), (47, 157.5, 3), (40, 172, 3), (40, 197, 1), (34, 236, 6), (31, 268, 8),
          (34, 305, 8), (51, 437, 2), (54, 465, 4), (65, 477, 3), (98.5, 480.4), (87, 425),
          (76, 262), (57, 196))
FACE = pts((37, 194, 0.8), (56.0, 194.5, 0.8), (86.5, 262, 3), (95.5, 330, 5), (97.5, 370, 2),
           (89, 432.5, 0.8), (45.5, 438, 0.8), (28, 305, 8), (25, 268, 8), (28.5, 236, 6))
TONGUE = [(66, 160), (112, 160), (112, 474), (92, 474), (82, 420), (82, 330), (74, 262)]
RIDGES = ([(47, 232), (45, 268), (47, 305), (61, 404)], [(59, 226), (58, 270)])


def _stock(bm):
    mesh.slab(bm, OUTLINE, -frame.STOCK_HALF, frame.STOCK_HALF, mm(1.0), steps=1)
    mesh.slab(bm, ARM, -frame.ARM_HALF, frame.ARM_HALF, mm(0.6), steps=1)


def well(bm, half):
    mesh.prism(bm, [P(*p) for p in WELL], -half, half)


def _facets(bm):
    cuts.chamfer(bm, (13.5, 151), (20.6, 180), (296, 342), (10, 10))
    cuts.chamfer(bm, (15.5, 206), (20.6, 270), (675.6, 675.6), (296, 342))
    cuts.chamfer(bm, (14.0, 481), (20.6, 430), (160, 160), (60, 60))


def _stock_cuts(bm):
    well(bm, frame.WELL_HALF)
    mesh.prism(bm, [P(*p) for p in SEAT], -mm(15.6), mm(15.6))
    mesh.slab(bm, CAVITY, -frame.CAVITY_HALF, frame.CAVITY_HALF, mm(1.0), steps=1)
    mesh.flared_cut(bm, PORT, -mm(10), -mm(20.9), mm(0.8), past=mm(4), steps=2)
    y, z = P(168, 182)
    mesh.cylinder(bm, (-mm(30), y, z), (mm(30), y, z), mm(3.4), 16)
    for side in (1, -1):
        cuts.ring_groove(bm, side, frame.STOCK_HALF, (242, 200), mm(3.2), mm(4.0), mm(1.3))
        cuts.dish(bm, side, frame.ARM_HALF, frame.STOCK_PIN, mm(10.2), mm(1.7))


def _plate(bm):
    mesh.slab(bm, PLATE, -frame.PLATE_HALF, frame.PLATE_HALF, mm(0.8), steps=1)


def _cheek(bm):
    rings = []
    for col, top in ((371, 201), (374, 194.5), (381, 191.5), (640, 189.5), (656, 191), (668, 196),
                     (672.5, 201)):
        section = [(17.4, 213.0), (17.4, 206.0), (16.8, max(top + 8, 203)), (13.5, top + 2.0),
                   (9.0, top)]
        half = [(mm(x), Z(r)) for x, r in section]
        ring = half + [(-x, z) for x, z in reversed(half)]
        rings.append([(x, Y(col), z) for x, z in ring])
    mesh.loft(bm, rings)


def _pad(bm):
    mesh.slab(bm, PAD, -mm(18.8), mm(18.8), mm(2.4), steps=2)
    mesh.slab(bm, FACE, -mm(21.3), mm(21.3), mm(2.2), steps=1)
    mesh.prism(bm, [P(*p) for p in TONGUE], -mm(12), mm(12))


def _pad_facets(bm):
    cuts.chamfer(bm, (14.5, 151), (18.9, 176), (62, 62), (0, 0))
    cuts.chamfer(bm, (12.5, 481), (18.9, 446), (110, 110), (0, 0))


def _pad_cuts(bm):
    for line in RIDGES:
        groove = mesh.strip([P(*p) for p in line], mm(2.0))
        for side in (1, -1):
            x0, x1 = sorted((side * mm(20.0), side * mm(26)))
            mesh.prism(bm, groove, x0, x1)
    mesh.flared_cut(bm, SLING, -mm(13.5), -mm(21.3), mm(1.2), past=mm(3))


def _sling_bar(bm):
    x = -mm(19.6)
    path = [(-mm(12.5), 293, 66), (x + mm(1.5), 293, 68), (x, 298, 71), (x, 330, 76), (x, 362, 80),
            (x + mm(1.5), 368, 80), (-mm(12.5), 368, 79)]
    mesh.sweep(bm, [(a, Y(c), Z(r)) for a, r, c in path], mm(1.5), 8)


def _cover(bm):
    mesh.slab(bm, COVER, -mm(21.8), mm(21.8), mm(0.8), steps=1)
    mesh.prism(bm, [P(*p) for p in LAP], -mm(12), mm(12))


def _cover_cuts(bm):
    cuts.chamfer(bm, (14.0, 462), (21.9, 399), (440, 440), (120, 120))


def _pins(bm):
    for at, x, r in ((frame.STOCK_PIN, frame.ARM_HALF, mm(5.6)),
                     (frame.HANDLE_PIN, frame.HANDLE_HALF, mm(5.2))):
        for side in (1, -1):
            mesh.lathe(bm, [(-mm(4), 0), (-mm(4), r), (-mm(0.4), r), (0, r - mm(0.4)),
                            (0, r - mm(1.6)), (-mm(0.6), r - mm(1.9)), (-mm(0.6), mm(2.2)),
                            (0, mm(2.0)), (0, 0)], (side * x, *P(*at)), (side, 0, 0), 16)


def build():
    made("Stock", _stock, shading.POLYMER, 0.8, segments=1, first=(_facets,), cut=_stock_cuts)
    made("WellPlate", _plate, shading.ALLOY, 0.3, segments=1,
         cut=lambda bm: well(bm, frame.WELL_HALF))
    made("CheekPiece", _cheek, shading.POLYMER, 0.5, segments=1, angle=40)
    made("ButtPad", _pad, shading.RUBBER, 0.5, segments=1, first=(_pad_facets,), cut=_pad_cuts)
    made("SlingBar", _sling_bar, shading.STEEL, 0.2, segments=1)
    made("BurstHousing", _cover, shading.POLYMER, 0.4, segments=1, cut=_cover_cuts)
    made("Pins", _pins, shading.STEEL, 0.2, segments=1, angle=TURNED)
