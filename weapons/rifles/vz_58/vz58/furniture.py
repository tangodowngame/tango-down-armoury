"""The pressed wood-chip furniture: grip, handguards and the fixed stock with its steel ends."""
import math

from weapon_kit import grip as kit_grip
from weapon_kit import mesh
from weapon_kit.ak import furniture as ak
from weapon_kit.shapes import crease, lerp_line

from . import frame, shading
from .frame import GUARD, P, Y, Z, made, mm, pts

# the straps read off the picture as (row, column)
GRIP_BACK = [(176, 612), (184, 621.5), (192, 629.5), (200, 635), (208, 637.4), (216, 637.4), (224, 635), (232, 631), (240, 626), (248, 620.5), (256, 615.4), (272, 606),
             (288, 597.6), (304, 590.6), (320, 584.8), (336, 580), (352, 576), (364, 574.2)]
GRIP_FRONT = [(180, 757.6), (212, 757.4), (217, 754), (224, 743), (232, 732), (240, 724.6), (248, 719), (256, 714.6), (272, 707.4), (288, 701.6), (304, 697), (320, 693.6),
              (336, 691.2), (352, 689.6), (364, 689.0)]
# back strap row, front strap row, half width in mm
GRIP = [(180, 180.6, 13.4), (188, 191, 13.6), (197, 204, 13.2), (207, 214.6, 12.9), (217, 224, 12.9), (228, 236, 13.1), (242, 251, 13.5), (260, 270, 13.9), (282, 292, 14.3),
        (306, 315, 14.8), (330, 337, 15.3), (350, 354, 15.7), (361, 363, 15.8)]
GRIP_PLATE = [(617.6, 172.4, 0), (758, 172.4, 0), (758, 181.6, 0.8), (754, 182.0, 0.4), (624, 181.6, 0.6), (617.6, 177.6, 1.4)]

# column, foot row, top row, half width, foot radius and top radius in mm
LOWER = [(1108.6, 177.6, 104, 20.0, 14, 5), (1110.4, 179.4, 97, 21.0, 15, 5), (1115, 180.4, 91.4, 21.8, 15.6, 4.4), (1123, 180.4, 87, 22.2, 16, 4), (1132, 179.4, 85.4, 22.4, 16, 4),
         (1141, 175.4, 85.4, 22.4, 16.4, 4), (1150, 171.6, 85.4, 22.4, 16.8, 4), (1162, 169.4, 85.4, 22.4, 17, 4), (1180, 168.6, 85.4, 22.3, 17, 4), (1300, 166.4, 85.4, 21.9, 17, 4),
         (1440, 163.8, 85.4, 21.4, 16.6, 4), (1498, 162.4, 86, 21.0, 16.2, 4), (1503, 160.4, 88, 20.2, 15.6, 3.6)]
LOWER_CAP = [(1502, 159.4, 90, 19.6, 15, 3.4), (1504, 161.8, 88, 20.6, 16, 3.6), (1516, 161.0, 88.4, 20.4, 15.8, 3.6), (1519.4, 158, 90, 19.2, 14.6, 3.2),
             (1520.6, 153, 93, 17.4, 12.8, 3)]
UPPER = [(1247, 77.6, 34.6, 16.4, 1.6, 12.6), (1249, 78.4, 33.0, 17.0, 1.6, 13.2), (1380, 78.6, 32.8, 17.2, 1.6, 13.4), (1498, 78.2, 33.0, 17.0, 1.6, 13.2),
         (1502.6, 77.4, 35.0, 16.2, 1.6, 12.4)]
UPPER_CAPS = ([(1237, 79.4, 35.4, 15.4, 1.4, 12.0), (1238.6, 80.4, 33.8, 16.0, 1.4, 12.6), (1248.4, 80.4, 33.8, 16.0, 1.4, 12.6)],
              [(1501, 80.4, 34.2, 16.0, 1.4, 12.6), (1508, 80.4, 34.6, 15.8, 1.4, 12.4), (1513, 79, 40, 13.4, 1.4, 10.0)])
GAPS = ((1288, 1332), (1361, 1399), (1430, 1467))

TOP = [(0, 149.4), (22, 147.4), (102, 140), (202, 129.6), (302, 119.6), (382, 111.2), (412, 108.2), (432, 105), (452, 99.6), (482, 91.4), (512, 84.4), (542, 79.0), (562, 76.2),
       (590, 75.4)]
FOOT = [(0, 407.6), (42, 407.8), (62, 406), (82, 402.4), (102, 397.4), (122, 390.6), (142, 382.4), (162, 371.8), (202, 348.4), (262, 312.6), (322, 277.6), (382, 242), (412, 224.4),
        (442, 209.6), (472, 196.6), (502, 186.4), (532, 179.2), (562, 175.4), (600, 173.6)]
# the butt's hollow: the wood's end and the plate's back, as (row, column)
WOOD_END = [(147, 19.6), (165, 22), (180, 25), (195, 27.6), (210, 29.8), (225, 31.6), (240, 33), (255, 33.8), (270, 34), (285, 33.4), (300, 32), (315, 30.2), (330, 28), (345, 25.2),
            (360, 22.2), (375, 19), (390, 16.4), (407, 14.6)]
PLATE_BACK = [(147, 7.0), (165, 6.6), (180, 9.2), (195, 12), (210, 14.4), (225, 16.4), (240, 18), (255, 19), (270, 19.2), (285, 19), (300, 17.8), (315, 16), (330, 13.8), (345, 11),
              (360, 8), (375, 5), (390, 2), (407, 1.2)]
# along the stock from the butt: half width in mm, squareness, how much narrower the comb is
SHAPE = [(0.0, 19.6, 3.3, 0.12), (0.45, 18.6, 3.0, 0.12), (0.75, 16.8, 2.8, 0.06), (1.0, 16.2, 3.4, 0.0)]
STATIONS = (0.0, 0.012, 0.05, 0.10, 0.16, 0.22, 0.30, 0.42, 0.54, 0.64, 0.70, 0.75, 0.80, 0.86, 0.93, 1.0)
COUNT = 32
SLING = P(120, 262)


def _across(table, row):
    return lerp_line(table, row)


def _wood(table):
    return [(Y(c), mm(half), Z(foot), Z(top), mm(rf), mm(rt)) for c, foot, top, half, rf, rt in table]


def _grip(bm):
    rows = [(P(_across(GRIP_FRONT, f), f), P(_across(GRIP_BACK, b), b), mm(h)) for b, f, h in GRIP]
    # the heel is flat with a small round to it
    rows += [(P(688.4, 366.6), P(575.0, 365.6), mm(15.5)), (P(686.6, 368.6), P(577.0, 367.8), mm(14.8)), (P(682.6, 369.4), P(581.0, 369.0), mm(13.2))]
    kit_grip.grip(bm, rows, square=2.7, egg=0.05, count=30)


def _lower_cuts(bm):
    """Room for the receiver's nose and the barrel's underside, hidden once the rifle is together."""
    mesh.box(bm, (-mm(15.6), Y(1240), Z(92)), (mm(15.6), Y(1100), Z(70)))


def _upper_cuts(bm):
    ak.notches(bm, [sorted((Y(a), Y(b))) for a, b in GAPS], Z(78.6), mm(2.0), mm(2.6))


def _caps(bm):
    for table in UPPER_CAPS:
        ak.guard(bm, _wood(table))


def _liner(bm):
    """The steel tray between the handguards: a dark floor to the gap between them."""
    mesh.slab(bm, pts([(1229, 62, 0), (1508, 62, 0), (1508, 94, 0), (1229, 94, 0)]), -mm(11.6), mm(11.6), mm(0.8), steps=1)


def _point(t, u):
    """A place on the stock's side view: t from the butt to the receiver, u from the comb to the foot."""
    def col(v):
        butt = _across(WOOD_END, 147 + v * 260)
        return butt + (557.4 + 9.0 * v - butt) * t
    top, foot = lerp_line(TOP, col(0)), lerp_line(FOOT, col(1))
    return col(u), top + (foot - top) * u


def _section(t):
    half, n, slim = (lerp_line([(s[0], s[k]) for s in SHAPE], t) for k in (1, 2, 3))
    out = []
    for i in range(COUNT):
        a = 2 * math.pi * i / COUNT
        c, s = math.cos(a), math.sin(a)
        x, v = (math.copysign(abs(k) ** (2 / n), k) for k in (c, s))
        out.append((x * mm(half) * (1 - slim * max(0.0, v)), 0.5 - v / 2))
    return out


def _stock_ring(t, scale=1.0):
    ring = []
    for x, u in _section(t):
        c, r = _point(t, 0.5 + (u - 0.5) * scale)
        ring.append((x * scale, *P(c, r)))
    return ring


def _stock(bm):
    mesh.loft(bm, [_stock_ring(t, 0.985 if t == 0 else 1.0) for t in STATIONS])


def _collar(bm):
    """The steel sleeve that carries the stock on the receiver."""
    rings = []
    for back, k in ((0.0, 1.0), (0.4, 1.02), (13.8, 1.02), (14.4, 1.0)):
        ring = []
        for x, u in _section(1.0):
            u = 0.5 + (u - 0.5) * k
            c = 557.6 + 9.0 * u + back
            ring.append((x * k, *P(c, lerp_line(TOP, 566) + (lerp_line(FOOT, 574) - lerp_line(TOP, 566)) * u)))
        rings.append(ring)
    mesh.loft(bm, rings)


def _plate(bm):
    """The steel butt plate, hollowed to the shoulder like the wood it covers."""
    def ring(k, back):
        out = []
        for x, u in _section(0.0):
            u = 0.5 + (u - 0.5) * k
            row = 147.2 + u * 260
            wood, plate = _across(WOOD_END, row), _across(PLATE_BACK, row)
            out.append((x * k, *P(wood + (plate - wood) * back, row)))
        return out
    mesh.loft(bm, [ring(1.0, 0.0), ring(1.004, 0.12), ring(1.004, 0.72), ring(0.985, 0.94), ring(0.95, 1.0), ring(0.7, 1.0), ring(0.4, 1.0), ring(0.12, 1.0)])


def _sling_bar(bm):
    """The bar for the sling on the stock's left side."""
    y, z = SLING
    x = mm(17.6)
    for dz in (mm(9.5), -mm(9.5)):
        mesh.slab(bm, [(y - mm(3.4), z + dz - mm(3.4), mm(2)), (y + mm(3.4), z + dz - mm(3.4), mm(2)), (y + mm(3.4), z + dz + mm(3.4), mm(2)), (y - mm(3.4), z + dz + mm(3.4), mm(2))],
                  x - mm(1), x + mm(3.0), mm(0.6), steps=1)
    path = mesh.fillet([(x + mm(1), z + mm(9.5)), (x + mm(4.6), z + mm(8.6), mm(2.0)), (x + mm(4.6), z - mm(8.6), mm(2.0)), (x + mm(1), z - mm(9.5))], 0.0, segs=4,
                       closed=False)
    mesh.sweep(bm, [(a, y, b) for a, b in path], mm(1.5), 8)


def build():
    wood, fine, steel = shading.WOOD, shading.WOOD_FINE, shading.STEEL
    crease(made("Grip", _grip, fine, 0.1, angle=179, segments=1), 50)
    made("GripPlate", lambda bm: mesh.slab(bm, pts(GRIP_PLATE), -mm(12.4), mm(12.4), mm(1.0), steps=1), steel, 0.25, segments=1)
    made("HandguardLower", lambda bm: ak.guard(bm, _wood(LOWER)), fine, 0.1, angle=179, sharp=46, segments=1, cut=_lower_cuts)
    crease(made("LowerCap", lambda bm: ak.guard(bm, _wood(LOWER_CAP)), steel, 0.1, angle=179, segments=1), 40)
    made("HandguardUpper", lambda bm: ak.guard(bm, _wood(UPPER)), fine, 0.1, angle=179, sharp=46, segments=1, cut=_upper_cuts)
    crease(made("UpperCaps", _caps, steel, 0.1, angle=179, segments=1), 40)
    crease(made("GuardLiner", _liner, shading.BARREL, 0.1, angle=179, segments=1), 40)
    fixed = made.into(frame.FIXED)
    stock = crease(fixed("Stock", _stock, wood, 0.1, (0.0, *P(569, 124)), 179, segments=1), 60)
    crease(fixed("StockCollar", _collar, steel, 0.1, angle=179, segments=1, parent=stock), 40)
    crease(fixed("ButtPlate", _plate, steel, 0.1, angle=179, segments=1, parent=stock), 50)
    crease(fixed("StockSlingBar", _sling_bar, steel, 0.1, angle=179, segments=1, parent=stock), 45)
