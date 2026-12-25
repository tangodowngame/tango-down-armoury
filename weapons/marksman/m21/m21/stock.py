"""The walnut stock, its butt plate with the hinged shoulder rest, the sling swivels, and the ribbed
fibreglass handguard over the barrel."""
import math

from mathutils import Vector

from weapon_kit import mesh
from weapon_kit.shapes import crease, lerp_line, side_slab, smooth

from . import frame, shading
from .frame import LEFT, P, RIGHT, Y, Z, made, mm, pts

TOP = [(40, 304), (230, 302), (300, 300), (500, 296), (700, 290), (900, 286), (985, 286), (1012, 287), (1036, 293),
       (1060, 301), (1085, 311), (1105, 317), (1122, 319.5), (1140, 318), (1160, 310), (1200, 288), (1250, 264), (1300, 238),
       (1325, 226), (1342, 219), (1360, 217.5), (1395, 219), (1440, 222), (2243, 222), (2246, 187), (3560, 188.5)]
FOOT = [(100, 836), (135, 840), (160, 844), (200, 842), (240, 836), (300, 816), (400, 779), (500, 739), (600, 702),
        (700, 664), (800, 628), (850, 606), (880, 594.5), (910, 586), (935, 584), (960, 586), (1000, 592), (1050, 600.5),
        (1100, 608), (1120, 610), (1132, 608), (1139, 602), (1146, 592), (1160, 568), (1180, 538), (1200, 511), (1230, 480),
        (1260, 459), (1300, 441), (1350, 425), (1400, 417), (1450, 415.5), (1550, 417), (1700, 419), (1850, 413), (1950, 411),
        (2000, 406), (2050, 399), (2100, 392), (2200, 375), (2300, 359), (2360, 348), (2400, 343), (2450, 341), (2600, 340),
        (2800, 338), (3100, 336), (3300, 332), (3500, 328.5), (3530, 326), (3548, 318), (3560, 315)]
# the widest line is measured from here, so that it runs straight on past the step at the receiver's front
LINE = TOP[:19] + [(2050, 222), (2420, 187), (3560, 188.5)]
# column, half width in mm, how far down the widest line is, squareness above and below it
SHAPE = [(80, 20.4, 0.60, 2.3, 2.5), (250, 20.2, 0.60, 2.2, 2.45), (600, 19.7, 0.58, 2.15, 2.4), (900, 19.2, 0.54, 2.1, 2.35),
         (1040, 18.9, 0.50, 2.1, 2.3), (1130, 18.7, 0.46, 2.1, 2.2), (1200, 19.6, 0.46, 2.1, 2.15), (1270, 21.2, 0.44, 2.2, 2.2),
         (1330, 22.8, 0.40, 2.6, 2.3), (1400, 24.0, 0.32, 5.0, 2.5), (1520, 25.0, 0.30, 8.0, 2.7), (2100, 25.0, 0.30, 8.0, 2.7),
         (2300, 24.3, 0.28, 8.0, 2.6), (2500, 23.5, 0.26, 8.0, 2.5), (3000, 22.8, 0.26, 8.0, 2.45), (3480, 21.9, 0.26, 8.0, 2.45),
         (3535, 21.2, 0.26, 8.0, 2.5), (3560, 20.2, 0.26, 8.0, 2.5)]
RINGS = (330, 430, 560, 700, 800, 850, 880, 910, 935, 960, 985, 1012, 1036, 1060, 1085, 1105, 1122, 1133, 1140, 1147, 1160,
         1180, 1200, 1230, 1260, 1300, 1325, 1342, 1360, 1395, 1440, 1550, 1700, 1850, 1950, 2000, 2050, 2100, 2200, 2243, 2246,
         2300, 2360, 2400, 2450, 2600, 2800, 3000, 3200, 3400, 3500, 3530, 3545, 3558)
SIDES = 36

# the wood ends on a curve hollowed to the shoulder: row, column
BUTT = [(300, 82), (345, 81), (400, 78), (480, 80), (560, 85), (660, 96), (760, 112), (800, 121), (838, 137), (850, 142)]
PLATE_BACK = [(300, 48), (340, 48), (425, 50), (500, 52), (600, 58), (700, 68), (780, 85), (830, 106), (842, 127), (850, 134)]
REST_BACK = [(420, 40), (432, 33), (450, 30), (500, 31), (600, 38), (700, 50), (780, 72), (825, 100), (838, 122), (850, 130)]
PLATE_TOP, REST_TOP, CROWN = 341.0, 426.0, 0.08
HINGE = P(44, 437)
STEP = (224.0, 343.5)  # where the wood is let down for the plate's tang

DISC, DISC_R = (1710, 318), mm(6.2)
GROOVES = (2541, 2737, 2932, 3130, 3330)
CLIP = (2262, 2298)
GUARD_TOP = [(2214, 90), (2300, 90.5), (3050, 92), (3330, 95.5), (3500, 101), (3550, 103.5), (3573, 106)]
GUARD_FOOT, LEDGE = 187.6, 137.0
GUARD_HALF, SHOULDER = 19.4, 164.0
SLOT = [(2190, 230, 0), (2190, 94, 0), (2227, 94, 0), (2236, 128, 6), (2262, 151.5, 5), (2782, 152.5, 3.5), (2801, 188, 3),
        (2794, 200, 2), (2765, 210.5, 3), (2258, 209, 0), (2258, 224, 3), (2246, 239, 3), (2073, 239, 1), (2062, 222, 2),
        (2062, 216, 0), (2190, 216, 0)]


def _table(c):
    return [lerp_line([(s[0], s[k]) for s in SHAPE], c) for k in range(1, 5)]


def _middle(c, foot, at):
    t = lerp_line(LINE, c)
    return t + (foot - t) * at


def _point(c, a, top=None, grow=0.0):
    """The stock's surface at a column, `a` radians round from the left side: (x, row)."""
    half, at, over, under = _table(c)
    t, b = lerp_line(TOP, c) if top is None else top, lerp_line(FOOT, c)
    middle = _middle(c, b, at)
    co, si = math.cos(a), math.sin(a)
    n, reach = (over, middle - t) if si > 0 else (under, b - middle)
    x = math.copysign(abs(co) ** (2 / n), co) * (half + grow)
    return x, middle - math.copysign(abs(si) ** (2 / n), si) * (reach + grow / frame.FRAME.mm_per_px)


def half(c, r):
    """Half width in mm at a column and row."""
    wide, at, over, under = _table(c)
    t, b = lerp_line(TOP, c), lerp_line(FOOT, c)
    middle = _middle(c, b, at)
    v, n = ((middle - r) / (middle - t), over) if r < middle else ((r - middle) / (b - middle), under)
    return wide * max(0.0, 1 - min(1.0, v) ** n) ** (1 / n)


def _angles(count=SIDES):
    # half a step round, so that no point falls on the middle plane and a flat top keeps its corners
    return [2 * math.pi * (i + 0.5) / count for i in range(count)]


def _ring(c):
    return [(mm(x), Y(c), Z(r)) for x, r in (_point(c, a) for a in _angles())]


def _end_ring(line, k=0.0, beyond=250.0, top=None, grow=0.0, flat=0.0):
    """A ring whose points lie on a curved end: k = 0 on `line` (row, column), 1 at `beyond`.
    Above the row `flat` the section is pressed down to a slight crown: a dead flat top would put
    its points in one line, and the strip that closes the end there would have no area."""
    ring = []
    for a in _angles():
        c = 100.0
        for _ in range(4):
            x, r = _point(max(c, 82.0), a, top, grow)
            r = max(r, flat - (flat - r) * CROWN)
            c = lerp_line(line, r) * (1 - k) + beyond * k
        ring.append((mm(x), Y(c), Z(r)))
    return ring


def _capped(bm, rings):
    """A loft whose curved ends are closed straight across the gun."""
    vs = mesh.loft(bm, rings, cap=False)
    n = SIDES
    for ring in (vs[0], vs[-1]):
        # angles i and n / 2 - 1 - i stand opposite each other
        order = [(ring[(n // 4 - 1 - i) % n], ring[(n // 4 + i) % n]) for i in range(n // 2)]
        for (a, b), (c, d) in zip(order, order[1:]):
            mesh._face(bm, (a, b, d, c))


def _stock(bm):
    rings = [_end_ring(BUTT), _end_ring(BUTT, 0.35), _end_ring(BUTT, 0.7), _end_ring(BUTT, 1.0)] + [_ring(c) for c in RINGS]
    _capped(bm, rings)


def _stock_cuts(bm):
    c, r = STEP
    mesh.prism(bm, [P(20, r), P(c - 14, r), P(c - 6, r - 14), P(c, 280), P(20, 280)], -mm(40), mm(40))
    # the receiver's seat, and on the right the wood is lower under the heel
    mesh.box(bm, (-RIGHT - mm(0.3), Y(2262), Z(300)), (LEFT + mm(0.3), Y(1366), Z(180)))
    side_slab(bm, -1, pts([(1360, 180, 0), (1360, 232, 3), (1368, 241.5, 2.5), (1478, 241.5, 0), (1478, 180, 0)]), mm(8), mm(40))
    side_slab(bm, -1, pts([(1474, 180, 0), (1474, 262, 3), (1486, 279, 3.5), (1522, 279, 3.5), (1540, 262, 4), (1547, 222, 0),
                           (1547, 180, 0)]), mm(14), mm(40))
    # room for the operating rod: outside the fore-end, and behind that in a groove for its lug
    side_slab(bm, -1, pts(SLOT), mm(10.5), mm(40))
    mesh.box(bm, (-mm(22.2), Y(2080), Z(240)), (-RIGHT + mm(0.5), Y(1772), Z(200)))
    side_slab(bm, 1, pts([(1752, 200, 0), (1757, 240, 4), (1772, 268, 4), (1862, 268, 4), (1876, 240, 4), (1880, 200, 0)]),
              mm(16), mm(21.6), segs=3)
    side_slab(bm, 1, pts([(1764, 200, 0), (1768, 236, 4), (1780, 256, 4), (1854, 256, 4), (1866, 236, 4), (1870, 200, 0)]),
              mm(20), mm(40), segs=3)
    from . import magazine
    magazine.well(bm)
    for side in (1, -1):
        y, z = P(*DISC)
        x = half(*DISC)
        mesh.cylinder(bm, (side * mm(x - 3), y, z), (side * mm(x + 4), y, z), DISC_R + mm(0.25), 24)


def _discs(bm):
    """The ends of the stock's steel liner, each with two holes for a spanner."""
    y, z = P(*DISC)
    x = half(*DISC)
    for side in (1, -1):
        mesh.lathe(bm, [(-mm(2.5), DISC_R), (-mm(1.1), DISC_R), (-mm(0.7), DISC_R - mm(0.4))], (side * mm(x), y, z), (side, 0, 0), 24)


def _disc_holes(bm):
    x = half(*DISC)
    for side in (1, -1):
        for c, r in ((1700, 304.5), (1720, 331.5)):
            y, z = P(c, r)
            mesh.cylinder(bm, (side * mm(x - 1.7), y, z), (side * mm(x + 2), y, z), mm(1.15), 10)


def _shifted(line, by):
    return [(r, c + by) for r, c in line]


def _tang_ring(c, top, grow, foot=346.0, count=14):
    """The top of the stock's own section, closed flat underneath."""
    ring = []
    for k in range(count + 1):
        a = math.pi * k / count
        x, r = _point(max(c, 82.0), a, top, grow)
        ring.append((x, min(r, foot)))
    flat = max(abs(x) for x, r in ring if r < foot)
    return [(mm(max(-flat - 0.6, min(flat + 0.6, x))), Y(c), Z(r)) for x, r in ring]


def _plate(bm):
    """The steel butt plate; its tang lies in a step in the comb and carries the hinge pin."""
    _capped(bm, [_end_ring(BUTT, grow=0.1, flat=PLATE_TOP + 0.5), _end_ring(_shifted(PLATE_BACK, 8), grow=0.2, flat=PLATE_TOP),
                 _end_ring(_shifted(PLATE_BACK, 2.5), grow=-0.5, flat=PLATE_TOP + 2), _end_ring(PLATE_BACK, grow=-2.0, flat=PLATE_TOP + 8)])
    mesh.loft(bm, [_tang_ring(c, top, grow) for c, top, grow in
                   ((72, 326, -1.2), (75, 322, 0.4), (86, 319.5, 1.1), (112, 318.5, 1.3), (212, 316, 1.3), (219, 316.5, 0.6), (221, 319, -0.8))])
    y, z = P(185, 330.5)
    mesh.lathe(bm, [(-mm(9.9), mm(1.9)), (-mm(9.5), mm(2.4)), (mm(9.5), mm(2.4)), (mm(9.9), mm(1.9))], (0, y, z), (1, 0, 0), 14)


def _rest(bm):
    """The shoulder rest folds up about a pin across its top."""
    _capped(bm, [_end_ring(_shifted(PLATE_BACK, -2.2), top=REST_TOP, grow=-3.0),
                 _end_ring(_shifted(REST_BACK, 6.5), top=REST_TOP, grow=-1.6),
                 _end_ring(_shifted(REST_BACK, 2.2), top=REST_TOP, grow=-2.0), _end_ring(REST_BACK, top=REST_TOP, grow=-3.4)])
    mesh.cylinder(bm, (-mm(8.5), *HINGE), (mm(8.5), *HINGE), mm(2.3), 12)


def _tube(bm, path, r, segs=8, closed=True):
    path = [Vector(p) for p in path]
    n, rings, u = len(path), [], None
    for i, p in enumerate(path):
        a, b = path[i - 1] if closed or i else path[0], path[(i + 1) % n] if closed or i < n - 1 else path[-1]
        t = (b - a).normalized()
        if u is None:
            u = t.cross(Vector((0.31, 0.2, 0.9))).normalized()
        u = (u - t * u.dot(t)).normalized()
        v = t.cross(u)
        rings.append([bm.verts.new(p + (u * math.cos(2 * math.pi * k / segs) + v * math.sin(2 * math.pi * k / segs)) * r)
                      for k in range(segs)])
    pairs = list(zip(rings, rings[1:]))
    if closed:
        # the frame may come round turned: join each point to the nearest
        turn = min(range(segs), key=lambda k: (rings[0][k].co - rings[-1][0].co).length)
        pairs.append((rings[-1], rings[0][turn:] + rings[0][:turn]))
    for r0, r1 in pairs:
        for i in range(segs):
            j = (i + 1) % segs
            mesh._face(bm, (r0[i], r0[j], r1[j], r1[i]))
    if not closed:
        mesh._face(bm, rings[0][::-1])
        mesh._face(bm, rings[-1])


def _swivels(bm):
    loop = mesh.fillet(pts([(407, 788, 3.5), (459, 810, 4), (524, 778, 4), (502, 756, 3.5), (424, 757, 3)]), 0.0, 4)
    _tube(bm, [(0.0, y, z) for y, z in loop], mm(2.0))
    mesh.slab(bm, pts([(396, 790, 0.5), (396, 760, 0), (446, 742, 0), (446, 764, 0.5)]), -mm(6), mm(6), mm(0.8), steps=1)
    # the front loop lies folded back along the fore-end
    a, b, w = P(3202, 337), P(3126, 346), mm(15.5)
    side = [(w, *a), (w, *(Vector(a).lerp(Vector(b), 0.8))), (w - mm(3), *b), (-w + mm(3), *b),
            (-w, *(Vector(a).lerp(Vector(b), 0.8))), (-w, *a)]
    _tube(bm, side, mm(1.9))
    mesh.cylinder(bm, (-mm(7.8), *a), (mm(7.8), *a), mm(3.7), 12)
    mesh.slab(bm, pts([(3150, 325, 0), (3150, 339.8, 0.6), (3352, 335.4, 0.8), (3352, 325, 0)]), -mm(6.5), mm(6.5), mm(0.8), steps=1)
    for c, r in ((3238, 337.8), (3316, 336.2)):
        mesh.lathe(bm, [(-mm(1.0), mm(3.4)), (mm(0.1), mm(3.4)), (mm(0.7), mm(2.0)), (mm(0.95), 0.0)], (0, *P(c, r)), (0, 0, -1), 14)


def _guard_ring(c, raised, grow=0.0, foot=GUARD_FOOT, count=10):
    top = lerp_line(GUARD_TOP, c)
    middle, ring = Z(SHOULDER), [(mm(GUARD_HALF) + grow, Y(c), Z(foot))]
    reach = Z(top) - middle
    ledge = math.asin(min(1.0, (Z(LEDGE) - middle) / reach))
    angles = [0.0, ledge - 0.02, ledge + 0.03] + [ledge + 0.03 + (math.pi / 2 - ledge - 0.03) * k / (count - 3) for k in range(1, count - 2)]
    for i, a in enumerate(angles):
        d = -mm(0.8) * (0 if i >= 2 and raised else 1) - (mm(1.3) if not raised and i >= 2 else 0.0) * smooth((a - ledge) / 0.6)
        n = 2 / 2.3
        ring.append((math.cos(a) ** n * (mm(GUARD_HALF) + d * 0.6 + grow) if a < math.pi / 2 - 1e-6 else 0.0, Y(c),
                     middle + math.sin(a) ** n * (reach + d + grow)))
    return ring + [(-x, y, z) for x, y, z in reversed(ring[:-1])]


def _guard(bm):
    c0, c1 = CLIP
    rings = [_guard_ring(2214, True, -mm(0.6)), _guard_ring(2217, True), _guard_ring(c0 - 8, True), _guard_ring(c0 - 3, True, -mm(1.45)),
             _guard_ring(c1 + 3, True, -mm(1.45)), _guard_ring(c1 + 9, True)]
    for g in GROOVES:
        rings += [_guard_ring(g - 17, True), _guard_ring(g - 6, False), _guard_ring(g + 6, False), _guard_ring(g + 17, True)]
    rings += [_guard_ring(3478, True), _guard_ring(3496, True, -mm(0.4)), _guard_ring(3550, True, -mm(0.4)), _guard_ring(3571, True, -mm(0.7)),
              _guard_ring(3573, True, -mm(1.3))]
    mesh.loft(bm, rings)


def _guard_cuts(bm):
    side_slab(bm, -1, pts(SLOT), mm(9.0), mm(40))


def _clip(bm):
    """The steel band that holds the handguard to the barrel."""
    c0, c1 = CLIP
    mesh.loft(bm, [_guard_ring(c, True, g, foot=164.5) for c, g in ((c0, -mm(0.7)), (c0 + 2, -mm(0.25)), (c1 - 2, -mm(0.25)), (c1, -mm(0.7)))])


def _clip_cuts(bm):
    side_slab(bm, -1, pts([(2200, 200, 0), (2200, 145.5, 0), (2320, 145.5, 0), (2320, 200, 0)]), mm(10.3), mm(40))


def build():
    steel = shading.PHOSPHATE
    made("Stock", _stock, shading.WOOD, 0.3, angle=179, sharp=48, segments=1, cut=_stock_cuts)
    made("StockLiner", _discs, steel, 0.2, angle=179, sharp=35, segments=1, cut=_disc_holes)
    plate = crease(made("ButtPlate", _plate, steel, 0.2, angle=179, segments=1), 48)
    crease(made("ShoulderRest", _rest, shading.STEEL, 0.2, (0.0, *HINGE), 179, segments=1, parent=plate), 48)
    crease(made("SlingSwivels", _swivels, shading.STEEL, 0.2, angle=179, segments=1), 45)
    made("Handguard", _guard, shading.FIBREGLASS, 0.3, angle=179, sharp=44, segments=1, cut=_guard_cuts)
    made("HandguardClip", _clip, steel, 0.2, angle=179, sharp=40, segments=1, cut=_clip_cuts)
