import math

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from .frame import P, mm

FRONT = [(689, 228), (687, 250), (680, 270), (664, 290), (650, 310), (634, 330), (619, 350),
         (604, 370), (590, 392)]
BACK = [(597, 222), (591, 250), (581, 270), (557, 290), (533, 310), (508, 330), (494, 342)]
HALF_TOP, HALF_BOTTOM = mm(13.5), mm(15.5)
N = 12


def _section(front, back, half):
    pts = []
    k = 12
    (fy, fz), (by, bz) = front, back
    for i in range(k):
        a = 2 * math.pi * i / k
        u = math.cos(a)
        w = half * (1.0 - 0.25 * max(0.0, u)) * math.sin(a)
        t = (u + 1) / 2
        pts.append((w, by + (fy - by) * t, bz + (fz - bz) * t))
    return pts


def _grip(bm):
    fr = mesh.resample([P(c, r) for c, r in FRONT], N)
    bk = mesh.resample([P(c, r) for c, r in BACK], N)
    rings = [_section(f, b, HALF_TOP + (HALF_BOTTOM - HALF_TOP) * i / (N - 1))
             for i, (f, b) in enumerate(zip(fr, bk))]
    mesh.loft(bm, rings)


def build():
    return finish(part("FAL_Grip", "Base", _grip, "FAL_Furniture"), mm(0.6), angle=40)
