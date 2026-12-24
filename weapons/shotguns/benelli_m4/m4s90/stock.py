"""The pistol grip with the collapsible stock, and the one-piece fixed stock that replaces them.

To retract the stock: move Stock along its own Y by -SLIDE. StockTube, its parent, lies along the
tube, so the slide needs no other axis. The pad and cheek piece hang from Stock."""
import math

import bmesh

from weapon_kit import hk, mesh
from weapon_kit.shotgun import TURNED, furniture, incline, points

from . import frame, shading
from .frame import FIXED, FRAME, P, Y, Z, collapsible, fixed, mm

HALF = frame.GRIP_HALF
FRONT_STRAP = [(915, 308), (900, 345), (875, 405), (855, 450), (850.5, 472), (855, 487),
               (868, 499), (871, 511)]
BACK_STRAP = [(779, 305), (774, 325), (750, 368), (728, 408), (707, 450), (701, 466), (703, 480),
              (714, 491)]
GRIP = hk.Grip([P(*p) for p in FRONT_STRAP], [P(*p) for p in BACK_STRAP], mm(14.4),
               groove_depth=0.0, swell=mm(0.8), flare=mm(0.6),
               foot=((mm(0.7), mm(0.7)), (mm(2.0), mm(1.3))))
HEAD = [(889, 95.5, 0), (912, 188, 0), (912, 214, 1), (917, 222, 2), (929, 286, 2), (918, 306, 6),
        (905, 332, 6), (800, 332, 6), (780, 306, 12), (770, 283, 10), (752, 270, 10),
        (735, 267, 10), (705.5, 274, 1.2), (709, 250, 6), (716, 233, 3), (725, 227, 3),
        (740, 209, 6), (799, 157, 8), (816, 124, 4)]
TONGUE = [(905, 214, 0), (918, 222, 1), (953, 288, 1), (953, 292, 1), (928, 298, 6), (910, 304, 0),
          (900, 304, 0)]
TONGUE_HALF = mm(8.6)
SEAM = [(725, 227), (760, 212), (790, 203), (818, 207), (838, 224), (847, 250), (853, 268)]
SEAM_LOW = [(845, 243), (849, 258), (858, 272), (885, 286), (906, 300), (917, 312)]
RIBS = [(280, 803, 850), (295, 803, 880), (310, 800, 893), (325, 795, 890), (340, 787, 884),
        (354.5, 778, 878), (369.5, 769, 871), (385, 760, 864), (400, 751, 858), (415, 742, 851),
        (430, 733, 845), (446, 727, 840)]
RIB_FALL, RIB_IN = 0.075, mm(13.4)
# the head narrows to the grip between these rows
WAIST, WAIST_HALF = (224.0, 262.0), mm(14.4)
PIN = (863, 214)

TILT = frame.STOCK_TILT
TUBE_R = mm(9.5)
AXIS_Y, AXIS_Z = frame.STOCK_AXIS
ALONG = (0.0, math.cos(math.radians(TILT)), math.sin(math.radians(TILT)))
SLIDE = (frame.OVERALL - frame.RETRACTED) / ALONG[1]
TUBE_COLS = (858.0, 432.0)
SLEEVE_COLS = (518.0, 104.0)
SLEEVE_R, SOCKET_R = mm(12.6), mm(13.4)
SOCKET_COLS = (848.0, 660.0)
RUNNING = mm(0.35)

WEB_HALF = mm(8.0)
WEB = [(90, 186, 1), (170, 186, 0), (420, 214, 3), (428, 258, 6), (380, 290, 0), (100, 362, 0)]
WINDOW = [(147, 224, 3), (156, 214, 3), (212, 214, 1), (212, 293, 1), (200, 303, 1),
          (165, 311.5, 2), (151, 311, 3)]
SLOT = [(122, 222, 2.2), (134, 221, 2.2), (139, 308, 2.2), (128, 310, 2.2)]
TOE = [(94, 350, 0), (200, 330, 0), (200, 373, 8), (180, 385, 8), (160, 415, 20), (147, 440, 20),
       (138, 478, 3), (128, 486, 3), (92, 499, 0)]
TOE_HOLE = (138, 411)
BUTT = [(69.6, 188.6, 0), (93, 190, 2), (95, 215, 3), (101, 330, 20), (112, 420, 20),
        (118, 485, 2), (97, 494, 0), (82, 380, 0)]
PAD = [(9, 208, 0), (12, 196, 4), (22, 191, 4), (69, 185, 0), (81.6, 380, 0), (96.6, 498.5, 0),
       (40, 520, 3), (30, 517, 4), (27, 500, 3)]
PAD_HALF, BUTT_HALF = mm(19.6), mm(18.4)
BOSS = [(368, 221, 4), (385, 209, 6), (420, 208, 5), (434, 232, 5), (424, 256, 6), (404, 268, 6),
        (368, 276, 2)]
BOSS_HALF, BUTTON = mm(15.4), (393, 240)

CHEEK = [(158.5, 176.6, 2), (595, 129, 1.5), (600, 152, 1.5),
         (540, 196, 0), (478, 230, 6), (434, 226, 3), (424, 208, 3),
         (400, 203, 6), (378, 208, 6), (367, 222, 3), (365, 280, 3),
         (330, 293, 10), (280, 305, 20), (250, 306, 20), (206, 299, 20), (184, 277, 20),
         (167, 250, 20), (160, 225, 10), (158, 200, 6)]
CHEEK_HALF, CHEEK_IN = mm(20.6), mm(18.2)
CHEEK_ROOM = [(166, 184.4), (612, 135.8), (612, 340), (140, 340), (140, 220), (166, 220)]


def _axis(col):
    """A point on the stock tube's axis."""
    y = Y(col)
    return (0.0, y, AXIS_Z + (y - AXIS_Y) * ALONG[2] / ALONG[1])


def Q(c, r):
    """The fixed stock is on another picture (imfdb-07), matched at the receiver's rear."""
    return P(881 + (c - 630) * 1.42, 98 + (r - 79) * 1.42)


COMB = ((17, 165), (59, 160), (100, 157), (300, 134), (400, 121), (500, 110),
        (570, 100), (592, 95.6))
BELLY = ((43, 397), (87, 381), (150, 352), (200, 331), (300, 288), (400, 246), (480, 210),
         (516, 197), (570, 180), (600, 172))
WIDTH = ((17, 20.0), (100, 20.0), (300, 18.6), (480, 15.6), (530, 15.0), (600, 14.4))
BUTT_COLS = (59.6, 110, 200, 300, 400, 480, 530, 570, 592)
RAKE = 0.113
RECESS = [(180, 204, 0.6), (250, 187, 0.6), (270, 215, 0.6), (266, 251, 0.6), (200, 268, 0.6)]
RECESS_IN = mm(15.2)
BAR = ((206, 202), (222, 262))


def _head(bm):
    mesh.slab(bm, points(FRAME, HEAD), -HALF, HALF, mm(4.0), steps=3)
    z1, z0 = (Z(r) for r in WAIST)
    for z in (z1, z0):
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                               plane_co=(0, 0, z), plane_no=(0, 0, 1))
    for v in bm.verts:
        t = min(1.0, max(0.0, (z1 - v.co.z) / (z1 - z0)))
        v.co.x *= 1.0 + (WAIST_HALF / HALF - 1.0) * t
    mesh.slab(bm, points(FRAME, TONGUE), -TONGUE_HALF, TONGUE_HALF, mm(1.5), steps=1)
    GRIP.build(bm)


def _head_cuts(bm):
    for pts, half in ((SEAM, HALF), (SEAM_LOW, WAIST_HALF)):
        line = mesh.fillet([P(*p) for p in pts], mm(12), 5, closed=False)
        seam = mesh.strip(line, mm(0.9))
        for x0, x1 in ((half - mm(0.7), mm(30)), (-mm(30), -half + mm(0.7))):
            mesh.prism(bm, seam, x0, x1)
    furniture.grip_ribs(bm, [(P(c0, r), P(c1, r + (c1 - c0) * RIB_FALL)) for r, c0, c1 in RIBS],
                        RIB_IN, mm(1.4))


def _grip_cuts(bm):
    _head_cuts(bm)
    mesh.cylinder(bm, _axis(SOCKET_COLS[0]), _axis(SOCKET_COLS[1]), SOCKET_R, 32)


def _pin(bm):
    for side in (1, -1):
        hk.pin_head(bm, side, HALF - mm(0.6), *P(*PIN), r=mm(3.4), proud=mm(1.6), segs=14)


def _tube(bm):
    a, b = _axis(TUBE_COLS[0]), _axis(TUBE_COLS[1])
    length = math.dist(a, b)
    mesh.lathe(bm, [(0.0, 0.0), (0.0, mm(9.0)), (mm(0.5), TUBE_R), (length - mm(0.5), TUBE_R),
                    (length, mm(9.0)), (length, 0.0)], a, ALONG, 32)


def _stock(bm):
    a, b = _axis(SLEEVE_COLS[0]), _axis(SLEEVE_COLS[1])
    length = math.dist(a, b)
    bore = TUBE_R + RUNNING
    mesh.lathe(bm, [(length - mm(1.5), 0.0), (length - mm(1.5), bore), (0.0, bore),
                    (0.0, SLEEVE_R - mm(0.8)), (mm(0.8), SLEEVE_R), (length, SLEEVE_R),
                    (length, 0.0)], a, ALONG, 32)
    for outline in (WEB, TOE):
        mesh.slab(bm, points(FRAME, outline), -WEB_HALF, WEB_HALF, mm(1.5), steps=1)
    mesh.slab(bm, points(FRAME, BUTT), -BUTT_HALF, BUTT_HALF, mm(3.0), steps=2)
    mesh.slab(bm, points(FRAME, BOSS), -BOSS_HALF, BOSS_HALF, mm(1.5), steps=1)
    y, z = P(*BUTTON)
    for side in (1, -1):
        mesh.lathe(bm, [(0.0, 0.0), (0.0, mm(8.4)), (mm(2.6), mm(8.4)), (mm(3.6), mm(7.4)),
                        (mm(3.6), 0.0)], (side * (BOSS_HALF - mm(0.4)), y, z), (side, 0, 0), 24)


def _stock_cuts(bm):
    """The web's openings, and the bore again where web, toe and boss cross it."""
    for outline in (WINDOW, SLOT):
        mesh.prism(bm, mesh.fillet(points(FRAME, outline), 0.0, 3), -mm(30), mm(30))
    y, z = P(*TOE_HOLE)
    mesh.cylinder(bm, (-mm(30), y, z), (mm(30), y, z), mm(3.8), 16)
    a, b = _axis(SLEEVE_COLS[0] + 6), _axis(SLEEVE_COLS[1])
    k = 1.0 - mm(1.5) / math.dist(a, b)
    end = tuple(p + (q - p) * k for p, q in zip(a, b))
    mesh.cylinder(bm, a, end, TUBE_R + RUNNING, 32)


def _pad(bm):
    mesh.slab(bm, points(FRAME, PAD), -PAD_HALF, PAD_HALF, mm(5.0), steps=3)


def _cheek(bm):
    mesh.slab(bm, points(FRAME, CHEEK), -CHEEK_HALF, CHEEK_HALF, mm(2.2), steps=2)


def _cheek_cuts(bm):
    mesh.prism(bm, [P(*p) for p in CHEEK_ROOM], -CHEEK_IN, CHEEK_IN)


def _butt(col, grow=0.0):
    f = furniture.at
    half = mm(f(WIDTH, col, 1)) + grow
    y, comb = Q(col, f(COMB, col, 1))
    low = col
    for _ in range(3):
        low = col + RAKE * (f(BELLY, low, 1) - f(COMB, col, 1))
    floor = Q(low, f(BELLY, low, 1))[1]
    return y, floor - grow, comb + grow, half, half * 0.62, half * 0.62, -RAKE


def _fixed(bm):
    _head(bm)
    furniture.butt(bm, [_butt(c) for c in reversed(BUTT_COLS)])


def _fixed_cuts(bm):
    _head_cuts(bm)
    pts = mesh.fillet([(*Q(c, r), mm(k)) for c, r, k in RECESS], 0.0, 2)
    for x0, x1 in ((RECESS_IN, mm(30)), (-mm(30), -RECESS_IN)):
        mesh.prism(bm, pts, x0, x1)


def _fixed_pad(bm):
    seam, heel = Q(BUTT_COLS[0], 0)[0], Q(17, 0)[0]
    rings = []
    for y, grow in ((seam, 0.0), (seam + mm(0.5), mm(0.5)), (heel - mm(4.0), mm(0.5)),
                    (heel - mm(1.2), -mm(1.0)), (heel, -mm(4.0))):
        _, *rest = _butt(BUTT_COLS[0], grow)
        rings.append((y, *rest))
    furniture.butt(bm, rings)


def _fixed_fittings(bm):
    """The grip's pin, and the sling bar across the recess on each side."""
    _pin(bm)
    a, b = Q(*BAR[0]), Q(*BAR[1])
    for side in (1, -1):
        x = side * (RECESS_IN + mm(1.9))
        mesh.sweep(bm, [(x, *a), (x, *b)], mm(1.1), 8)


def build():
    furn, steel, rubber = shading.FURNITURE, shading.STEEL, shading.RUBBER
    collapsible("Grip", _head, furn, 0.4, merge=mm(0.12), sharp=35, segments=1, cut=_grip_cuts)
    collapsible("GripPin", _pin, steel, 0.2, segments=1)
    tube = collapsible("StockTube", _tube, steel, 0.2, (0.0, AXIS_Y, AXIS_Z), TURNED)
    incline(tube, TILT)
    stock = collapsible("Stock", _stock, furn, 0.3, _axis(SLEEVE_COLS[0]), merge=mm(0.15),
                        sharp=35, segments=1, cut=_stock_cuts)
    incline(stock, TILT, tube)
    pad = collapsible("StockPad", _pad, rubber, 0.3, _axis(85), segments=1)
    incline(pad, TILT, stock)
    cheek = collapsible("CheekPiece", _cheek, furn, 0.3, (0.0, *P(393, 240)), merge=mm(0.12),
                        sharp=35, segments=1, cut=_cheek_cuts)
    incline(cheek, TILT, stock)
    fixed("FixedStock", _fixed, furn, 0.4, merge=mm(0.12), sharp=35, segments=1, cut=_fixed_cuts)
    fixed("FixedPad", _fixed_pad, rubber, 0.3, segments=1)
    fixed("FixedFittings", _fixed_fittings, steel, 0.2, segments=1)


__all__ = ["FIXED", "SLIDE", "build"]
