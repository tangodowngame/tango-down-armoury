"""The moulded stock: one piece from the butt to the fore-end, rounded in section all along."""
import bisect
import math

from weapon_kit import mesh
from weapon_kit.shapes import lerp_line, side_slab, smooth, turned

from . import frame, shading
from .frame import BORE_Z, Y, Z, made, mm, pts

TOP = [(80, 153.6), (97, 153), (250, 151), (320, 152), (330, 152.8), (336, 153.8), (341, 155.6), (345, 158.4), (350, 163),
       (354, 166.4), (358, 168.4), (363, 169.4), (370, 169), (380, 166.8), (400, 161.2), (420, 155.4), (447, 147.6), (455, 144.9),
       (486, 132.2), (490, 131.2), (500, 131), (700, 131), (715, 129), (745, 126.2), (1160, 126.2)]
FOOT = [(80, 318), (110, 310.2), (150, 300), (200, 286.3), (250, 272.6), (300, 259.6), (308, 257.6), (313, 257.4), (315, 259.2),
        (318, 264.5), (321, 270), (325, 274.4), (330, 277.6), (340, 280.9), (350, 283.3), (360, 285), (370, 286.3), (380, 287.1),
        (384.5, 287.2), (386.2, 286.4), (387.2, 284), (388, 278), (389, 268), (390, 261.5), (392, 254.5), (394, 249.5),
        (397, 243.3), (400, 238.3), (405, 231.2), (410, 225.8), (415, 221.3), (420, 217.6), (425, 214.9), (430, 212.7),
        (436, 211), (442, 210.3), (450, 210), (500, 207), (535, 205.2), (560, 203), (600, 200.5), (640, 198.8), (668, 198),
        (676, 197.5), (700, 195.6), (740, 193.5), (800, 192.2), (850, 191), (900, 190.3), (1000, 189.6), (1060, 188),
        (1100, 186.5), (1139, 184.5), (1160, 183)]
# column, half width in mm, squareness above and below the widest line
SHAPE = [(80, 21.6, 2.35, 2.5), (200, 21.6, 2.3, 2.45), (290, 21.4, 2.2, 2.4), (330, 21.2, 2.15, 2.8), (360, 20.8, 2.1, 3.5), (390, 20.8, 2.12, 3.4),
         (405, 21.0, 2.15, 2.7), (430, 22.4, 2.3, 2.35), (455, 24.4, 2.7, 2.4), (480, 25.8, 4.5, 2.55), (500, 26.4, 8.0, 2.7), (690, 26.6, 8.0, 2.7),
         (715, 26.6, 4.0, 2.7), (745, 26.5, 2.5, 2.8), (1060, 26.2, 2.5, 2.9), (1160, 25.6, 2.5, 2.9)]
WIDEST = [(80, 243), (200, 224), (290, 212), (340, 205), (380, 196), (405, 188), (430, 179.5), (455, 173.5), (480, 168.7), (500, 166), (690, 161), (745, 157),
          (1160, 152.4)]  # the row the stock is widest at
RINGS = (107, 160, 220, 270, 286, 300, 308, 312.5, 315, 318, 321, 325, 330, 335, 340, 344, 348, 352, 356, 360, 365, 370, 376, 381, 384.5,
         386.3, 387.5, 388.6, 390, 392, 394.5, 397.5, 401, 405, 410, 416, 423, 431, 440, 455, 470, 486, 500, 540, 600, 660, 690, 700, 706,
         711, 715, 718, 720.5, 723, 726, 735, 745, 800, 900, 1000, 1080, 1125)
SIDES = 48

BUTT = [(150, 88.8), (285, 102.6), (300, 105.8), (312, 110.4)]  # row, column
NOSE = [(120, 1145.5), (135, 1147), (155, 1147), (165, 1145.4), (175, 1142.6), (184, 1139.4), (190, 1137)]
CROWN = 0.08

GRIP_FRONT = [(210.3, 442), (211, 436), (212.7, 430), (214.9, 425), (217.6, 420), (221.3, 415), (225.8, 410), (231.2, 405),
              (238.3, 400), (243.3, 397), (249.5, 394), (254.5, 392), (261.5, 390), (268, 389), (278, 388), (284, 387.3), (290, 386)]
GRIP_REAR = [(257, 312), (259, 314.6), (264.5, 317.6), (270, 320.4), (274.4, 324), (277.6, 328), (281, 336), (290, 350)]
# the hollow for the thumb below the comb's nose: column, row, depth in mm
FLUTE = [(280, 189, 0.0), (300, 181, 1.6), (318, 173, 3.0), (335, 167.5, 3.4), (346, 166, 2.6), (357, 168, 0.0)]
SWELL = (352, 236, 26.0, 24.0, 2.6)  # the palm swell: column, row, reach along and up, mm
PANEL, PANEL_COL = 1.9, 722.0  # the flat sides of the action stand out from the fore-end

BARREL_BED, RECEIVER_BED = mm(15.6), mm(17.5)
WELL_COLS, WELL = (546.0, 661.0), mm(11.0)


def _bend(line):
    """A smooth curve through the points, which never swings past one of them."""
    xs, ys = zip(*line)
    h = [b - a for a, b in zip(xs, xs[1:])]
    d = [(b - a) / w for a, b, w in zip(ys, ys[1:], h)]
    m = [d[0]]
    for i in range(1, len(d)):
        u, v = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        m.append((u + v) / (u / d[i - 1] + v / d[i]) if d[i - 1] * d[i] > 0 else 0.0)
    m.append(d[-1])

    def at(x):
        i = min(len(h) - 1, max(0, bisect.bisect_right(xs, x) - 1))
        t = min(1.0, max(0.0, (x - xs[i]) / h[i]))
        return ys[i] + t * (h[i] * m[i] + t * (3 * (ys[i + 1] - ys[i]) - h[i] * (2 * m[i] + m[i + 1]) + t * (h[i] * (m[i] + m[i + 1]) - 2 * (ys[i + 1] - ys[i]))))
    return at


_top, _foot = _bend(TOP), _bend(FOOT)
_shape = [_bend(WIDEST)] + [_bend([(s[0], s[k]) for s in SHAPE]) for k in range(1, 4)]
_flute = [_bend([(p[0], p[k]) for p in FLUTE]) for k in (1, 2)]
_grip_front, _grip_rear = _bend(GRIP_FRONT), _bend(GRIP_REAR)


def _table(c):
    return [f(c) for f in _shape]


def _panel_edge(r):
    """How far back the front edge of the flat side stands at a row: it curves away above and below."""
    return 11.0 * min(1.4, ((r - 158) / 21) ** 2)


def _quarter(d, reach):
    """A round edge: 0 at the outline, 1 from `reach` inwards."""
    t = 1.0 - min(1.0, max(0.0, d / reach))
    return math.sqrt(max(0.0, 1.0 - t * t))


def _shaped(c, r, x):
    """Everything the plain section leaves out."""
    if 380 < c < 450 and r > 212:
        s = smooth((r - 214) / 24)
        x *= 1 - s * (1 - _quarter(_grip_front(r) - c + 0.6, 17))
    if 308 < c < 352 and r > 254:
        s = smooth((r - 254) / 9)
        x *= 1 - s * (1 - _quarter(c - _grip_rear(r) + 0.6, 13))
    near = min(1.0, x / 6.0)
    if 280 < c < 357:
        at, deep = (f(c) for f in _flute)
        t = (r - at) / (6.0 if r < at else 11.0)
        x -= deep * math.exp(-t * t) * near
    u, v, a, b, swell = SWELL
    x += swell * math.exp(-((c - u) / a) ** 2 - ((r - v) / b) ** 2) * near
    if 440 < c < 730:
        x += PANEL * smooth((PANEL_COL - _panel_edge(r) - c) / 4.0) * smooth((c - 440) / 60) * near
    return x


def _point(c, a, grow=0.0):
    """The surface at a column, `a` radians round from the left side: (x in mm, row)."""
    middle, wide, over, under = _table(c)
    t, b = _top(c), _foot(c)
    co, si = math.cos(a), math.sin(a)
    n, reach = (over, middle - t) if si > 0 else (under, b - middle)
    x = abs(co) ** (2 / n) * wide
    r = middle - math.copysign(abs(si) ** (2 / n), si) * (reach + 0.35 * grow / frame.FRAME.mm_per_px)
    x = max(0.05, _shaped(c, r, x) + grow * min(1.0, x / 6.0))
    return math.copysign(x, co), r


def half(c, r):
    """Half width in mm at a column and row."""
    middle, wide, over, under = _table(c)
    t, b = _top(c), _foot(c)
    v, n = ((middle - r) / (middle - t), over) if r < middle else ((r - middle) / (b - middle), under)
    return _shaped(c, r, wide * max(0.0, 1 - min(1.0, v) ** n) ** (1 / n))


def _angles():
    # half a step round, so that no point falls on the middle plane
    return [2 * math.pi * (i + 0.5) / SIDES for i in range(SIDES)]


def _ring(c):
    """Round the stock at a column. Near the front of the flat sides the ring bends along their edge."""
    lean = smooth((c - 680) / 34) * smooth((748 - c) / 22)
    ring = []
    for a in _angles():
        x, r = _point(c, a)
        at = c
        for _ in range(4 if lean else 0):
            at = c - lean * _panel_edge(r)
            x, r = _point(at, a)
        ring.append((mm(x), Y(at), Z(r)))
    return ring


def _end_ring(line, shift, grow):
    """A ring on a sloping or curved end, `shift` columns along from `line` (row, column)."""
    ring = []
    for a in _angles():
        c = line[0][1] + shift
        for _ in range(5):
            x, r = _point(c, a, grow)
            c = lerp_line(line, r) + shift
        ring.append((mm(x), Y(c), Z(r)))
    return ring


def _capped(bm, rings):
    """A loft whose ends are closed straight across the gun."""
    vs = mesh.loft(bm, rings, cap=False)
    n = SIDES
    for ring in (vs[0], vs[-1]):
        order = [(ring[(n // 4 - 1 - i) % n], ring[(n // 4 + i) % n]) for i in range(n // 2)]
        for (a, b), (c, d) in zip(order, order[1:]):
            mesh._face(bm, (a, b, d, c))


def _stock(bm):
    rings = [_end_ring(BUTT, s, g) for s, g in ((0, -3.4), (0.5, -1.9), (1.8, -0.7), (4.2, 0.0))]
    rings += [_ring(c) if c > 125 else _end_ring(BUTT, c - 100, 0.0) for c in RINGS]
    rings += [_end_ring(NOSE, s, g) for s, g in ((-6.0, 0.0), (-2.8, -1.0), (-0.8, -2.6), (0, -4.6))]
    _capped(bm, rings)


def _tang_bed(bm):
    outline = [(505, 12.4), (486, 12.4), (458, 9.6), (451, 6.6), (448.4, 3.0)]
    ring = [(x, c) for c, x in outline] + [(-x, c) for c, x in reversed(outline)]
    mesh.loft(bm, [[(mm(x), Y(c), Z(r)) for x, c in ring] for r in (152.0, 120.0)])


def _stock_cuts(bm):
    turned(bm, [(Y(1170), BARREL_BED), (Y(735), BARREL_BED)], BORE_Z, 40)
    mesh.box(bm, (-BARREL_BED, Y(1170), BORE_Z), (BARREL_BED, Y(735), Z(100)))
    turned(bm, [(Y(739), RECEIVER_BED), (Y(500), RECEIVER_BED)], BORE_Z, 40)
    mesh.box(bm, (-RECEIVER_BED, Y(739), BORE_Z), (RECEIVER_BED, Y(500), Z(100)))
    _tang_bed(bm)
    turned(bm, [(Y(502), mm(12.4)), (Y(424), mm(12.4))], BORE_Z, 40)  # the bolt runs back through here
    # room beside the tang for the safety's lever
    side_slab(bm, -1, pts([(453, 110, 0), (453, 146, 1), (461, 152, 3), (468, 166, 2), (490, 166, 0), (490, 110, 0)]), mm(11.4), mm(15.4))
    # on the right the wall is lower under the port, and open for the bolt's handle
    side_slab(bm, -1, pts([(556.5, 110, 0), (556.5, 145, 3.4), (670, 145, 3.4), (674.5, 134, 3), (674.5, 110, 0)]), mm(9), mm(40), segs=4)
    side_slab(bm, -1, pts([(486.6, 110, 0), (486.6, 134, 0), (482.5, 157, 3), (502.5, 157, 3), (502.5, 110, 0)]), mm(11.6), mm(40))
    side_slab(bm, -1, pts([(484.8, 145, 0), (480.4, 160, 3), (473.0, 174, 4), (488, 176.5, 5), (499, 165, 6), (502.5, 145, 0)]), mm(21.0), mm(40), segs=4)
    mesh.box(bm, (-WELL, Y(WELL_COLS[1]), Z(230)), (WELL, Y(WELL_COLS[0]), Z(135)))
    mesh.box(bm, (-mm(5.8), Y(487), Z(230)), (mm(5.8), Y(457), Z(186)))


def build():
    made("Stock", _stock, shading.STOCK, 0.3, angle=179, sharp=50, segments=1, cut=_stock_cuts)
