from weapon_kit import mesh
from weapon_kit.scene import finish, part

from .frame import P, mm

A = 2.3675
SIGHT08, SIGHT03 = 232.0, 522.0
TOP08, TOP03 = 40.0, 100.0


def Q(dx, dy):
    return P(SIGHT03 + A * (dx / 3.0 - SIGHT08), TOP03 + A * (dy / 3.0 - TOP08))


HINGE = [(548, 182), (668, 182), (668, 288), (548, 288)]
STRUT = [(60, 207), (482, 189), (482, 251), (110, 252), (60, 247)]
OVER_SLOT = [(478, 189), (552, 186), (552, 226), (478, 226)]
UNDER_SLOT = [(470, 246), (552, 246), (552, 280), (470, 280)]
DIAGONAL = [(82, 418), (296, 244), (332, 248), (116, 446)]
PLATE = [(25, 212), (78, 206), (122, 442), (100, 470), (58, 470)]
HINGE_HALF = mm(15.0)
STRUT_HALF = mm(7.0)
BAR_HALF = mm(7.5)
DIAGONAL_HALF = mm(6.0)
PLATE_HALF = mm(20.0)
PIVOT = (-HINGE_HALF,) + Q(560, 235)


def _poly(points, r):
    return [Q(x, y) + (r,) for x, y in points]


def _folder(bm):
    mesh.slab(bm, _poly(HINGE, mm(3.0)), -HINGE_HALF, HINGE_HALF, mm(1.5))
    mesh.slab(bm, _poly(STRUT, mm(3.0)), -STRUT_HALF, STRUT_HALF, mm(1.5))
    mesh.slab(bm, _poly(OVER_SLOT, mm(3.0)), -BAR_HALF, BAR_HALF, mm(1.5))
    mesh.slab(bm, _poly(UNDER_SLOT, mm(3.0)), -BAR_HALF, BAR_HALF, mm(1.5))
    mesh.slab(bm, _poly(DIAGONAL, mm(3.0)), -DIAGONAL_HALF, DIAGONAL_HALF, mm(1.5))
    mesh.slab(bm, _poly(PLATE, mm(4.0)), -PLATE_HALF, PLATE_HALF, mm(2.0))


def build():
    return finish(part("FAL_FolderStock", "Stock_Folder", _folder, "FAL_Steel", origin=PIVOT),
                  mm(0.5))
