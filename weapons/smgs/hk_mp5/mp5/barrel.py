import math

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import Y, mm

BORE_R = mm(4.5)
MUZZLE_R = mm(7.2)
COLLAR_R = mm(8.6)
LUG_R = mm(10.5)
LUG_Y = (mm(27), mm(32.5))
LUG_SPAN = 40.0
LUG_DIRECTIONS = [(math.cos(math.radians(180 + 120 * k)), 0.0,
                   math.sin(math.radians(180 + 120 * k))) for k in range(3)]


def _barrel(bm, m=frame.MUZZLE_Y):
    z = frame.BORE_Z
    length = frame.CHAMBER_Y - m
    into = Y(50) - frame.MUZZLE_Y
    mesh.lathe(bm, [(mm(15), 0), (mm(15), BORE_R), (0, BORE_R), (0, MUZZLE_R - mm(1.2)),
                    (mm(1.0), MUZZLE_R), (mm(23), MUZZLE_R), (mm(23), mm(8.0)),
                    (mm(25), mm(8.0)), (mm(25), COLLAR_R), (mm(34), COLLAR_R),
                    (mm(34), mm(7.5)), (into, mm(7.5)), (into, 0)], (0, m, z), (0, 1, 0), 32)
    mesh.lathe(bm, [(into - mm(4), 0), (into - mm(4), mm(6.4)), (length, mm(6.4)), (length, 0)],
               (0, m, z), (0, 1, 0), 16)
    t0, t1 = LUG_Y
    section = [(t0, COLLAR_R - mm(1)), (t1, COLLAR_R - mm(1)), (t1, LUG_R - mm(0.4)),
               (t1 - mm(0.4), LUG_R), (t0 + mm(1.6), LUG_R), (t0, LUG_R - mm(1.4))]
    half = math.radians(LUG_SPAN / 2)
    for k in range(3):
        a = mesh.axis_angle((0, 1, 0), LUG_DIRECTIONS[k])
        mesh.lathe_arc(bm, section, (0, m, z), (0, 1, 0), a - half, a + half, 4)


def build():
    ob = part("MP5_Barrel", "Base", _barrel, "MP5_Blued")
    ob["rub"] = 1.0
    finish(ob, mm(0.35), segments=1, angle=50)
