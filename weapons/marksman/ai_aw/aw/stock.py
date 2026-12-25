"""The thumbhole stock, moulded in two halves and bolted through, with its butt pad and cheek piece."""
import math

from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

from weapon_kit import mesh, shapes
from weapon_kit.shapes import Contour, crease, inside, lerp_line, side_slab, smooth, turned

from . import frame, shading
from .frame import BORE_Z, P, Y, Z, made, mm, pixels, pts

# column, row, corner radius, edge radius (both mm)
OUTER = [(98, 165, 1.6, 1.5), (252, 165, 6, 5), (262, 166.5, 6, 6), (429, 166.5, 2, 4), (443, 160, 3, 2.2),
         (508.5, 160, 1.5, 1.8), (511.5, 154.5, 2.2, 2), (533.5, 154.5, 2.2, 2), (537, 163, 3, 2.4), (543, 168.5, 3, 2.6),
         (660, 168.5, 2, 2.4), (664.5, 155, 2.6, 2.4), (980, 155, 4, 3.5),
         (990.5, 163, 6, 3), (990.5, 206, 3, 2.8), (986, 211.7, 2.6, 2.4), (729, 211.7, 10, 2.4),
         (700, 218.6, 20, 3), (676, 225, 20, 3), (650, 231.4, 30, 3), (622, 235.4, 30, 3),
         (588, 238, 1.2, 1.1), (541, 242.5, 1.2, 1.1), (515, 243.5, 6, 2.2), (502.5, 258.5, 9, 2.0),
         (490, 263, 9, 2.3), (452, 263, 14, 2.3), (429, 249.2, 9, 3), (420.5, 249.5, 5, 6), (413.5, 273, 25, 11),
         (409, 300, 25, 10), (407, 326.8, 8.5, 7), (360, 324.5, 20, 6), (334, 311.8, 18, 8),
         (296, 310, 24, 9), (262, 290, 30, 8), (237, 268.5, 14, 3.5), (164, 268.5, 6, 2.5), (146, 281, 9, 2.5),
         (119.5, 281, 3, 2.5), (119.5, 306.5, 2.7, 2.5), (98, 307.5, 1.6, 1.5)]
THUMB = [(305.4, 243, 14, 8), (309.5, 226, 13, 7), (327, 211.5, 26, 5.5), (354, 206.4, 26, 5),
         (377.5, 212, 12, 6), (383.2, 229, 14, 8), (374.5, 250, 24, 9.5), (351, 267.0, 24, 9.5),
         (329, 268.4, 22, 9.5), (311, 258, 14, 9)]
TRIGGER = [(434, 233, 10, 4), (440, 218.5, 9, 4), (453, 215.3, 8, 4), (490, 215.3, 8, 4), (502.5, 222, 9, 4),
           (505.5, 239, 9, 2.4), (499, 252.5, 8, 2.0), (487, 255.8, 7, 2.2), (456, 255.8, 9, 2.2), (440.5, 247, 9, 2.2)]

BODY = [(98, 20.5), (300, 20.0), (390, 19.2), (430, 22.5), (545, 22.8), (700, 24.0), (995, 24.0)]
# below this line the side falls away to the grip, the bar under the thumbhole and the trigger guard
CREASE = [(233, 270), (248, 268.3), (257, 264.5), (261, 257), (264, 246), (270, 233), (281, 219.5), (295, 210),
          (312, 204.8), (335, 203.6), (354, 204.4), (375, 205), (395, 205), (412, 206.5), (428, 208), (445, 206.5),
          (470, 206), (492, 207), (506, 211), (512, 220), (514, 232), (514.5, 246)]
FALL = [(233, 14), (250, 18), (262, 26), (300, 24), (325, 20), (375, 18), (395, 11), (430, 12), (515, 11)]
LOW = [(200, 14.0), (300, 14.5), (350, 15.5), (385, 17.2), (408, 16.6), (430, 13.4), (445, 12.0), (500, 12.0),
       (515, 13.0)]
TOE_STEP = 3.0

BOLTS = [(170, 187.5), (126, 254), (375, 187.5), (385.5, 294), (519.5, 197.5), (663, 200.5), (801, 193), (935, 193)]
CHEEK_SCREWS = [(186.7, 187.5), (244.5, 187.5)]
RECESS_R, RECESS = 6.3, 3.6
GROOVE = [(717.5, 166.3, 4.5), (960, 166.3, 0), (960, 178.6, 0), (717.5, 178.6, 4.5)]
POCKET = [(951, 167, 8), (988, 167, 8), (988, 195.5, 8), (951, 195.5, 8)]
REAR_POCKET = [(90, 170.5, 0), (134.5, 170.5, 10), (134.5, 208, 10), (90, 208, 0)]
POCKET_FLOOR, REAR_FLOOR = 15.2, 15.0
CHANNEL = mm(12.4)
WELL_COLS, WELL = (525.2, 624.2), mm(13.4)
WELL_TOP = 160.0
HUMP = [(539.5, 275, 0), (539.5, 243.4, 1), (545.5, 239.6, 5), (554, 226.2, 14), (575, 226.2, 12), (584, 236.4, 5),
        (589.5, 238.6, 1), (589.5, 275, 0)]
RAIL_SLOT = (738.0, 978.0, 5.6)

PAD_HALF = [(0, 5.0), (0.012, 9.5), (0.035, 13.5), (0.07, 17.0), (0.13, 20.2), (0.24, 21.6), (0.4, 21.6), (0.6, 20.6),
            (0.78, 18.6), (0.9, 15.8), (0.955, 12.8), (0.985, 9.0), (1.0, 5.0)]
PAD_REAR = [(151, 26), (156, 23.4), (163, 21.8), (175, 20.6), (190, 20.2), (212, 21.4), (232, 22.6), (255, 23.4),
            (278, 21.8), (295, 18.8), (306, 16.0), (316, 15.0), (321, 17.6)]
# column, top row, bottom row, half width
CHEEK = [(98.8, 158.5, 166.6, 14.5), (100.4, 153.6, 166.6, 17.2), (104.5, 149.2, 166.6, 18.8), (111, 145.8, 166.6, 19.7),
         (122, 143.6, 166.6, 20.0), (250, 143.6, 166.6, 20.0), (254, 143.6, 163.4, 20.0), (268, 143.9, 163.4, 19.8),
         (276.5, 146.6, 163.4, 19.2), (282.6, 151.6, 163.6, 18.0), (286.0, 157, 163.8, 16.2), (287.2, 160.4, 163.6, 13.5)]
CHEEK_RISE = mm(20)


def _line_distance(line, p):
    p, best = Vector(p), 1e9
    for a, b in zip(line, line[1:]):
        a, d = Vector(a), Vector(b) - Vector(a)
        t = max(0.0, min(1.0, (p - a).dot(d) / d.length_squared))
        best = min(best, (p - a - d * t).length)
    return best


_UNDER = CREASE + [(520, 400), (228, 400)]


def half(side, y, z):
    c, r = pixels(y, z)
    out = lerp_line(BODY, c)
    out -= TOE_STEP * smooth((r - 265.2) / 3.0) * (1.0 - smooth((c - 138) / 9.0))
    if inside(_UNDER, (c, r)):
        k = smooth(_line_distance(CREASE, (c, r)) / lerp_line(FALL, c))
        out += (lerp_line(LOW, c) - out) * k
    return mm(out)


def _lines():
    """Lines for the sides to bend along: beside the crease, and at the step above the toe."""
    n = 60
    line = mesh.resample(CREASE, n)
    into = []
    for i, a in enumerate(line):
        d = Vector(line[min(i + 2, n - 1)]) - Vector(line[max(i - 2, 0)])
        v = Vector((-d.y, d.x)).normalized()
        into.append(v if inside(_UNDER, tuple(Vector(a) + v * 0.5)) else -v)
    out = [[tuple(Vector(a) + v * lerp_line(FALL, a[0]) * k) for a, v in zip(line, into)] for k in (0.0, 0.3, 0.6, 1.0)]
    return out + [[(c, r) for c in range(101, 150, 6)] for r in (264.9, 266.7, 268.6)]


def _spots():
    """Points between the lines, few where the sides are flat."""
    return [(c, r) for c in range(110, 520, 22) for r in range(172, 326, 18)] + \
        [(c, r) for c in range(530, 990, 46) for r in range(176, 240, 24)]


def _fill(bm, loops, verts, lift):
    """Closes a side between its rounded edges, bent along `_lines`."""
    points = [p for loop in loops for p in loop]
    owned = [v for loop in verts for v in loop]
    edges = []
    for loop in loops:
        n = len(edges)
        edges += [(n + i, n + (i + 1) % len(loop)) for i in range(len(loop))]
    fixed = len(points)

    def clear(p, gap):
        return inside(loops[0], p) and not any(inside(h, p) for h in loops[1:]) and \
            min(shapes.edge_distance(q, p) for q in loops) > gap

    def far(p, gap):
        return all((Vector(p) - Vector(q)).length > gap for q in points[fixed:])
    for line in _lines():
        last = None
        for p in (P(*q) for q in line):
            if not clear(p, mm(1.1)) or not far(p, mm(1.3)):
                last = None
                continue
            points.append(p)
            if last is not None and clear(tuple((Vector(p) + Vector(points[last])) / 2), mm(0.5)):
                edges.append((last, len(points) - 1))
            last = len(points) - 1
    points += [p for p in (P(*q) for q in _spots()) if clear(p, mm(3)) and far(p, mm(5))]
    owned += [bm.verts.new(lift(p)) for p in points[fixed:]]
    k = 1000.0
    co, _, faces, source, _, _ = delaunay_2d_cdt([Vector(p) * k for p in points], edges, [], 0, 1e-6)
    for f in faces:
        c = sum((co[i] for i in f), Vector((0, 0))) / len(f) / k
        if inside(loops[0], c) and not any(inside(h, c) for h in loops[1:]):
            mesh._face(bm, [owned[source[i][0]] for i in f])


def _contour(points, into, segs):
    return Contour([(*P(c, r), mm(k), mm(e)) for c, r, k, e in points], into, segs)


def _moulding(bm, contours, steps=3):
    """Both halves, their edges rounded, with the join between them as a fine groove."""
    walls = {}
    for side in (1, -1):
        rows, loops = [], []
        for c in contours:
            rings = []
            for k in range(steps + 1):
                a = math.pi / 2 * k / steps
                line = c.ring([r * (1 - math.cos(a)) for r in c.edge])
                rings.append([bm.verts.new((side * (half(side, *p) - r * (1 - math.sin(a))), *q))
                              for p, q, r in zip(c.at, line, c.edge)])
            for a, b in zip(rings, rings[1:]):
                _bridge(bm, a, b)
            rows.append(rings)
            loops.append([(v.co.y, v.co.z) for v in rings[-1]])
        walls[side] = [r[0] for r in rows]
        _fill(bm, loops, [r[-1] for r in rows], lambda p: (side * half(side, *p), *p))
    for i, c in enumerate(contours):
        lips = {s: [bm.verts.new((s * mm(0.45), *p)) for p in c.at] for s in (1, -1)}
        deep = [bm.verts.new((0.0, *p)) for p in c.ring([mm(0.8)] * len(c.at))]
        for s in (1, -1):
            _bridge(bm, walls[s][i], lips[s])
            _bridge(bm, lips[s], deep)


def _bridge(bm, a, b):
    for i in range(len(a)):
        j = (i + 1) % len(a)
        mesh._face(bm, (a[i], a[j], b[j], b[i]))


def _stock(bm):
    _moulding(bm, [_contour(OUTER, mm(0.1), 5), _contour(THUMB, -mm(0.1), 9), _contour(TRIGGER, -mm(0.1), 7)])


def _stock_cuts(bm):
    turned(bm, [(Y(1000), CHANNEL), (Y(700), CHANNEL)], BORE_Z, 24)
    mesh.box(bm, (-CHANNEL, Y(1000), BORE_Z), (CHANNEL, Y(700), Z(140)))
    mesh.box(bm, (-WELL, Y(WELL_COLS[1]), Z(290)), (WELL, Y(WELL_COLS[0]), Z(WELL_TOP)))
    mesh.slab(bm, pts(HUMP), -mm(40), mm(40), 0.0, segs=8)
    c0, c1, w = RAIL_SLOT
    mesh.box(bm, (-mm(w), Y(c1), Z(216)), (mm(w), Y(c0), Z(205.5)))
    # the bolt handle comes down through the right side
    side_slab(bm, -1, pts([(485.5, 140, 0), (485.5, 163, 0), (487.5, 172, 4), (493, 177, 4), (501, 177, 5), (509, 170, 5),
                           (511.5, 160, 0), (511.5, 140, 0)]), mm(5.2), mm(40))
    turned(bm, [(Y(545), mm(13.3)), (Y(432), mm(13.3))], BORE_Z, 24)  # room for the bolt inside the receiver
    _left_edge(bm)
    for side in (1, -1):
        for c, r in BOLTS + CHEEK_SCREWS:
            y, z = P(c, r)
            x = half(side, y, z)
            mesh.cylinder(bm, (side * (x - mm(RECESS)), y, z), (side * (x + mm(4)), y, z), mm(RECESS_R), 18)
        _hole(bm, side, GROOVE, 24.0 - 2.6, 24.0, 0.9)
        _hole(bm, side, POCKET, POCKET_FLOOR, 24.0, 1.4)
        _hole(bm, side, REAR_POCKET, REAR_FLOOR, 20.5, 1.4)


def _hole(bm, side, points, x_in, x_out, r):
    mesh.flared_cut(bm, pts(points), side * mm(x_in), side * mm(x_out), mm(r), past=mm(3), steps=2, segs=4)


def _left_edge(bm):
    """The left side has no shelf for the bolt: its top runs straight, with a rounded edge."""
    x, top, r = mm(22.7), Z(166.8), mm(3.0)
    arc = [(x - r + r * math.sin(a), top - r + r * math.cos(a)) for a in (math.pi / 2 * k / 3 for k in range(4))]
    section = [(-mm(2), top), *arc, (mm(40), top - r), (mm(40), top + mm(30)), (-mm(2), top + mm(30))]
    mesh.extrude_y(bm, section, Y(541), Y(430))


def _bolts(bm):
    """The bolts that hold the halves together, and the two that lock the cheek piece."""
    for side in (1, -1):
        for c, r in BOLTS:
            _socket(bm, side, c, r, ((-0.6, 5.7), (2.6, 5.5), (2.6, 2.5), (1.2, 2.3)))
        for c, r in CHEEK_SCREWS:
            _socket(bm, side, c, r, ((-0.6, 3.6), (2.2, 3.4), (2.2, 1.9), (1.0, 1.7)))
            y, z = P(c, r)
            x = half(side, y, z) - mm(RECESS)
            with mesh.material(1):
                mesh.lathe(bm, [(-mm(0.6), mm(4.0)), (-mm(0.6), mm(6.0)), (mm(2.9), mm(5.8)),
                                (mm(2.9), mm(4.0))], (side * x, y, z), (side, 0, 0), 16, closed=True)


def _socket(bm, side, c, r, profile):
    y, z = P(c, r)
    x = half(side, y, z) - mm(RECESS)
    mesh.lathe(bm, [(mm(t), mm(k)) for t, k in profile], (side * x, y, z), (side, 0, 0), 16)


def _pad_ring(front, inset):
    """`front` maps a row to its column; the ring runs down the right side and up the left."""
    ring = []
    for t, w in PAD_HALF:
        col0 = front(231)
        top, foot = 151.3, lerp_line([(15, 320.6), (19, 320.2), (28, 316), (40, 312.8), (52, 311.6), (98, 311.6)], col0)
        r = top + (foot - top) * t
        grow = inset * (1 - 2 * t) * 1.246
        ring.append((max(0.8, w - inset), front(r), r + grow))
    pts_ = [(-mm(w), Y(c), Z(r)) for w, c, r in ring]
    return pts_ + [(-x, y, z) for x, y, z in reversed(pts_)]


def _pad(bm):
    def flat(c):
        return lambda r: c

    def rear(add):
        return lambda r: lerp_line(PAD_REAR, r) + add
    rings = [_pad_ring(flat(97.6), 0.9), _pad_ring(flat(96.4), 0.0), _pad_ring(flat(47.0), 0.0), _pad_ring(flat(46.0), 1.0),
             _pad_ring(flat(45.0), 1.0), _pad_ring(flat(44.0), 0.0), _pad_ring(rear(6.5), 0.0), _pad_ring(rear(2.0), 0.9),
             _pad_ring(rear(0.0), 3.2)]
    vs = mesh.loft(bm, rings, cap=False)
    n = len(PAD_HALF)
    for ring in (vs[0], vs[-1]):
        for i in range(n - 1):
            mesh._face(bm, (ring[i], ring[i + 1], ring[2 * n - 2 - i], ring[2 * n - 1 - i]))


def _cheek(bm):
    rings = []
    for c, top, foot, w in CHEEK:
        high = (foot - top) * frame.FRAME.mm_per_px
        rings.append(mesh.rounded_rect(Y(c), mm(w), Z(foot), Z(top), mm(1.2), mm(min(11.5, high * 0.8)), corner=5))
    mesh.loft(bm, rings)
    with mesh.material(1):
        for c, _ in CHEEK_SCREWS:
            mesh.cylinder(bm, (0, Y(c), Z(200)), (0, Y(c), Z(160)), mm(4.5), 12)


def _slings(bm):
    """A steel bar across each front pocket and a push-button socket in each rear one."""
    for side in (1, -1):
        x = side * mm(20.4)
        mesh.cylinder(bm, (x, Y(949), Z(181)), (x, Y(989), Z(181)), mm(2.5), 12)
        plate = pts([(96, 175, 1), (113.5, 175, 5), (113.5, 199, 5), (96, 199, 1)])
        side_slab(bm, side, plate, mm(REAR_FLOOR - 1), mm(REAR_FLOOR + 3.6), mm(1.0), steps=2)


def _rail(bm):
    """The alloy rail let into the fore-end's underside, with the front sling stud."""
    c0, c1, w = RAIL_SLOT
    mesh.box(bm, (-mm(w - 0.5), Y(c1 - 0.6), Z(210.4)), (mm(w - 0.5), Y(c0 + 0.6), Z(204)))
    y, z = P(932, 218.3)
    mesh.box(bm, (-mm(3.4), y - mm(4.8), Z(213.0)), (mm(3.4), y + mm(4.8), Z(209)))
    mesh.lathe(bm, [(-mm(2.2), mm(2.6)), (-mm(2.2), mm(5.0)), (mm(2.2), mm(5.0)), (mm(2.2), mm(2.6))], (0, y, z), (1, 0, 0),
               16, closed=True)


def _rail_cuts(bm):
    c0, c1, w = RAIL_SLOT
    mesh.box(bm, (-mm(2.4), Y(922), Z(216)), (mm(2.4), Y(c0 + 8), Z(207.6)))


def _front_cap(bm):
    """Closes the socket the bipod fits into."""
    y0, y1 = Y(991.8), Y(988)
    ring = [mesh.rounded_rect(y, mm(12.5 - d), Z(207) + mm(d), Z(172) - mm(d), mm(4), mm(4), corner=3)
            for y, d in ((y1, 0.0), (y0 + mm(0.6), 0.0), (y0, 0.6))]
    mesh.loft(bm, ring)
    y, z = P(991.8, 189.5)
    mesh.lathe(bm, [(-mm(1), mm(8.2)), (mm(1.9), mm(8.2)), (mm(2.5), mm(7.6)), (mm(2.5), mm(2.4)), (mm(1.3), mm(2.2))],
               (0, y, z), (0, -1, 0), 20)


def build():
    olive, black, steel = shading.POLYMER, shading.STEEL, shading.BOLTS
    made("Stock", _stock, olive, 0.2, angle=179, sharp=74, segments=1, cut=_stock_cuts)
    crease(made("StockBolts", _bolts, [steel, black], 0.2, angle=179, segments=1), 35)
    crease(made("ButtPad", _pad, shading.RUBBER, 0.2, angle=179, segments=1), 50)
    crease(made("CheekPiece", _cheek, [shading.CHEEK, steel], 0.2, (0.0, *P(186.7, 165)), 179, segments=1), 50)
    crease(made("SlingMounts", _slings, black, 0.2, angle=179, segments=1), 45)
    made("ForeRail", _rail, black, 0.3, angle=60, segments=1, cut=_rail_cuts)
    crease(made("BipodSocketCap", _front_cap, black, 0.2, angle=179, segments=1), 35)
