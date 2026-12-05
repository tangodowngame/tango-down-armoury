from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import Y, mm, px

BARREL_R = px(11.5)
BORE_R = mm(4.5)
NUT = (605.0, 645.0)
NUT_R = px(24.5)
WASHER = (600.0, 605.0)
WASHER_R = px(28.0)


REAR_COL = 380.0


def _barrel(bm):
    z = frame.BORE_Z
    m = frame.MUZZLE_Y
    length = Y(REAR_COL) - m
    mesh.lathe(bm, [(mm(6), BORE_R), (0, BORE_R), (0, BARREL_R - mm(0.8)),
                    (mm(0.8), BARREL_R), (length, BARREL_R), (length, 0)],
               (0, m, z), (0, 1, 0), 24)


def _nut(bm):
    z = frame.BORE_Z
    y0, y1 = Y(NUT[1]), Y(NUT[0])
    length = y1 - y0
    mesh.lathe(bm, [(0, BARREL_R + mm(0.5)), (0, NUT_R - mm(2.0)), (mm(2.0), NUT_R),
                    (length - mm(1.0), NUT_R), (length, NUT_R - mm(1.0)),
                    (length, BARREL_R + mm(0.5))], (0, y0, z), (0, 1, 0), 32, closed=True)
    w0, w1 = Y(WASHER[1]) - mm(1.0), Y(WASHER[0])
    mesh.lathe(bm, [(0, BARREL_R + mm(0.5)), (0, WASHER_R), (w1 - w0, WASHER_R),
                    (w1 - w0, BARREL_R + mm(0.5))], (0, w0, z), (0, 1, 0), 32, closed=True)


def build():
    barrel = part("UZI_Barrel", "Base", _barrel, "UZI_Blued")
    finish(barrel, mm(0.3), segments=1)
    nut = part("UZI_BarrelNut", "Base", _nut, "UZI_Blued")
    finish(nut, mm(0.4), segments=1)
    return barrel
