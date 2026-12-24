"""The wooden heat guard with its three straps, and the two grips."""
import math

from weapon_kit import mesh

from . import frame, shading
from .frame import BORE_Z, Y, made, mm
from .shapes import crop, lathe_part, screw, turned

GUARD = [(908.9, 32.6), (911.5, 34.2), (918, 34.6), (1112, 34.8), (1132, 34.4),
         (1147, 33.7), (1162, 32.1), (1186, 28.8), (1201, 27.1), (1216, 25.9), (1236, 25.1),
         (1411.5, 24.7), (1414.5, 23.8)]
GUARD_BORE = mm(22.9)
# (first and last column, column the ears stand on)
STRAPS = ((915.6, 928.6, 929.8), (1225.5, 1238.5, 1232.0), (1392.2, 1405.2, 1398.7))
PROUD = mm(1.4)
EAR_HALF_Y, EAR, EAR_TOP = mm(3.8), (mm(0.9), mm(3.5)), mm(11.5)

GRIP_HALF = mm(14.8)
# (row, front, back, share of the half width) down each grip, on the enlarged picture. The fore
# grip's slight rake, waist and foot are the ones in the picture of the RPG-7V with its sight.
PISTOL = [(840, 750, 890, 0.76), (845, 745, 896, 0.90), (872, 744, 896, 0.96), (930, 744, 895, 0.98),
          (990, 742, 898, 1.0), (1040, 739, 904, 1.02), (1070, 738, 908, 1.03),
          (1086, 742, 905, 0.97), (1097, 752, 895, 0.84), (1103, 772, 874, 0.56)]
FORE = [(619, 1286, 1506, 0.80), (624, 1277, 1515, 0.93), (640, 1277, 1515, 0.97),
        (656, 1287, 1505, 0.96), (674, 1302, 1491, 0.94), (696, 1315, 1479, 0.93),
        (735, 1321, 1470, 0.93), (800, 1317, 1469, 0.97), (880, 1309, 1470, 1.01),
        (950, 1303, 1470, 1.03), (976, 1304, 1467, 1.0), (991, 1312, 1458, 0.90),
        (1000, 1325, 1444, 0.74), (1005, 1346, 1422, 0.48)]
SCREWS = ((818, 984), (1392, 838))


def guard_radius(col):
    for (c0, r0), (c1, r1) in zip(GUARD, GUARD[1:]):
        if c0 <= col <= c1:
            return mm(r0 + (r1 - r0) * (col - c0) / (c1 - c0))
    raise ValueError(col)


def _guard(bm):
    line = [(Y(c), mm(r)) for c, r in GUARD]
    turned(bm, line + [(line[-1][0], GUARD_BORE), (line[0][0], GUARD_BORE)], closed=True)


def _straps(bm):
    for c0, c1, _ in STRAPS:
        r = [guard_radius(c) for c in (c0, c1)]
        turned(bm, [(Y(c0), r[0] - mm(0.8)), (Y(c0), r[0] + PROUD), (Y(c1), r[1] + PROUD),
                    (Y(c1), r[1] - mm(0.8))], closed=True)


def _ears(bm):
    """Two upright ears pinched together by a screw."""
    for c0, c1, col in STRAPS:
        r = guard_radius((c0 + c1) / 2) + PROUD
        y, z0, z1 = Y(col), BORE_Z + r - mm(2.8), BORE_Z + r + EAR_TOP
        side = [(y - EAR_HALF_Y, z0, 0), (y + EAR_HALF_Y, z0, 0), (y + EAR_HALF_Y, z1, mm(1.2)),
                (y - EAR_HALF_Y, z1, mm(1.2))]
        for s in (1, -1):
            x0, x1 = sorted((s * EAR[0], s * EAR[1]))
            mesh.slab(bm, side, x0, x1, mm(0.4), steps=1)
        at = (y, z1 - mm(4.2))
        screw(bm, 1, EAR[1], *at, mm(2.5), mm(1.3), 8)
        mesh.cylinder(bm, (-EAR[1] - mm(1.8), *at), (mm(2), *at), mm(2.6), 6)


def _ring(row, front, back, k, half=GRIP_HALF, count=32, square=2.9):
    """A full, rounded section, flattest at its sides."""
    (y0, z0), (y1, z1) = crop(front, row), crop(back, row)
    mid, reach = (y0 + y1) / 2, (y1 - y0) / 2
    pts = []
    for i in range(count):
        a = 2 * math.pi * i / count
        c, s = math.cos(a), math.sin(a)
        u = math.copysign(abs(c) ** (2 / square), c)
        x = math.copysign(abs(s) ** (2 / square), s) * half * k
        pts.append((x, mid + reach * u, z0 + (z1 - z0) * (u + 1) / 2))
    return pts


def _grip(stations):
    return lambda bm: mesh.loft(bm, [_ring(*s) for s in stations])


def _screws(bm):
    for at in SCREWS:
        for side in (1, -1):
            screw(bm, side, GRIP_HALF, *crop(*at), mm(4.2), segs=14)


def _post(bm):
    """The steel post that carries the fore grip under the chamber."""
    pts = [(*crop(x, y), mm(1)) for x, y in ((1322, 575), (1438, 575), (1438, 640), (1322, 640))]
    mesh.slab(bm, pts, -mm(9), mm(9), mm(0.8), steps=1)


def _post_cut(bm):
    turned(bm, [(Y(835), frame.CHAMBER_R - mm(0.7)), (Y(905), frame.CHAMBER_R - mm(0.7))])


def build():
    lathe_part(made, "HeatGuard", _guard, shading.WOOD)
    lathe_part(made, "Straps", _straps, shading.BLACK)
    made("StrapEars", _ears, shading.BLACK, 0.2, angle=179.0, segments=1)
    for name, stations in (("PistolGrip", PISTOL), ("ForeGrip", FORE)):
        lathe_part(made, name, _grip(stations), shading.GRIP)
    made("GripScrews", _screws, shading.STEEL, 0.2, angle=179.0, segments=1)
    made("ForeGripPost", _post, shading.BLACK, 0.3, sharp=32, segments=1, cut=_post_cut)
