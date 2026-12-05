import math

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, Y, Z, mm
from .receiver import CHANNEL

FIXED = [
    (418, 19, 37, 117.5),
    (432, 19, 36, 117.5),
    (448, 19, 35.5, 117.6),
    (460, 19, 41, 118),
    (472, 19, 48, 118.8),
    (486, 18.8, 56, 120),
    (500, 18.4, 62.5, 122),
    (515, 18.2, 68, 126),
    (530, 18.5, 70.5, 132),
    (548, 18.9, 71, 139.5),
    (660, 21, 71, 185),
    (672, 21.6, 71, 187),
    (683, 22, 71.5, 185.5),
]
PLATE = [
    (682.7, 20.8, 72.7, 184.3),
    (686, 20.9, 72.8, 184),
    (690, 20.6, 74.8, 180.5),
    (693, 19.6, 79, 174.5),
]


OVAL_R = mm(15)
HUMP_R, COMB_R = 30, 45
COLS = (418, 430, 440, 450, 460, 471, 484, 498, 514, 530, 548, 660, 672, 683)


def _top_line():
    line = [(c, t) for c, _, t, _ in FIXED]
    radii = {2: HUMP_R, 8: COMB_R, 9: COMB_R}
    pts = [(c, t, radii.get(i, 0)) for i, (c, t) in enumerate(line)]
    return mesh.fillet(pts, 0.0, segs=6, closed=False)


def _lerp(line, col):
    for (c0, v0), (c1, v1) in zip(line, line[1:]):
        if c0 <= col <= c1:
            return v0 + (v1 - v0) * (col - c0) / (c1 - c0) if c1 > c0 else v0
    return line[-1][1]


def _sections():
    top = _top_line()
    half = [(c, h) for c, h, _, _ in FIXED]
    bottom = [(c, b) for c, _, _, b in FIXED]
    return [(c, _lerp(half, c), _lerp(top, c), _lerp(bottom, c)) for c in COLS]


def _bottom_r(col):
    t = min(max((col - 448) / (486 - 448), 0.0), 1.0)
    return mm(8) + (OVAL_R - mm(8)) * t


def _ring(col, h, top, bottom, inset=0.0):
    return mesh.rounded_rect(Y(col), mm(h), Z(bottom), Z(top), _bottom_r(col) - inset,
                             OVAL_R - inset, corner=5)


def _fixed(bm):
    mesh.loft(bm, [_ring(*s) for s in _sections()])
    with mesh.material(1):
        mesh.loft(bm, [_ring(*s, inset=mm(1.2)) for s in PLATE])


def _half_at(col):
    for (c0, h0, *_), (c1, h1, *_) in zip(FIXED, FIXED[1:]):
        if c0 <= col <= c1:
            return mm(h0 + (h1 - h0) * (col - c0) / (c1 - c0))
    return mm(FIXED[-1][1])


def _fixed_cuts(bm):
    h = _half_at(605)
    pocket = [P(560, 112), P(578, 97), P(632, 98.5), P(648, 117), P(636, 134), P(585, 131.5)]
    mesh.prism(bm, mesh.fillet(pocket, mm(6), segs=4), h - mm(1.5), h + mm(6))
    slot = mesh.fillet([P(582, 100), P(601, 100.5), P(601, 129.5), P(582, 129)], mm(2))
    mesh.prism(bm, slot, h - mm(8), h + mm(6))
    for col, row in ((568, 110), (639, 115)):
        y, z = P(col, row)
        mesh.cylinder(bm, (h - mm(5), y, z), (h + mm(6), y, z), mm(2.3), 12)


STRUT_Z = (Z(CHANNEL[0]) + Z(CHANNEL[1])) / 2
STRUT_X = (mm(17.6), mm(21.6))
STRUT_H = mm(8)
STRUT_LENGTH = mm(200)
BUTT_DEPTH = mm(23.5)
CAP = (418, 458)
LATCH_PIVOT = (454, 102)


CAP_HALF = mm(19.3)
TAPER_REAR, TAPER_LUG = 0.16, 0.2
TAPER_FROM = (436, 108)


def _taper(x, y, z):
    ty = min(1.0, max(0.0, (y - Y(TAPER_FROM[0])) / (Y(CAP[1]) - Y(TAPER_FROM[0]))))
    tz = min(1.0, max(0.0, (Z(TAPER_FROM[1]) - z) / (Z(TAPER_FROM[1]) - Z(117.5))))
    return x * (1 - TAPER_REAR * ty) * (1 - TAPER_LUG * tz)


def _slide_mount(bm):
    y0, y1 = Y(CAP[0]), Y(CAP[1])
    cap = [(*P(418, 39), mm(3)), (*P(451, 39), mm(6)), (*P(458, 46), mm(4)),
           (*P(458, 99), mm(3)), (*P(449.5, 102), mm(2)), (*P(449.5, 111), mm(4)),
           (*P(440, 117.5), mm(3)), (*P(418, 117.5), mm(0.6))]
    before = set(bm.verts)
    mesh.slab(bm, cap, -CAP_HALF, CAP_HALF, mm(2.5), steps=1)
    for v in bm.verts:
        if v not in before:
            v.co.x = _taper(v.co.x, v.co.y, v.co.z)
    for side in (1, -1):
        x0, x1 = sorted((side * (STRUT_X[0] - mm(3)), side * (STRUT_X[1] + mm(2.5))))
        g = mesh.fillet([(y0 + mm(4), STRUT_Z - STRUT_H / 2 - mm(3)),
                         (y1 - mm(3), STRUT_Z - STRUT_H / 2 - mm(3)),
                         (y1 - mm(3), STRUT_Z + STRUT_H / 2 + mm(3)),
                         (y0 + mm(4), STRUT_Z + STRUT_H / 2 + mm(3))], mm(2))
        mesh.slab(bm, g, x0, x1, mm(1), steps=1)


def _latch(bm):
    line = mesh.fillet([P(*LATCH_PIVOT), P(461, 104.5), P(470, 104)], mm(4), segs=2,
                       closed=False)
    mesh.slab(bm, mesh.strip(line, mm(4.5)), -mm(8), mm(8), mm(1.2), steps=2)
    y, z = P(*LATCH_PIVOT)
    mesh.lathe(bm, [(-mm(9.5), 0), (-mm(9.5), mm(2.4)), (mm(9.5), mm(2.4)), (mm(9.5), 0)],
               (0, y, z), (1, 0, 0), 12)


BUTT_ROWS = (48, 162)
BUTT_HALF = mm(22)
SAG, BOW = mm(9), mm(4)
CAP_DEPTH, PAD_DEPTH = mm(10), mm(4.5)
PAD_INSET = mm(1.2)
END_R = mm(10)
BUTT_STATIONS = 7
END_ANGLES = (25, 55, 90)


def _rear_face(x, z, rear):
    zt, zb = Z(BUTT_ROWS[0]), Z(BUTT_ROWS[1])
    u = (2 * z - zt - zb) / (zt - zb)
    w = min(1.0, (x / BUTT_HALF) ** 2)
    return rear - SAG * (1 - u * u) - BOW * (1 - w)


def _butt_ring(z, half, d_front, d_back, rear, corner=3):
    r = min(mm(4), (d_front - d_back) * 0.45, half * 0.45)
    pts = []
    for cx, cd, a0 in ((half - r, d_back + r, -90), (half - r, d_front - r, 0),
                       (-half + r, d_front - r, 90), (-half + r, d_back + r, 180)):
        for i in range(corner + 1):
            a = math.radians(a0 + 90 * i / corner)
            pts.append((cx + r * math.cos(a), cd + r * math.sin(a)))
    return [(x, _rear_face(x, z, rear) - d, z) for x, d in pts]


def _butt_shell(bm, rear, d_back, d_front, half, z0, z1, r_end):
    depth = d_front - d_back
    stations = []
    for deg in END_ANGLES:
        a = math.radians(deg)
        stations.append((z0 + r_end * (1 - math.cos(a)), r_end * (1 - math.sin(a))))
    for k in range(1, BUTT_STATIONS + 1):
        stations.append((z0 + r_end + (z1 - z0 - 2 * r_end) * k / (BUTT_STATIONS + 1), 0.0))
    for deg in reversed(END_ANGLES):
        a = math.radians(deg)
        stations.append((z1 - r_end * (1 - math.cos(a)), r_end * (1 - math.sin(a))))
    rings = []
    for z, s in stations:
        sd = min(s, depth * 0.3)
        rings.append(_butt_ring(z, half - s, d_front - sd, d_back + sd, rear))
    mesh.loft(bm, rings)


def _slide(bm):
    rear = frame.MUZZLE_Y + frame.SLIDE_EXTENDED
    front = rear - BUTT_DEPTH
    zt, zb = Z(BUTT_ROWS[0]), Z(BUTT_ROWS[1])
    _butt_shell(bm, rear, PAD_DEPTH, PAD_DEPTH + CAP_DEPTH, BUTT_HALF, zb, zt, END_R)
    boss_back = _rear_face(BUTT_HALF, STRUT_Z, rear) - PAD_DEPTH - CAP_DEPTH + mm(5)
    boss = [(boss_back, STRUT_Z - mm(11), mm(5)), (front - mm(3), STRUT_Z - mm(7), mm(4)),
            (front - mm(3), STRUT_Z + mm(7), mm(4)), (boss_back, STRUT_Z + mm(11), mm(5))]
    mesh.slab(bm, boss, -BUTT_HALF + mm(1), BUTT_HALF - mm(1), mm(3.5), steps=2)
    with mesh.material(1):
        _butt_shell(bm, rear, 0.0, PAD_DEPTH + mm(1.5), BUTT_HALF - PAD_INSET,
                    zb + PAD_INSET, zt - PAD_INSET, END_R - PAD_INSET)
    for side in (1, -1):
        x0, x1 = sorted((side * STRUT_X[0], side * STRUT_X[1]))
        bar = mesh.fillet([(front - STRUT_LENGTH, STRUT_Z - STRUT_H / 2),
                           (front + mm(10), STRUT_Z - STRUT_H / 2),
                           (front + mm(10), STRUT_Z + STRUT_H / 2),
                           (front - STRUT_LENGTH, STRUT_Z + STRUT_H / 2)], mm(1.5))
        with mesh.material(2):
            mesh.slab(bm, bar, x0, x1, mm(0.8), steps=1)


def build():
    fixed = part("MP5_StockFixed", "Stock_Fixed", _fixed, ["MP5_Furniture", "MP5_Rubber"])
    fixed["od"] = 0.85
    finish(fixed, mm(0.8), segments=2, angle=50, cut=_fixed_cuts)
    finish(part("MP5_StockSlideMount", "Stock_Slide", _slide_mount, "MP5_Steel"), mm(0.6),
           segments=1, angle=35)
    y, z = P(*LATCH_PIVOT)
    finish(part("MP5_StockLatch", "Stock_Slide", _latch, "MP5_Steel", origin=(0.0, y, z)),
           mm(0.3), segments=1, angle=40)
    rear = frame.MUZZLE_Y + frame.SLIDE_EXTENDED
    slide = part("MP5_StockSlide", "Stock_Slide", _slide, ["MP5_Furniture", "MP5_Rubber", "MP5_Steel"],
                 origin=(0.0, rear - BUTT_DEPTH, STRUT_Z))
    slide["rub"] = 0.8
    finish(slide, mm(0.6), segments=2, angle=50)
