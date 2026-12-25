"""The wood: a shoulder stock set at a steep drop, a plain pistol grip, and two handguards."""
from weapon_kit import mesh
from weapon_kit.ak import furniture as ak
from weapon_kit.shapes import across, crease, lerp_line, turned

from . import frame, shading
from .frame import BORE_Z, LEAN, P, Y, Z, made, mm, pts

TOP = [(560, 102.5), (541, 105.2), (500, 109.3), (450, 117), (400, 126.6), (385, 129.6), (370, 131), (356, 129),
       (345, 124.6), (334, 120.8), (322, 119.6), (300, 121), (200, 132.4), (100, 145), (45, 151.8), (12, 158)]
FOOT = [(580, 193), (555, 203), (500, 222), (400, 257), (300, 293), (200, 328.5), (100, 364.5), (70, 375), (46, 378)]
# column, half width, squareness, how much narrower the comb is
SHAPE = [(560, 17.2, 3.4, 0.0), (520, 16.8, 2.9, 0.02), (440, 16.2, 2.5, 0.04), (370, 16.6, 2.5, 0.08),
         (330, 17.2, 2.6, 0.12), (200, 18.4, 2.9, 0.14), (12, 19.6, 3.2, 0.12)]
RINGS = (546, 520, 490, 460, 430, 405, 388, 374, 362, 352, 343, 334, 322, 300, 250, 200, 150, 100, 60, 34, 22, 13)

# front strap, back strap, half width
GRIP = [((705.5, 222.5), (570.5, 211.5), 12.6), ((709, 231), (571, 219), 13.2), ((709, 241), (576.5, 229), 13.4),
        ((702, 252.5), (583, 239), 13.4), ((684, 261.5), (584.5, 252), 13.2), ((672, 278), (581, 270), 13.2),
        ((661, 309), (569, 300), 13.5), ((646, 351), (554, 342), 14.1), ((635.5, 384), (542, 374), 14.8),
        ((632.5, 401), (538.5, 392), 15.0), ((634, 416), (541, 408), 14.8), ((632.2, 423.5), (545.5, 415), 14.2),
        ((628.5, 430.5), (555, 422), 12.9), ((622, 435.3), (570, 428), 10.8), ((614, 437.4), (585, 433), 7.6),
        ((606, 437.6), (596, 436), 3.4)]
TANG = (553, 462)
MOUNT = [(571.5, 192, 0), (705, 192, 0), (705.5, 230, 0), (571.5, 219, 0)]

# column, foot row, top row, half width, foot radius, top radius in mm
LOWER = [(1150, 189.5, 89, 19.2, 16, 4), (1160, 192, 89, 19.8, 16, 4), (1171, 193.4, 89, 20.2, 16, 4),
         (1186, 191.8, 89, 20.6, 16.5, 4), (1200, 188.4, 89, 20.8, 17, 4), (1216, 184.0, 89, 20.9, 17.5, 4),
         (1234, 179.6, 89, 20.9, 18, 4), (1254, 176.2, 89, 20.8, 18, 4), (1290, 174.6, 89, 20.7, 18, 4),
         (1400, 175, 89, 20.3, 18, 4), (1456, 175.4, 89, 20.0, 18, 4), (1474, 172.8, 89, 19.6, 17.5, 4),
         (1485, 169, 89.6, 18.8, 16.5, 4), (1490.5, 165, 91, 17.8, 15, 4)]
UPPER = [(1256.5, 84, 22, 17.4, 2, 15.6), (1260, 84.6, 20.2, 17.9, 2, 16.2), (1330, 84.8, 21.4, 17.9, 2, 16.2),
         (1440, 84.8, 23.4, 17.7, 2, 16.0), (1476, 84.6, 24.8, 17.4, 2, 15.6), (1486, 84, 27.4, 16.6, 2, 14.8),
         (1490.5, 83, 31, 15.4, 2, 13.6)]
GAPS = [(1269, 1344), (1388, 1466)]
RING = [(1134, 183.6, 88, 18.6, 15, 3.6), (1137, 186, 87, 19.6, 16, 4), (1148.5, 189.4, 87, 19.9, 16, 4),
        (1151, 188.6, 88, 19.2, 15.4, 3.6)]
CAP = [(1488, 166.6, 89, 18.9, 15.4, 4), (1490, 168, 88, 19.4, 16, 4.2), (1504, 167.8, 88, 19.2, 16, 4.2),
       (1507, 164, 90.4, 17.6, 14.4, 3.4)]
FERRULES = ([(1244.5, 81.6, 27, 15.0, 2, 13.4), (1246.5, 82.6, 24.6, 16.0, 2, 14.4), (1258, 82.6, 23.6, 16.4, 2, 14.8)],
            [(1488.5, 83.4, 28.6, 15.8, 2, 14.2), (1500, 83.4, 29.6, 15.6, 2, 14.0), (1504.5, 82.4, 33.4, 13.8, 2, 12.2)])


def _lines(points):
    return [P(*p) for p in points]


def _yz(table):
    return [(Y(c), mm(half), square, slim) for c, half, square, slim in table]


STOCK = ak.Stock(_lines(TOP), _lines(FOOT), _yz(SHAPE), LEAN)


def _wood(table, grow=0.0):
    return [(Y(c), mm(half) + grow, Z(foot) - grow, Z(top) + grow, mm(rf), mm(rt)) for c, foot, top, half, rf, rt in table]


def _grip(bm):
    ak.grip(bm, [(P(*f), P(*b), mm(h)) for f, b, h in GRIP])


def _mount(bm):
    mesh.slab(bm, pts(MOUNT), -mm(10.8), mm(10.8), mm(1.2), steps=1)


def _lower_cuts(bm):
    ak.notches(bm, [sorted((Y(a), Y(b))) for a, b in GAPS], Z(89), mm(2.9), mm(5.0), up=False)


def _cap(bm):
    """The steel cap on the lower handguard, and the clamp and lever that hold it to the barrel."""
    ak.guard(bm, _wood(CAP))
    turned(bm, [(Y(1526.5), mm(8.6)), (Y(1525), mm(9.5)), (Y(1500), mm(9.5))], BORE_Z, 24)
    mesh.slab(bm, pts([(1496, 94, 0), (1520.5, 94, 2), (1522.5, 103, 1), (1522.5, 121, 0), (1496, 121, 0)]),
              -mm(7.2), mm(7.2), mm(0.8), steps=1)
    for s in (1, -1):
        across(bm, P(1512, 103), mm(2.2), s * mm(5), s * mm(8.6), 14)


def _rivet(bm):
    for s in (1, -1):
        across(bm, P(1460, 142), mm(1.7), s * mm(16), s * mm(21.0), 10, mm(0.4))


def _tang_screws(bm):
    for y, z in _screws():
        mesh.lathe(bm, [(0, mm(3.4)), (mm(1.5), mm(3.4)), (mm(1.9), mm(2.6)), (mm(2.05), mm(1.2))], (0, y, z - mm(2.4)),
                   (0, 0.16, 1), 18)


def _screw_slots(bm):
    for y, z in _screws():
        mesh.box(bm, (-mm(5), y - mm(0.5), z - mm(1.3)), (mm(5), y + mm(0.5), z + mm(3)))


def _screws():
    return [(Y(c), lerp_line(STOCK.top, Y(c))) for c in (516, 478)]


def _tang(bm):
    STOCK.tang(bm, *(Y(c) for c in TANG), mm(6.4), mm(0.2))


def _tang_cuts(bm):
    for y, z in _screws():
        mesh.cylinder(bm, (0, y - mm(0.3), z - mm(1.6)), (0, y + mm(0.6), z + mm(4)), mm(3.7), 18)


def _inlet(bm):
    STOCK.tang(bm, Y(566), Y(TANG[1] - 0.6), mm(6.55), mm(3.0), sink=mm(1.2))


def build():
    steel, wood = shading.STEEL, shading.WOOD
    stock = made("Stock", lambda bm: STOCK.build(bm, [Y(c) for c in RINGS]), wood, 0.3, angle=179, sharp=50, segments=1,
                 cut=_inlet)
    crease(made("ButtPlate", lambda bm: STOCK.plate(bm, Y(12.6), mm(4.9), mm(1.8)), steel, 0.2, angle=179, segments=1,
                parent=stock), 40)
    tang = made("Tang", _tang, steel, 0.2, angle=179, sharp=40, segments=1, parent=stock, cut=_tang_cuts)
    made("TangScrews", _tang_screws, shading.CARRIER, 0.2, angle=179, sharp=30, segments=1, parent=tang, cut=_screw_slots)
    crease(made("Grip", _grip, shading.GRIP, 0.3, angle=179, segments=1), 60)
    made("GripMount", _mount, steel, 0.3, segments=1)
    made("HandguardLower", lambda bm: ak.guard(bm, _wood(LOWER)), wood, 0.3, angle=179, sharp=42, segments=1,
         cut=_lower_cuts)
    crease(made("HandguardUpper", lambda bm: ak.guard(bm, _wood(UPPER)), shading.UPPER, 0.3, angle=179, segments=1), 45)
    crease(made("HandguardRing", lambda bm: ak.guard(bm, _wood(RING)), steel, 0.2, angle=179, segments=1), 35)
    crease(made("HandguardCap", _cap, steel, 0.2, angle=179, segments=1), 35)
    crease(made("HandguardRivet", _rivet, steel, 0.2, angle=179, segments=1), 35)

    def ferrules(bm):
        for table in FERRULES:
            ak.guard(bm, _wood(table))
    crease(made("UpperFerrules", ferrules, steel, 0.2, angle=179, segments=1), 35)
