import math

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from .frame import P, Y, Z, mm
from .shading import material

WOOD = material("Wood")

FRONT = [(972, 323), (974, 450), (982, 478), (1000, 500), (1015, 520), (1026, 560),
         (1027, 640), (1029, 720), (1040, 742), (1057, 752)]
BACK = [(1232, 323), (1232, 340), (1224, 355), (1210, 370), (1197, 390), (1191, 410),
        (1191, 430), (1195, 450), (1201, 470), (1209, 490), (1216, 515), (1226, 540),
        (1236, 570), (1247, 620), (1256, 665), (1263, 705), (1265, 735), (1255, 752)]
ROWS = (323, 335, 348, 362, 380, 400, 420, 438, 455, 470, 490, 505, 530, 560, 600, 640, 680,
        715, 738, 748, 752)
DRAWN_IN = {738: mm(0.6), 748: mm(2.2), 752: mm(4.5)}
HALF = mm(15.0)
CORNER_STEPS = 4
SIDE_POINTS = 7
CORNER_FRONT, CORNER_BACK = mm(9.0), mm(6.0)
GROOVES = (1110, 1137, 1164, 1191)
GROOVE_ROWS = (515, 718)
GROOVE_W = mm(2.6)
GROOVE_DEPTH = mm(1.6)
SCALLOP = mm(2.4)
SCALLOP_ROWS = (326, 352, 408, 458)
SCALLOP_COLS = (985, 1025, 1165, 1215)


def _ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def _rise(v, a, b):
    return _ease((v - a) / (b - a))


def scallop(y, z):
    r0, r1, r2, r3 = (Z(r) for r in SCALLOP_ROWS)
    c0, c1, c2, c3 = (Y(c) for c in SCALLOP_COLS)
    rows = _rise(z, r0, r1) * _rise(z, r3, r2)
    cols = _rise(y, c0, c1) * _rise(y, c3, c2)
    return SCALLOP * math.sin(math.pi / 2 * rows) * math.sin(math.pi / 2 * cols)


def _at(edge, row):
    for (c0, r0), (c1, r1) in zip(edge, edge[1:]):
        if r0 <= row <= r1:
            return c0 + (c1 - c0) * (row - r0) / (r1 - r0) if r1 > r0 else c0
    return edge[-1][0]


def _section(row):
    inset = DRAWN_IN.get(row, 0.0)
    y0, z = P(_at(FRONT, row), row)
    y1 = P(_at(BACK, row), row)[0]
    ring = mesh.rounded_rect(z, HALF - inset, y0 + inset, y1 - inset, CORNER_FRONT - inset,
                             CORNER_BACK - inset, corner=CORNER_STEPS)
    c = CORNER_STEPS + 1
    right = _between(ring[c - 1], ring[c])
    left = _between(ring[3 * c - 1], ring[3 * c])
    ring = ring[:c] + right + ring[c:3 * c] + left + ring[3 * c:]
    out = []
    for x, zz, yy in ring:
        side = _rise(abs(x), HALF - inset - mm(7.0), HALF - inset - mm(1.0))
        d = scallop(yy, zz) * side
        out.append((x - math.copysign(d, x), yy, zz))
    return out


def _between(a, b, n=SIDE_POINTS):
    return [tuple(a[k] + (b[k] - a[k]) * (i + 1) / (n + 1) for k in range(3)) for i in range(n)]


def _grip(bm):
    mesh.loft(bm, [_section(r) for r in ROWS])


def _grooves(bm):
    for c in GROOVES:
        top, bot = P(c, GROOVE_ROWS[0]), P(c + 8, GROOVE_ROWS[1])
        for side in (1, -1):
            x = side * (HALF - GROOVE_DEPTH + GROOVE_W / 2)
            mesh.sweep(bm, [(x, top[0], top[1]), (x, bot[0], bot[1])], GROOVE_W / 2, 8)


def build():
    g = part("VZ61_Grip", "Base", _grip, WOOD)
    finish(g, mm(0.6), angle=40, cut=_grooves)
    return g
