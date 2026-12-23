import os

from weapon_kit import live
from weapon_kit.frame import Frame

WEAPON = "usp"
OUT = live.out(WEAPON)
REFERENCE = os.path.join(OUT, "research", "images",
                         "wp-01-First-year-H-K-USP-9mm-32415150000-modified.png")
RIGHT_REFERENCE = os.path.join(OUT, "research", "extra",
                               "Pistole-P8-Waffe-rechts-in-der-WTS-Koblenz.jpg")
REF_W, REF_H = 1280, 853
MUZZLE_COL, BUTT_COL = 124.0, 1110.0
OVERALL = 0.194

GRIP_COL, GRIP_ROW = 1048.0, 335.0

FRAME = Frame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, GRIP_COL, GRIP_ROW)
MM_PER_PX = FRAME.mm_per_px
px, mm, Y, Z, P = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z, FRAME.P

BARREL = mm(108)
WIDTH = mm(32)

SLIDE_TOP_Z = Z(98)
SLIDE_BOTTOM_Z = Z(234)
SLIDE_FRONT_Y = Y(131)
SLIDE_REAR_Y = Y(1082)
FRAME_TOP_Z = SLIDE_BOTTOM_Z
MUZZLE_Y = Y(MUZZLE_COL)
BUTT_Y = Y(BUTT_COL)

SLIDE_HALF = mm(12.75)
FRAME_HALF = mm(12.5)
GRIP_HALF = mm(15.0)
LEVER_OUT = WIDTH - GRIP_HALF
BORE_Z = SLIDE_TOP_Z - mm(11.5)
BARREL_R = mm(7.25)
BREECH_Y = SLIDE_FRONT_Y + BARREL
GUIDE_Z = Z(205)

SLIDE_STOP_PIN = P(570, 262)
TRIGGER_PIN = P(622, 304)
HAMMER_PIN = P(1074, 268)
CONTROL_PIN = P(1004, 258)
MAG_RELEASE_PIN = P(738, 418)

GRIP_ANGLE = 17.0

MAG_CATCH = (0.0,) + P(800, 470)
MAG_BOTTOM_Z = Z(765)

COLLECTIONS = ("Base", "Mag_13", "Suppressor", "Cutters")
ROOT = "usp_master"
