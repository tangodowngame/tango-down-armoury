import math
import os

from weapon_kit import live
from weapon_kit.frame import Frame

WEAPON = "glock"
OUT = live.out(WEAPON)
RESEARCH = os.path.join(live.main_tree(), "refs", "glock-17", "images")
REFERENCE = os.path.join(RESEARCH, "wp-05-GLOCK-17-Gen-4-Pistol-MOD-45160305-cropped.jpg")
RIGHT_REFERENCE = os.path.join(RESEARCH, "imfdb-06-G17C-G3-right-side.jpg")
REF_W, REF_H = 1280, 918
SLIDE_FRONT_COL, SLIDE_REAR_COL = 44.0, 1166.0
SLIDE_LENGTH = 0.186
MUZZLE_COL, BUTT_COL = SLIDE_FRONT_COL, 1257.0
OVERALL = SLIDE_LENGTH * (BUTT_COL - MUZZLE_COL) / (SLIDE_REAR_COL - SLIDE_FRONT_COL)

GRIP_COL, GRIP_ROW = 1083.0, 312.0

FRAME = Frame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, GRIP_COL, GRIP_ROW)
MM_PER_PX = FRAME.mm_per_px
px, mm, Y, Z, P = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z, FRAME.P

SLIDE_TOP_Z = Z(59.5)
SLIDE_BOTTOM_Z = Z(184)
SLIDE_FRONT_Y = Y(SLIDE_FRONT_COL)
SLIDE_REAR_Y = Y(SLIDE_REAR_COL)
FRAME_TOP_Z = SLIDE_BOTTOM_Z
MUZZLE_Y = Y(MUZZLE_COL)
BUTT_Y = Y(BUTT_COL)
BORE_Z = Z(125)
BARREL_R = mm(6.2)

PORT = (Y(530), Y(708))
PORT_BOTTOM_Z = Z(141)
BREECH_Y = Y(712)
GUIDE_Z = Z(176)

WIDTH = mm(32.5)
SLIDE_HALF = mm(12.7)
FRAME_HALF = mm(12.3)
GRIP_HALF = mm(14.5)
TANG_HALF = mm(13.5)
GUARD_HALF = mm(5.5)

TRIGGER_PIN = P(670, 250)
LOCK_PIN = P(680, 207)
HOUSING_PIN = P(1052, 346)
MAG_RELEASE_PIN = P(838, 389)

GRIP_ANGLE = 21.0

MAG_STRAP = ((809, 485), (916, 762))
MAG_INSET = mm(4.0)


def mag_front(z):
    (y0, z0), (y1, z1) = (P(c, r) for c, r in MAG_STRAP)
    lean = (y1 - y0) / (z0 - z1)
    return y1 + (z1 - z) * lean + MAG_INSET / math.cos(math.atan(lean))


MAG_CATCH = (0.0, mag_front(Z(400)), Z(400))
MAG_BOTTOM_Z = Z(884)

COLLECTIONS = ("Base", "Mag_17", "Suppressor", "Cutters")
ROOT = "glock_master"
