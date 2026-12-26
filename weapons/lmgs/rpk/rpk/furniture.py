"""The wood: the club-foot stock whose cut-in underside is held by the left hand, a plain pistol grip,
and the long swelling handguard with its upper half."""
from weapon_kit import mesh
from weapon_kit.ak import furniture as ak
from weapon_kit.shapes import Contour, across, board, crease, lerp_line, turned

from . import frame, shading
from .frame import BORE_Z, P, Y, Z, made, mm, pts

# column, row, corner radius, edge radius, both in mm
OUTER = [(1712, 118.4, 0, 9.0), (1640, 110, 0, 11.0), (1550, 100, 90, 12.0), (1450, 90, 90, 12.0),
         (1395, 82.6, 60, 11.5), (1350, 79, 40, 10.0), (1300, 75.4, 0, 9.0), (1300, 146.4, 0, 6.0), (1350, 151.7, 30, 8.0),
         (1400, 165.5, 80, 10.5), (1432, 171, 60, 11.0), (1454, 179.4, 26, 11.0), (1474, 192.4, 26, 11.0),
         (1487, 211, 34, 10.5), (1496, 240, 60, 9.5), (1503.4, 277.4, 11.5, 8.0), (1550, 282.5, 0, 9.0),
         (1610, 287.4, 0, 9.0), (1650, 291.2, 0, 9.0), (1700, 295.6, 0, 9.0)]
FRONT = 1322
HALF = [(1322, 16.8), (1345, 16.7), (1400, 16.0), (1470, 16.2), (1560, 17.0), (1690, 17.6)]
PLATE_FRONT = ((1689.6, 115.8), (1677.0, 293.6))
PLATE_HALF, PLATE_THICK = mm(17.9), mm(3.9)

# front strap, back strap, half width
GRIP = [((1212, 161), (1302, 150), 11.8), ((1206.4, 166.4), (1300, 160), 12.8), ((1204.8, 170.6), (1295.6, 170), 13.2), ((1207.4, 180), (1291.4, 180.5), 13.4),
        ((1222, 188), (1290.6, 189), 13.3), ((1236.4, 197), (1291.4, 198), 13.1), ((1242.5, 218), (1298.6, 217), 13.2),
        ((1250, 244), (1309.4, 246), 13.7), ((1257.6, 265.5), (1318.2, 267), 14.3), ((1262.6, 287), (1324, 286), 14.8),
        ((1259.4, 301), (1325, 298), 14.8), ((1258.6, 309), (1321.6, 306), 14.2), ((1260.4, 315), (1314, 310.6), 12.9),
        ((1265.6, 318.6), (1305, 314.4), 10.6), ((1271.4, 320.4), (1295, 318.0), 7.2), ((1278, 321), (1287, 320), 3.2)]
MOUNT = [(1303.5, 141, 0), (1210, 141, 0), (1209.6, 163.6, 2), (1222, 165.6, 0), (1303.5, 153.6, 1)]

# column, foot row, top row, half width, foot radius, top radius in mm
LOWER = [(642.5, 129.4, 68, 18.6, 13.5, 4), (646, 134.8, 67, 20.4, 15.5, 4), (654, 138, 67, 21.6, 17, 4),
         (663, 137.4, 67, 21.8, 17, 4), (674, 134.6, 67, 21.8, 17.5, 4), (690, 132.2, 67, 21.8, 18, 4),
         (740, 131.4, 67, 21.8, 18, 4), (780, 132.6, 67, 21.9, 18, 4), (800, 135.2, 67, 22.1, 18, 4),
         (820, 138.6, 67, 22.3, 18, 4), (840, 141, 67, 22.3, 18, 4), (862, 140, 67, 21.8, 17.5, 4),
         (879, 137.4, 67, 20.8, 17, 4), (884.5, 135.6, 68, 20.0, 16, 4)]
UPPER = [(643, 63.4, 26, 15.6, 2, 13.8), (646, 64, 23, 17.2, 2, 15.4), (656, 64.2, 21.6, 18.2, 2, 16.4),
         (720, 64.2, 20.0, 18.4, 2, 16.6), (794, 64.2, 18.2, 18.4, 2, 16.6), (801, 64, 19.2, 17.8, 2, 16.0),
         (804.5, 63.4, 22, 16.4, 2, 14.6)]
GAPS = [(668, 712), (750, 797)]
RING = [(884, 134.6, 72, 18.6, 15, 3.6), (886, 136.8, 70.6, 19.3, 15.8, 4), (896.8, 136.8, 70.6, 19.3, 15.8, 4),
        (898.8, 135, 72, 18.6, 15, 3.6)]
CAP = [(629.4, 126, 64, 17.6, 14, 3.6), (631.4, 129.4, 62.4, 19.0, 15.6, 4.2), (643.6, 130.6, 62.4, 19.4, 15.6, 4.2),
       (645, 129.0, 64, 18.6, 15, 3.6)]
FERRULES = ([(631, 60.4, 30, 13.0, 2, 11.6), (633, 61.2, 26.4, 15.0, 2, 13.4), (644.5, 61.4, 24.8, 16.2, 2, 14.6)],
            [(803, 61.4, 20.6, 16.4, 2, 14.8), (813.4, 61.2, 21.4, 16.0, 2, 14.4), (815.4, 60.4, 25, 14.0, 2, 12.6)])
CLAMP = [(604, 59.8, 1.5), (637, 59.8, 0), (637, 106, 0), (610, 106, 2), (604, 100, 1.5)]
RIVET = (660, 112)
TANG = (1324, 1386)
TANG_SCREW = 1368
SWIVEL = (1558, 261)


def _half(side, y, z):
    return mm(lerp_line([(Y(c), h) for c, h in HALF], y))


def _contour(points, into, segs=4):
    return Contour([(*P(c, r), mm(k), mm(e)) for c, r, k, e in points], into, segs, longest=mm(24))


def _stock(bm):
    grid = [P(col, row) for col in range(1352, 1690, 32) for row in range(94, 284, 28)]
    board(bm, _contour(OUTER, mm(0.1)), [], _half, lambda side, y, z, r: r, grid, steps=4)


def _top(y):
    line = sorted((Y(c), Z(r)) for c, r, _, _ in OUTER[:6])
    return lerp_line(line, y)


def _strap(bm, y0, y1, half, proud, sink):
    """The receiver's tang along the wrist, square ended at the front and round behind."""
    rings = []
    for y, w in ((y0, 1.0), (y0 + mm(12), 1.0), (y1 - mm(14), 1.0), (y1 - half, 1.0), (y1 - half * 0.5, 0.86),
                 (y1 - half * 0.13, 0.5), (y1, 0.12)):
        z = _top(y)
        xs = [half * w * k for k in (-1, -0.5, 0, 0.5, 1)]
        rings.append([(x, y, z + proud - (x / mm(16.8)) ** 2 * mm(2.4)) for x in xs]
                     + [(half * w, y, z - sink), (-half * w, y, z - sink)])
    mesh.loft(bm, rings)


def _stock_cuts(bm):
    """Saws both ends square to what they meet, and lets the tang in."""
    ahead, behind = Y(1280), Y(1730)
    mesh.box(bm, (-mm(40), ahead, Z(170)), (mm(40), Y(FRONT), Z(50)))
    (c0, r0), (c1, r1) = PLATE_FRONT
    k = (c1 - c0) / (r1 - r0)
    mesh.prism(bm, [P(c0 + k * (90 - r0), 90), (behind, Z(90)), (behind, Z(320)), P(c0 + k * (320 - r0), 320)], -mm(40), mm(40))
    _strap(bm, Y(TANG[0] - 12), Y(TANG[1] + 0.5), mm(6.6), mm(4.0), mm(2.0))


def _tang(bm):
    _strap(bm, Y(TANG[0]), Y(TANG[1]), mm(6.4), mm(0.5), mm(4.0))


def _screw_at():
    return Y(TANG_SCREW), _top(Y(TANG_SCREW))


def _tang_cuts(bm):
    y, z = _screw_at()
    mesh.cylinder(bm, (0, y, z - mm(1.4)), (0, y - mm(0.5), z + mm(4)), mm(4.1), 18)


def _tang_screw(bm):
    y, z = _screw_at()
    mesh.lathe(bm, [(0, mm(3.8)), (mm(1.6), mm(3.8)), (mm(2.2), mm(2.9)), (mm(2.4), mm(1.2))], (0, y, z - mm(2.4)),
               (0, -0.12, 1), 18)


def _screw_slot(bm):
    y, z = _screw_at()
    mesh.box(bm, (-mm(5), y - mm(0.55), z - mm(1.0)), (mm(5), y + mm(0.55), z + mm(3)))


def _plate(bm):
    """The butt plate, rounded over its back edge and a little dished."""
    (c0, r0), (c1, r1) = PLATE_FRONT
    (y0, z0), (y1, z1) = P(c0, r0 - 0.8), P(c1, r1 + 0.8)
    span = z0 - z1

    def ring(grow, back, dish=0.0):
        half, r = PLATE_HALF - grow, mm(9.0) - grow * 0.6
        out = []
        for x, _, z in mesh.rounded_rect(0.0, half, z1 + grow, z0 - grow, r, r, 5):
            t = (z0 - z) / span
            out.append((x, y0 + (y1 - y0) * t + back, z))
        return out
    t = PLATE_THICK
    mesh.loft(bm, [ring(0, 0), ring(0, t - mm(1.6)), ring(mm(0.5), t - mm(0.5)), ring(mm(1.6), t)])


def _plate_screws(bm):
    for t in (0.17, 0.83):
        y, z = _plate_at(t)
        mesh.lathe(bm, [(-mm(2), mm(4.0)), (mm(0.7), mm(4.0)), (mm(1.4), mm(3.0)), (mm(1.6), mm(1.2))], (0, y, z),
                   (0, 1, 0), 16)


def _plate_at(t):
    (c0, r0), (c1, r1) = PLATE_FRONT
    (y0, z0), (y1, z1) = P(c0, r0), P(c1, r1)
    return y0 + (y1 - y0) * t + PLATE_THICK, z0 + (z1 - z0) * t


def _plate_slots(bm):
    for t in (0.17, 0.83):
        y, z = _plate_at(t)
        mesh.box(bm, (-mm(5), y + mm(0.6), z - mm(0.5)), (mm(5), y + mm(4), z + mm(0.5)))


def _swivel(bm):
    """The sling's wire loop on its screwed plate, low on the left of the stock."""
    y, z = P(*SWIVEL)
    x = _half(1, y, z)
    side = [(mm(-16), mm(-6.2)), (mm(16), mm(-6.2)), (mm(16), mm(6.2)), (mm(-16), mm(6.2))]
    mesh.slab(bm, [(y + a, z + b, mm(6.1)) for a, b in side], x - mm(1.4), x + mm(1.7), mm(0.5), steps=1, segs=5)
    # the bulge the loop turns in, and a screw at each end
    mesh.slab(bm, [(y + a, z + b, mm(1.5)) for a, b in ((mm(3), mm(-4.8)), (mm(10), mm(-4.8)), (mm(10), mm(4.8)),
                                                       (mm(3), mm(4.8)))], x, x + mm(7.0), mm(1.4), steps=2)
    for a in (-10.4, 13.0):
        mesh.lathe(bm, [(0, mm(2.6)), (mm(2.6), mm(2.6)), (mm(3.1), mm(1.8))], (x, y + mm(a), z), (1, 0, 0), 12)
    x += mm(4.2)
    bow = mesh.fillet([(y + mm(a), z + mm(b), mm(r)) for a, b, r in
                       ((6.5, 7, 0), (10.5, 13, 3), (15, 11, 3.4), (11.0, -14, 5), (5.5, -26, 4), (0.5, -25, 4),
                        (2.4, -14, 4), (6.5, -7, 0))], 0.0, segs=3, closed=False)
    mesh.sweep(bm, [(x, a, b) for a, b in [(y + mm(6.5), z + mm(3)), *bow, (y + mm(6.5), z - mm(3))]], mm(1.35), 6)


def _wood(table):
    return [(Y(c), mm(half), Z(foot), Z(top), mm(rf), mm(rt)) for c, foot, top, half, rf, rt in table]


def _guard(table):
    return lambda bm: ak.guard(bm, _wood(table))


def _lower_cuts(bm):
    ak.notches(bm, [sorted((Y(a), Y(b))) for a, b in GAPS], Z(67), mm(3.6), mm(5.0), up=False)


def _cap(bm):
    """The steel cap on the front of the wood, and the clamp that holds it to the barrel."""
    ak.guard(bm, _wood(CAP))
    mesh.slab(bm, pts(CLAMP), -mm(11.0), mm(11.0), mm(1.4), steps=1)
    for s in (1, -1):
        across(bm, P(618, 97), mm(2.6), s * mm(8), s * mm(12.3), 14, mm(0.4))


def _rivet(bm):
    for s in (1, -1):
        across(bm, P(*RIVET), mm(2.2), s * mm(17), s * mm(22.9), 12, mm(0.5))


def _ferrules(bm):
    for table in FERRULES:
        ak.guard(bm, _wood(table))


def build():
    steel, wood = shading.STEEL, shading.WOOD
    stock = made("Stock", _stock, wood, 0.2, angle=179, sharp=40, segments=1, cut=_stock_cuts)
    plate = crease(made("ButtPlate", _plate, steel, 0.2, angle=179, segments=1, parent=stock), 40)
    made("ButtScrews", _plate_screws, shading.CARRIER, 0.2, angle=179, sharp=30, segments=1, parent=plate, cut=_plate_slots)
    tang = made("Tang", _tang, steel, 0.2, angle=179, sharp=40, segments=1, parent=stock, cut=_tang_cuts)
    made("TangScrew", _tang_screw, shading.CARRIER, 0.2, angle=179, sharp=30, segments=1, parent=tang, cut=_screw_slot)
    crease(made("SlingLoop", _swivel, steel, 0.2, angle=179, segments=1, parent=stock), 40)
    crease(made("Grip", lambda bm: ak.grip(bm, [(P(*f), P(*b), mm(h)) for f, b, h in GRIP]), shading.GRIP, 0.3,
                angle=179, segments=1), 60)
    made("GripMount", lambda bm: mesh.slab(bm, pts(MOUNT), -mm(14.4), mm(14.4), mm(1.2), steps=1), steel, 0.3, segments=1)
    made("HandguardLower", _guard(LOWER), wood, 0.3, angle=179, sharp=42, segments=1, cut=_lower_cuts)
    crease(made("HandguardUpper", _guard(UPPER), shading.UPPER, 0.3, angle=179, segments=1), 45)
    crease(made("HandguardRing", _guard(RING), steel, 0.2, angle=179, segments=1), 35)
    crease(made("HandguardCap", _cap, steel, 0.2, angle=179, segments=1), 35)
    crease(made("HandguardRivet", _rivet, steel, 0.2, angle=179, segments=1), 35)
    crease(made("UpperFerrules", _ferrules, steel, 0.2, angle=179, segments=1), 35)
