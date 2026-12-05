import math

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from .frame import P, mm

FRONT = [(1252, 748), (1232, 830), (1212, 905), (1202, 960), (1174, 1000), (1124, 1030),
         (1090, 1100), (1065, 1180), (1055, 1208)]
BACK = [(992, 748), (966, 800), (934, 870), (898, 940), (862, 1010), (836, 1070),
        (815, 1110), (808, 1140), (830, 1170)]
HALF_TOP, HALF_BOTTOM = mm(13.0), mm(15.0)
N = 14


def _section(front, back, half, z_lo):
    pts = []
    k = 10
    (fy, fz), (by, bz) = front, back
    for i in range(k):
        a = 2 * math.pi * i / k
        u = math.cos(a)
        w = half * (1.0 - 0.28 * max(0.0, u)) * math.sin(a)
        t = (u + 1) / 2
        pts.append((w, by + (fy - by) * t, bz + (fz - bz) * t))
    return pts


def _grip(bm):
    fr = mesh.resample([P(c, r) for c, r in FRONT], N)
    bk = mesh.resample([P(c, r) for c, r in BACK], N)
    rings = []
    for i, (f, b) in enumerate(zip(fr, bk)):
        half = HALF_TOP + (HALF_BOTTOM - HALF_TOP) * i / (N - 1)
        rings.append(_section(f, b, half, 0))
    mesh.loft(bm, rings)


def build():
    g = part("M4_Grip", "Base", _grip, "M4_Polymer")
    finish(g, mm(0.6), angle=40)
    return g
