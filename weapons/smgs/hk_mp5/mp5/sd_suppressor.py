from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame, sights
from .frame import Y, mm
from .k_receiver import HOOD_SEGS

COLLECTION = "Suppressor_SD"
BARREL = mm(146)
BARREL_MUZZLE_Y = frame.CHAMBER_Y - BARREL
MUZZLE_Y = frame.BUTT_Y - mm(790)
TUBE_R = mm(19.5)
TUBE_REAR_Y = Y(178) - mm(2)
BAND_R = TUBE_R + mm(1.5)
BORE_R = mm(5)
SEGS = 18


def _barrel(bm):
    z = frame.BORE_Z
    m = BARREL_MUZZLE_Y
    length = frame.CHAMBER_Y - m
    mesh.lathe(bm, [(0, 0), (0, mm(7)), (length, mm(7)), (length, 0)], (0, m, z), (0, 1, 0), 8)


def _tube(bm):
    L = TUBE_REAR_Y - MUZZLE_Y
    prof = [(0, 0), (0, TUBE_R - mm(1)), (mm(1), TUBE_R), (L - mm(2.5), TUBE_R),
            (L, TUBE_R - mm(2.5)), (L, BORE_R + mm(0.6)), (L - mm(0.6), BORE_R),
            (L - mm(8), BORE_R), (L - mm(8), 0)]
    mesh.lathe(bm, prof, (0, TUBE_REAR_Y, frame.BORE_Z), (0, -1, 0), SEGS)


def _front(bm):
    sights._front(bm, BAND_R, hood_segs=HOOD_SEGS)


def build():
    b = part("MP5SD_Barrel", COLLECTION, _barrel, "MP5_Blued")
    finish(b, mm(0.35), segments=1, angle=50)
    tube = part("MP5SD_Tube", COLLECTION, _tube, "MP5_Steel")
    tube["rub"] = 0.6
    finish(tube, mm(0.5), segments=1, angle=50)
    finish(part("MP5SD_FrontSight", COLLECTION, _front, "MP5_Steel"), mm(0.4), segments=1,
           angle=50)
