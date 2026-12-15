import math

from mathutils import Matrix

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import barrel, frame
from .frame import mm

LENGTH = mm(190)
R = mm(20)
COLLAR_R = mm(15.5)
COLLAR_LENGTH = mm(38)
BORE_R = mm(5)
REAR_BEHIND_MUZZLE = mm(34.2)
MOUNT = (0.0, frame.MUZZLE_Y + REAR_BEHIND_MUZZLE, frame.BORE_Z)
SEGS = 32


def _can(bm):
    x, y, z = MOUNT
    c, L = COLLAR_LENGTH, LENGTH
    lug_clear = barrel.LUG_R + mm(0.6)
    throat = barrel.COLLAR_R + mm(0.6)
    prof = [
        (mm(40), 0), (mm(40), throat), (mm(10.8), throat), (mm(10), lug_clear),
        (mm(0.6), lug_clear), (0, lug_clear + mm(0.6)),
        (0, COLLAR_R - mm(0.6)), (mm(0.6), COLLAR_R), (c - mm(4), COLLAR_R),
        (c, R - mm(1.5)), (c + mm(1.5), R), (L - mm(2), R), (L, R - mm(2)),
        (L, BORE_R + mm(0.6)), (L - mm(0.6), BORE_R), (L - mm(7), BORE_R), (L - mm(7), 0),
    ]
    mesh.lathe(bm, prof, (x, y, z), (0, -1, 0), SEGS)


SWAP_XZ = Matrix(((0, 0, 1, 0), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))


def _lever(bm):
    x, y, z = MOUNT
    r = COLLAR_R
    yf, yr = y - mm(30), y - mm(1.5)
    plan = [(yf - mm(2.2), r - mm(0.8), mm(1.4)), (yr, r - mm(0.8), mm(1)),
            (yr, r + mm(4), mm(1.2)), (yr - mm(6), r + mm(4), mm(2)),
            (yr - mm(10), r + mm(1.8), mm(3)), (yf - mm(2.2), r + mm(1.8), mm(1))]
    with mesh.transformed(bm, SWAP_XZ):
        mesh.slab(bm, plan, z - mm(3.2), z + mm(3.2), mm(0.8), steps=1, segs=2)
    mesh.lathe(bm, [(0, 0), (0, mm(3.4)), (mm(4.4), mm(3.4)), (mm(5.0), mm(2.8)), (mm(5.0), 0)],
               (r - mm(2.0), yf, z), (1, 0, 0), 12, phase=math.radians(15))


def build():
    can = part("MP5_Suppressor", "Suppressor", _all, ["MP5_Cerakote"], origin=MOUNT)
    finish(can, mm(0.4), segments=1, angle=60)


def _all(bm):
    _can(bm)
    _lever(bm)
