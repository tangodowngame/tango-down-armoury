"""The laminated wood: a slotted handguard in two halves and the thumbhole stock with its cheek
piece."""
from mathutils import Vector

from weapon_kit import mesh
from weapon_kit.shapes import (Contour, across, board, crease, inside, lerp_line, oval,
                               shell, side_slab, smooth)

from . import frame, shading
from .frame import GUARD, P, STOCK, Y, Z, made, mm, pts

# handguard: column, top row, bottom row, half width in mm
HAND = [(909.5, 121.4, 217.2, 24.2), (945, 116.6, 215.4, 24.0),
        (965, 115.1, 212.8, 23.7), (990, 114.4, 209.0, 23.3), (1015, 114.2, 205.8, 22.9),
        (1045, 114.2, 202.8, 22.6), (1075, 114.4, 200.8, 22.4), (1120, 114.8, 200.0, 22.3),
        (1230, 115.4, 199.7, 22.2), (1338.5, 114.6, 200.4, 22.2)]
WALL = mm(5.6)
UPPER, LOWER = (145.4, 155.6), (168.4, 178.4)
UPPER_SLOTS = ((1102.4, 1142.8), (1190, 1231), (1277.8, 1319))
LOWER_SLOTS = ((1059.4, 1100.6), (1145.8, 1186.8), (1232.4, 1273.6))
ROUND = 2.7
REAR_BAND, CAP = (887.2, 909.8), (1338.0, 1356.5)

# the stock's outline and its two holes: column, row, corner radius, edge radius, both in mm
OUTER = [(8.0, 173.0, 6, 5.0), (30, 173, 0, 9.0), (330, 173, 0, 9.5), (386, 173.4, 0, 5),
         (407.8, 173.6, 0.8, 0.4), (407.8, 196.6, 2.4, 0.5), (412, 200.4, 2.6, 0.5), (470, 203.6, 3, 0.5),
         (500.4, 207.8, 1.6, 0.5), (504.0, 230.8, 0, 0.5), (502.4, 240, 3, 1.2), (499.5, 260, 6, 3),
         (493.5, 271.2, 6.5, 4), (479.5, 273.2, 10, 6), (467.5, 284, 9, 7), (459, 308, 30, 7), (452, 342, 0, 6.5),
         (445.4, 363.4, 6.5, 4.2), (392, 357, 6, 4.6), (357.5, 341, 5, 4.4), (354, 331, 5, 4.6),
         (342, 325.6, 8, 5.2), (320, 321.4, 14, 5.5), (250, 331, 0, 6), (40, 358.6, 0, 7), (14.2, 361.0, 6, 5.0)]
THUMB = [(213.8, 216, 1.5, 4.5), (238, 215.4, 2, 3.5), (244, 218.8, 4.5, 3), (253, 218.8, 5, 3),
         (264, 211, 7, 4), (279, 207.4, 8, 5), (364, 206, 9, 5.5), (384, 216, 10, 6), (397.6, 240, 11, 6),
         (386, 270, 20, 6), (374, 290, 12, 6), (354, 296.4, 14, 5.5), (290, 301.6, 0, 5.5), (228, 306.8, 7, 5),
         (213.8, 296, 6, 4.5)]
SLING = [(59, 207.4, 11, 5), (127.7, 207.4, 11, 5), (127.7, 277.5, 12, 5), (65, 281, 11, 5), (59, 262, 11, 5)]
BASE_HALF = [(10, 18.6), (130, 17.6), (330, 16.8), (505, 16.5)]
SLIM = 13.4
RIDGE = ((393.0, 221.0), (500.0, 244.0))
# the hollow in the right side between the two holes
POCKET = [(70, 214), (225, 214), (225, 309), (150, 319), (125, 320.5), (112, 314), (103, 302), (95, 283),
          (70, 283)]
POCKET_DEPTH, POCKET_EASE = 8.0, 14.0
SLING_BAR = 91.0

PLATE = [(2.5, 172.2, 4), (12.6, 172.0, 0.6), (18.6, 361.8, 0.6), (9.6, 361.4, 4), (9.0, 300, 60), (6.0, 230, 60)]

# the cheek piece, in mm from the stock's top edge: the wooden saddle, then the pad that rolls over
# its left side
SADDLE = [(-20.2, -6.8), (-20.6, -5.6), (-20.6, 4.6), (-19.4, 5.8), (18.0, 5.8), (18.9, 4.8), (18.9, -6.5),
          (12, -6.5), (0, -5.0), (-12, -6.8)]
PAD = [(-18.8, 5.0), (-21.2, 7.2), (-21.9, 11.5), (-21.2, 16.6), (-18.4, 20.6), (-13.5, 23.2), (-6.0, 24.4),
       (3.0, 24.2), (12.0, 22.4), (19.4, 18.4), (24.6, 12.0), (27.0, 4.0), (27.2, -3.8), (25.4, -8.6),
       (22.2, -9.8), (19.9, -8.2), (19.2, -3.0), (18.6, 3.0), (15.0, 5.2), (0.0, 5.4)]
PAD_ENDS = (131.5, 326.0)
SADDLE_ENDS = (129.5, 314.0)


def _hand_ring(c, top, foot, half, grow):
    return oval(Y(c), mm(half) + grow, Z(foot) - grow, Z(top) + grow, 2.75, 36)


def _handguard(bm):
    shell(bm, [_hand_ring(*s, 0.0) for s in HAND], [_hand_ring(*HAND[i], -WALL) for i in (0, 4, -1)])


def _handguard_cuts(bm):
    for rows, slots in ((UPPER, UPPER_SLOTS), (LOWER, LOWER_SLOTS)):
        for c0, c1 in slots:
            hole = pts([(c0, rows[0], ROUND), (c1, rows[0], ROUND), (c1, rows[1], ROUND), (c0, rows[1], ROUND)])
            for side in (1, -1):
                side_slab(bm, side, hole, mm(9), mm(40), segs=3)
    # the join between the halves
    for z0, z1 in ((112.0, 117.2), (196.6, 222.0)):
        tops = [(Y(c), Z(t if z0 < 150 else b)) for c, t, b, _ in HAND]
        s = -1 if z0 < 150 else 1
        line = [(y, z + s * mm(1.1)) for y, z in tops]
        mesh.prism(bm, line + [(y, z - s * mm(6)) for y, z in reversed(tops)], -mm(0.45), mm(0.45))


def _band(bm):
    """The steel shoe at the handguard's rear."""
    top, foot, half = HAND[0][1:]
    rings = [oval(Y(c), mm(half) + g, Z(foot) - g, Z(top) + g, n, 36)
             for c, g, n in ((REAR_BAND[0], -mm(0.4), 3.0), (REAR_BAND[0] + 1.2, mm(0.5), 2.9),
                             (REAR_BAND[1] - 1.2, mm(0.6), 2.75), (REAR_BAND[1], -mm(0.1), 2.75))]
    mesh.loft(bm, rings)


def _cap(bm):
    top, foot, half = HAND[-1][1:]
    rings = [oval(Y(c), mm(half) + mm(g), Z(foot) - mm(g), Z(top) + mm(g), 2.75, 36)
             for c, g in ((CAP[0], -0.2), (CAP[0] + 1, 0.5), (1342.6, 0.5), (1344.2, -0.7),
                          (1347.6, 0.1), (1354.6, -0.6), (CAP[1], -2.8))]
    mesh.loft(bm, rings)


def _pixels(y, z):
    f = frame.FRAME
    return f.grip_col - y / f.px(1), f.grip_row - z / f.px(1)


def _half(side, y, z):
    c, r = _pixels(y, z)
    half = lerp_line(BASE_HALF, c)
    (c0, r0), (c1, r1) = RIDGE
    under = r - (r0 + (r1 - r0) * (c - c0) / (c1 - c0))
    grip = smooth(under / 13.0) * smooth((c - 366) / 14.0)
    arm = smooth((c - 214) / 120.0) * smooth((r - 262) / 18.0)
    foot = 0.8 * smooth((r - 320) / 40.0) * smooth((c - 350) / 20)
    half += (SLIM + foot - half) * max(grip, arm)
    if side < 0:
        half -= POCKET_DEPTH * _pocket(c, r)
    return mm(half)


def _pocket(c, r):
    if not inside(POCKET, (c, r)):
        return 0.0
    rim = [POCKET[0], POCKET[1]], POCKET[2:9]
    far = min(_to_line(line, (c, r)) for line in rim)
    t = min(1.0, far / (POCKET_EASE if r > 240 else 6.0))
    return 0.6 * t + 0.4 * smooth(t)


def _to_line(line, p):
    p, best = Vector(p), 1e9
    for a, b in zip(line, line[1:]):
        a, d = Vector(a), Vector(b) - Vector(a)
        t = max(0.0, min(1.0, (p - a).dot(d) / d.length_squared))
        best = min(best, (p - a - d * t).length)
    return best


def _edge(side, y, z, r):
    """Where the hollow meets a hole its edge is crisper than elsewhere."""
    c, row = _pixels(y, z)
    return r + (min(r, mm(2.0)) - r) * _pocket(c, row) if side < 0 else r


def _contour(points, into, segs=4):
    return Contour([(*P(c, r), mm(k), mm(e)) for c, r, k, e in points], into, segs)


def _beside(line, offsets, spacing, towards):
    """Points in rows beside a line of (col, row) points, on the side `towards` lies."""
    out = []
    for i, a in enumerate(mesh.resample(line, max(2, round(_length(line) / spacing)))):
        near = mesh.resample(line, 200)
        k = min(range(200), key=lambda j: (Vector(near[j]) - Vector(a)).length)
        d = Vector(near[min(k + 4, 199)]) - Vector(near[max(k - 4, 0)])
        n = Vector((-d.y, d.x)).normalized()
        if n.dot(Vector(towards) - Vector(a)) < 0:
            n = -n
        out += [tuple(Vector(a) + n * o) for o in offsets]
    return out


def _length(line):
    return sum((Vector(b) - Vector(a)).length for a, b in zip(line, line[1:]))


def _grid():
    """Points for the sides to bend at: rows of them where the thickness changes, few elsewhere."""
    points = _beside(POCKET[2:9], (0.0, 4.5, 9.5, POCKET_EASE), 10, (170, 255))
    points += _beside([(128, 214), (214, 214)], (0.0, 6.0), 12, (170, 255))
    points += _beside(RIDGE, (0.0, 4.5, 9.0, 13.0), 13, (430, 300))
    points += [(c, r) for c in range(24, 506, 24) for r in range(184, 362, 22)]
    kept = []
    for p in points:
        if all((Vector(p) - Vector(q)).length > 3.4 for q in kept):
            kept.append(p)
    return [P(*p) for p in kept]


def _stock(bm):
    outer = _contour(OUTER, mm(0.1))
    holes = [_contour(h, -mm(0.1), 6) for h in (THUMB, SLING)]
    board(bm, outer, holes, _half, _edge, _grid())


def _stock_screw(bm):
    y, z = P(*STOCK([(1205, 307)])[0])
    for side in (1, -1):
        across(bm, (y, z), mm(2.7), side * mm(14), side * mm(17.9), 14, mm(0.5))


def _butt_plate(bm):
    mesh.slab(bm, pts(PLATE), -mm(19.4), mm(19.4), mm(4.5), steps=2, segs=3)


def _sling_bar(bm):
    y = Y(SLING_BAR)
    mesh.cylinder(bm, (0, y, Z(284)), (0, y, Z(204)), mm(3.2), 14)


def _along(bm, section, ends, puff):
    """A section drawn along the comb, its ends drawn in by `puff` mm and leaning with the pad."""
    c0, c1 = ends
    top = Z(173)
    cx = sum(p[0] for p in section) / len(section)
    cz = sum(p[1] for p in section) / len(section)
    rings = []
    for along, k in ((0.0, 1.0), (0.12, 0.62), (0.4, 0.25), (1.0, 0.0), (-1.0, 0.0), (-0.4, 0.25), (-0.12, 0.62),
                     (0.0, 1.0)):
        end = c0 if len(rings) < 4 else c1
        ring = []
        for x, z in section:
            d = Vector((x - cx, z - cz))
            p = d * (1 - k * puff / max(d.length, puff * 1.2))
            lean = 0.0 if end == c0 else -(z - cz) * 0.28
            ring.append((mm(cx + p.x), Y(end) - mm(along * puff * 1.6 + lean), top + mm(cz + p.y)))
        rings.append(ring)
    mesh.loft(bm, rings)


def _saddle(bm):
    _along(bm, SADDLE, SADDLE_ENDS, 1.2)


def _pad(bm):
    _along(bm, PAD, PAD_ENDS, 4.0)


def _clamp(bm):
    """The strap round the comb and the catch that tightens it."""
    top = Z(173)
    for side, out in ((-1, 20.6), (1, 18.9)):
        strap = pts([(203.5, 165.5 if side < 0 else 178, 1), (239, 165.5 if side < 0 else 178, 1),
                     (238, 196, 1), (235, 210, 1), (207, 210, 1), (203, 196, 1)])
        side_slab(bm, side, strap, mm(out - 1.6), mm(out + 1.3), mm(0.4))
    mesh.box(bm, (-mm(20), Y(235), Z(212.6)), (mm(18.5), Y(207), Z(208.6)))
    y0, y1 = Y(235.6), Y(216)
    mesh.cylinder(bm, (-mm(22.2), y0, Z(194.5)), (-mm(22.2), y1, Z(194.5)), mm(1.9), 12)
    catch = pts([(214, 197, 1), (229, 197, 1), (241, 206, 2), (241, 217.5, 1.5), (219, 219.5, 1.5), (214, 211, 1)])
    side_slab(bm, -1, catch, mm(14.5), mm(23.4), mm(0.6))


def build():
    made("Handguard", _handguard, shading.WOOD, 0.5, angle=50, sharp=40, segments=1, cut=_handguard_cuts)
    crease(made("HandguardShoe", _band, shading.STEEL, 0.2, angle=179, segments=1), 25)
    crease(made("HandguardCap", _cap, shading.STEEL, 0.2, angle=179, segments=1), 25)
    crease(made("Stock", _stock, shading.WOOD, 0.2, angle=179, segments=1), 40)
    made("StockScrew", _stock_screw, shading.STEEL, 0.2, segments=1)
    crease(made("ButtPlate", _butt_plate, shading.RUBBER, 0.3, angle=179, segments=1), 50)
    crease(made("SlingBar", _sling_bar, shading.STEEL, 0.2, angle=179, segments=1))
    crease(made("CheekSaddle", _saddle, shading.WOOD, 0.2, angle=179, segments=1), 50)
    crease(made("CheekPad", _pad, shading.LEATHER, 0.2, angle=179, segments=1), 80)
    made("CheekClamp", _clamp, shading.STEEL, 0.25, angle=50, segments=1)
