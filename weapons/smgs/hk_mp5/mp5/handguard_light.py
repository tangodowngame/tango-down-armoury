import math

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame, handguard
from .frame import Y, Z, mm, px

NOSE_COL = 56
NOSE_R = mm(4)
LAMP_ROW = 103
BEZEL_R, LENS_R = mm(10.4), mm(8.6)
BODY_R = mm(8.5)
TORCH_OUT = mm(52)
BEZEL_FRONT = NOSE_COL - TORCH_OUT / px(1)
LENS_IN = mm(2.0)
BEZEL_BACK = 62
SEGS = 32
HOUSING_ROW, HOUSING_R = 118.6, mm(15)
HOUSING_FLAT, HOUSING_END = 84, 118


def _underside():
    out = [(float(NOSE_COL), HOUSING_ROW, HOUSING_R)]
    for k in range(5):
        t = k / 4
        s = t * t * (3 - 2 * t)
        col = HOUSING_FLAT + (HOUSING_END - HOUSING_FLAT) * t
        row = HOUSING_ROW + (handguard._bottom_row(col) - HOUSING_ROW) * s
        out.append((col, row, HOUSING_R + (handguard.R_BOTTOM - HOUSING_R) * s))
    return out


UNDERSIDE = _underside()
PAD_COLS, PAD_ROW, PAD_HALF, PAD_PROUD = (148, 202), 79.0, mm(7.5), mm(1.6)
PAD_STATIONS = 6


def _lerp(points, col):
    for (c0, *v0), (c1, *v1) in zip(points, points[1:]):
        if c0 <= col <= c1:
            t = (col - c0) / (c1 - c0)
            return [a + (b - a) * t for a, b in zip(v0, v1)]
    return list(points[-1][1:]) if col > points[-1][0] else list(points[0][1:])


def _stations():
    out = []
    r = NOSE_R / px(1)
    for k in range(3):
        a = math.radians(90 * k / 2)
        inset = r * (1 - math.sin(a))
        col = NOSE_COL + r * (1 - math.cos(a))
        bottom, rb = _lerp(UNDERSIDE, col)
        out.append((col, handguard._half(col) - px(inset), handguard.TOP_ROW + inset * 0.25,
                    bottom - inset, rb - px(inset)))
    for col, bottom, rb in UNDERSIDE[1:]:
        out.append((col, handguard._half(col), handguard.TOP_ROW, bottom, rb))
    out.append((225.5, handguard._half(225.5), handguard.TOP_ROW,
                handguard._bottom_row(225.5), handguard.R_BOTTOM))
    out.append((handguard.REAR_COL, handguard.REAR_HALF - mm(1), handguard.TOP_ROW + 1, 102,
                handguard.R_BOTTOM))
    return out


def _section(col, h, top, bottom, rb):
    return handguard._side(h, Z(bottom), Z(top), rb)


def _forend(bm):
    rings = []
    for col, h, top, bottom, rb in _stations():
        side = _section(col, h, top, bottom, rb)
        ring = side + [(-x, z) for x, z in reversed(side[1:])]
        rings.append([(x, Y(col), z) for x, z in ring])
    mesh.loft(bm, rings)


def _flank(col, z):
    st = _stations()
    for a, b in zip(st, st[1:]):
        if a[0] <= col <= b[0]:
            t = (col - a[0]) / (b[0] - a[0])
            xs = [_x_at(_section(*s), z) for s in (a, b)]
            return xs[0] + (xs[1] - xs[0]) * t
    raise ValueError(col)


def _x_at(side, z):
    best = 0.0
    for (x0, z0), (x1, z1) in zip(side, side[1:]):
        if min(z0, z1) <= z <= max(z0, z1) and z1 != z0:
            best = max(best, x0 + (x1 - x0) * (z - z0) / (z1 - z0))
    return best


def _pad(bm, side):
    c0, c1 = PAD_COLS
    zc = Z(PAD_ROW)
    rings = []
    for k in range(PAD_STATIONS + 1):
        u = 0.5 - 0.5 * math.cos(math.pi * k / PAD_STATIONS)
        col = c0 + (c1 - c0) * u
        end = min(1.0, 2.0 * min(u, 1 - u) / 0.3)
        hz = PAD_HALF * math.sqrt(max(0.0, 1 - (1 - end) ** 2))
        hz = max(hz, mm(1.0))
        proud = PAD_PROUD * (0.75 + 0.25 * end)
        ring = []
        a, b = min(mm(0.3), hz * 0.15), min(mm(1.2), hz * 0.45)
        for z, out in ((zc - hz, -mm(1.0)), (zc - hz + a, proud * 0.6),
                       (zc - hz + b, proud), (zc + hz - b, proud),
                       (zc + hz - a, proud * 0.6), (zc + hz, -mm(1.0))):
            ring.append((side * (_flank(col, z) + out), Y(col), z))
        if side < 0:
            ring.reverse()
        rings.append(ring)
    mesh.loft(bm, rings)


def _lamp(bm):
    centre = (0.0, Y(BEZEL_BACK), Z(LAMP_ROW))
    length = Y(BEZEL_BACK) - Y(BEZEL_FRONT)
    c = mm(1.2)
    with mesh.material(1):
        mesh.lathe(bm, [(0.0, 0.0), (0.0, BODY_R), (length - mm(27), BODY_R),
                        (length - mm(26), BODY_R + mm(1)), (length - mm(24), BODY_R + mm(1)),
                        (length - mm(12), BEZEL_R), (length - c, BEZEL_R),
                        (length, BEZEL_R - c), (length, LENS_R + mm(1)),
                        (length - mm(1), LENS_R), (length - LENS_IN - mm(0.3), LENS_R),
                        (length - LENS_IN - mm(0.3), 0.0)], centre, (0, -1, 0), SEGS)
    with mesh.material(2):
        face = length - LENS_IN
        mesh.lathe(bm, [(face + mm(0.5), 0.0), (face + mm(0.35), LENS_R * 0.5),
                        (face, LENS_R + mm(0.2))], centre, (0, -1, 0), SEGS)


def _build(bm):
    _forend(bm)
    _lamp(bm)
    with mesh.material(3):
        for side in (1, -1):
            _pad(bm, side)


def build():
    ob = part("MP5_HandguardLight", "Handguard_Light", _build,
              ["MP5_Furniture", "MP5_Anodised", "MP5_LampLens", "MP5_Rubber"])
    ob["stipple"] = 1.0
    ob["od"] = 1.0
    ob["knurl"] = 1.0
    finish(ob, mm(0.6), segments=2, angle=50)
