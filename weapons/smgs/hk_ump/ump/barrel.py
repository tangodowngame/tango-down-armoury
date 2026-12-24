from weapon_kit import mesh
from weapon_kit.hk_rifle import TURNED

from . import frame, shading
from .frame import Y, made, mm

BORE_R, BORE_SHOWN = mm(5.8), mm(60)
CROWN_R, CROWN = mm(6.3), mm(4.6)
SEGS = 32
# (col, radius in mm) back from the muzzle: the tip, the coupling flange and the plain barrel
PROFILE = ((1462.0, 6.9), (1460.8, 7.4), (1454.4, 7.4), (1453.4, 7.05), (1452.4, 7.4),
           (1424.0, 7.5), (1417.0, 8.4), (1414.5, 9.9), (1411.6, 9.9), (1410.6, 9.2),
           (1410.6, 7.4), (1391.5, 7.4), (1391.5, 8.2), (1376.0, 8.2), (1376.0, 7.6),
           (1120.0, 7.8), (1118.0, 9.6))


def _barrel(bm):
    y = frame.MUZZLE_Y
    back = frame.BARREL
    prof = [(BORE_SHOWN, 0), (BORE_SHOWN, BORE_R), (CROWN, BORE_R), (CROWN - mm(0.3), CROWN_R),
            (mm(0.3), CROWN_R)]
    prof += [(Y(c) - y, mm(r)) for c, r in PROFILE] + [(back, mm(9.6)), (back, 0)]
    mesh.lathe(bm, prof, (0, y, frame.BORE_Z), (0, 1, 0), SEGS)


def build():
    ob = made("Barrel", _barrel, shading.BLUED, 0.3, angle=TURNED, segments=1)
    ob.modifiers.remove(ob.modifiers["Bevel"])
    ob.data.set_sharp_from_angle(angle=0.5)
