import math

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from .frame import P, mm

ARM = [(990, 112), (990, 50), (985, 34), (962, 30)]
BAR = (797, 968, 30, mm(8.5))
PIVOT = (0.0,) + P(990, 112)


def _handle(bm):
    mesh.sweep(bm, [(0.0,) + P(c, r) for c, r in ARM], mm(2.5), 8)
    c0, c1, row, r = BAR
    (y0, z), (y1, _) = P(c0, row), P(c1, row)
    length = abs(y1 - y0)
    prof = [(0.0, r * 0.7), (mm(4.0), r)]
    n = 40
    for i in range(1, n):
        t = mm(4.0) + (length - mm(8.0)) * i / n
        prof.append((t, r * (0.88 + 0.12 * math.cos(2 * math.pi * 4 * i / n))))
    prof += [(length - mm(4.0), r), (length, r * 0.7)]
    with mesh.material(1):
        mesh.lathe(bm, prof, (0.0, y1, z), (0, 1, 0), 12)


def build():
    return finish(part("FAL_CarryHandle", "Handle_Carry", _handle,
                       ["FAL_Steel", "FAL_Furniture"], origin=PIVOT), mm(0.5))
