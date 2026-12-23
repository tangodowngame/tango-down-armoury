import os

from weapon_kit.frame import Frame
from weapon_kit.live import main_tree

REFERENCE = os.path.join(main_tree(), "refs", "steyr-aug", "images", "imfdb-01-Steyr-AUG.jpg")
REF_W, REF_H = 850, 286
MUZZLE_COL, BUTT_COL = 12.0, 837.0
OVERALL = 0.790

GRIP_Y, GRIP_Z = 45.0, 148.0

_MM_PX = OVERALL * 1000.0 / (BUTT_COL - MUZZLE_COL)
GRIP_COL = MUZZLE_COL + (GRIP_Y + 395.0) / _MM_PX
GRIP_ROW = 69.0 + (206.0 - GRIP_Z) / _MM_PX

FRAME = Frame(os.path.normpath(REFERENCE), REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL,
              GRIP_COL, GRIP_ROW)
MM_PER_PX = FRAME.mm_per_px
px, mm = FRAME.px, FRAME.mm


def R(y, z):
    return ((y - GRIP_Y) / 1000.0, (z - GRIP_Z) / 1000.0)


def RY(y):
    return (y - GRIP_Y) / 1000.0


def RZ(z):
    return (z - GRIP_Z) / 1000.0


WEAPON = "aug"
ROOT = "aug_master"

MUZZLE_Y = RY(-395.0)
BUTT_Y = RY(395.0)
BORE_Z = RZ(186.0)
HOUSING_TOP = 206.0
SHOULDER_Z = 174.0
HALF_WIDTH = 29.1
HOUSING_FRONT_Y = 16.0
FOREND_FRONT_Y = -112.0
RECEIVER_FRONT_Y = -125.0
RECEIVER_TOP = 200.0
SCOPE_Z = 252.0
SCOPE_FRONT_Y = -62.0
SCOPE_REAR_Y = 127.0

COLLECTIONS = ("Base", "Mag_AUG30", "Suppressor", "Cutters")
