"""The butt plate on its bracket with the sling loop, the pistol grip and the wooden handguard under the handle."""
from weapon_kit import mesh
from weapon_kit.ak import furniture as ak
from weapon_kit.shapes import crease, side_slab

from . import shading
from .frame import P, R, Y, Z, made, mm, pts

PAD = [(101.4, 284, 5), (112, 267.4, 5), (146, 267.6, 2.4), (146.6, 400, 0), (157.4, 612, 0), (161, 656, 5), (140, 656, 3), (127.4, 640, 9), (113, 600, 12)]
PAD_HALF = mm(20.0)
SLOTS = [(117, 360, 0.02), (119.4, 434, 0.02), (123.6, 510, 0.05), (131.6, 616, 0.16)]  # middle, and how far each leans
RIBS = tuple(range(300, 590, 23))
# the frame inside the plate, the tongue over the cover's end and the gusset under the receiver
FRAME = [(140, 271, 0), (164, 268.4, 3), (186, 279, 3), (196.6, 283, 0), (196.6, 318, 2), (190, 328, 2), (189, 388, 0.6), (176, 391, 0.4), (183.4, 519, 0.4), (188, 625, 3), (178, 653, 3),
         (140, 655, 0)]
FRAME_HALF = mm(15.4)
TONGUE = [(180, 281, 0), (273, 288.6, 1.4), (246, 317, 1.4), (180, 317, 0)]
GUSSET = [(170, 521.4, 0), (250, 521.4, 1), (252, 545, 2), (222, 610, 2), (206, 630, 3), (170, 640, 0)]
LOOP = [(101, 274, 0), (118, 264, 4), (134, 251, 6), (152, 252, 6), (147, 288, 0), (136, 320, 6.4), (113, 320, 6.4), (110, 300, 3), (98, 288, 0)]

# front strap, back strap, half width
GRIP = [((1300, 503.6), (1124, 503.6), 14.4), ((1304, 510), (1122, 510), 15.0), ((1304.4, 528), (1122, 528), 15.0), ((1303.6, 532.6), (1123.4, 532.6), 14.1),
        ((1304.4, 551), (1128, 543), 14.0), ((1304.6, 570), (1133.4, 557), 14.0), ((1300, 584), (1135, 571), 14.0), ((1284, 594.6), (1133.6, 584), 14.0),
        ((1267, 603), (1130, 596), 14.0), ((1259, 620), (1123.6, 614), 14.0), ((1240, 664), (1105.4, 660), 14.2), ((1218.6, 714), (1086.4, 708), 14.7),
        ((1200, 760), (1068, 750), 15.1), ((1190.6, 788), (1059, 778), 15.3), ((1190.4, 804), (1056.6, 794), 15.3), ((1195, 820), (1059.4, 810), 15.1),
        ((1196, 835), (1066, 822), 14.6), ((1193, 845), (1077, 832), 13.6), ((1184, 853.6), (1096, 842), 11.4), ((1171, 858.4), (1122, 852), 7.4), ((1158, 859.4), (1141, 857), 3.2)]
# the chequered panel: foot at the back, foot at the front, top at the front, top at the back
CHEQUERS = [P(1086, 806), P(1149, 826), P(1237, 584), P(1164, 584)]

# column, foot row, top row, half width, foot radius, top radius
WOOD = [(1075.6, 355.0, 277.0, 16.6, 2, 14.2), (1078, 355.6, 276.2, 17.2, 2, 14.8), (1180, 358, 276.8, 17.2, 2, 14.8), (1300, 360.6, 279.0, 17.2, 2, 14.8), (1400, 363, 281.4, 17.2, 2, 14.8),
        (1403, 362.6, 282.4, 16.6, 2, 14.2)]
CAPS = ([(1052.6, 352, 291, 12.6, 2, 9.6), (1055.6, 353.4, 287, 14.6, 2, 11.8), (1061, 354.4, 279, 17.0, 2, 14.6), (1076.4, 354.6, 278.4, 17.0, 2, 14.6)],
        [(1402, 364, 286.4, 16.2, 2, 13.6), (1416, 365, 287, 16.2, 2, 13.6), (1420, 364.4, 293, 14.2, 2, 11.8), (1421, 363, 300, 12.0, 2, 10.0)])
RODS = (285.4, 303)


def _sections(table):
    return [(Y(c), mm(half), P(c, foot)[1], P(c, top)[1], mm(rf), mm(rt)) for c, foot, top, half, rf, rt in table]


def _pad(bm):
    mesh.slab(bm, pts(PAD), -PAD_HALF, PAD_HALF, mm(4.0), steps=4, segs=4)


def _pad_cuts(bm):
    for col, row, lean in SLOTS:
        outline = [(col + 7.6 * a - lean * 19 * b * -1, row + 19.6 * b, 2.0) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for s in (1, -1):
            side_slab(bm, s, pts(outline), PAD_HALF - mm(4.6), PAD_HALF + mm(3), segs=4)
    # the shoulder side's cross ribs
    for row in RIBS:
        c = 101.4 + max(0.0, row - 290) * 0.036
        mesh.prism(bm, [P(c + 4.4, row - 4), P(c + 4.4, row + 4), P(c - 14, row + 5), P(c - 14, row - 5)], -mm(14.4), mm(14.4))


def _bracket(bm):
    mesh.slab(bm, pts(FRAME), -FRAME_HALF, FRAME_HALF, mm(1.6), steps=1)
    mesh.slab(bm, pts(TONGUE), -mm(8.6), mm(8.6), mm(2.0), steps=2)
    mesh.slab(bm, pts(GUSSET), -mm(7.4), mm(7.4), mm(1.2), steps=1)


def _loop(bm):
    path = mesh.fillet([(*R(c, r), mm(k)) for c, r, k in LOOP], 0.0, segs=6, closed=False)
    mesh.sweep(bm, [(0.0, y, z) for y, z in path], mm(1.35), 8)


def _caps(bm):
    for table in CAPS:
        ak.guard(bm, _sections(table), 7)
    for row in RODS:
        mesh.cylinder(bm, (0, Y(1056), Z(row)), (0, Y(1030), Z(row)), mm(2.0), 10)


def build():
    steel = shading.STEEL
    pad = made("ButtPad", _pad, shading.BUTT, 0.25, angle=179, sharp=40, segments=1, cut=_pad_cuts)
    crease(made("ButtBracket", _bracket, steel, 0.25, angle=179, segments=1), 40)
    crease(made("SlingLoop", _loop, shading.RIVETS, 0.1, (0.0, *R(113, 280)), 179, segments=1), 50)
    crease(made("Grip", lambda bm: ak.grip(bm, [(P(*f), P(*b), mm(h)) for f, b, h in GRIP], square=3.0, count=28), shading.GRIP, 0.3, angle=179, segments=1), 50)
    crease(made("Handguard", lambda bm: ak.guard(bm, _sections(WOOD), 8), shading.WOOD, 0.3, angle=179, segments=1), 45)
    crease(made("HandguardCaps", _caps, steel, 0.2, angle=179, segments=1), 36)
    return pad
