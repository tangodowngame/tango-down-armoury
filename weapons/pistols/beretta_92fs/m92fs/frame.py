import os

import numpy as np

from weapon_kit import live
from weapon_kit.frame import RightFrame
from weapon_kit.pistol import Maker
from weapon_kit.pistol.magazine import Column

WEAPON = "beretta_92fs"
REFERENCES = os.path.join(live.main_tree(), "refs", "beretta-92", "images")
REFERENCE = os.path.join(REFERENCES, "imfdb-07-Beretta-92FS-right-side.jpg")
LEFT_REFERENCE = os.path.join(REFERENCES, "imfdb-06-92FS-M9Hybrid.jpg")
REF_W, REF_H = 2000, 1293
MUZZLE_COL, BUTT_COL = 1997.0, 4.0
OVERALL = 0.217

GRIP_COL, GRIP_ROW = 215.0, 470.0

FRAME = RightFrame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, GRIP_COL, GRIP_ROW)
px, mm, Y, Z, P = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z, FRAME.P


def left(col, row):
    """A point read off the left side picture (muzzle at column 9.5), as a column and row of the
    right one. Its camera stood higher, so rows are matched at five landmarks."""
    return (MUZZLE_COL - (col - 9.5) * 2.032,
            float(np.interp(row, (31, 134, 141, 233, 377), (43, 286, 291, 446, 739))))


def outline(pts):
    """(col, row, radius in mm) to (y, z, radius)."""
    return [(*P(c, r), mm(k)) for c, r, k in pts]


def left_outline(pts):
    return [(*P(*left(c, r)), mm(k)) for c, r, k in pts]


BORE_ROW = 132.5
BORE_Z = Z(BORE_ROW)
BARREL = mm(125.0)
MUZZLE_Y = Y(MUZZLE_COL)
BREECH_Y = MUZZLE_Y + BARREL
ROD_Z = Z(334)

SLIDE_HALF = mm(13.8)
FRAME_HALF = mm(13.0)
PANEL_X = mm(16.2)

HAMMER_PIN = P(205, 262)
TRIGGER_PIN = P(852, 416)
SAFETY_PIN = P(347, 122)
SLIDE_STOP_PIN = P(858, 316)
TAKEDOWN_PIN = P(1084, 328)
MAG_BUTTON = P(600, 675)

COLUMN = Column(Y(463), Y(155), Z(1232), 15.1)
MAG_CATCH = (0.0, *MAG_BUTTON)


MAG = "Mag_15"
COLLECTIONS = ("Base", MAG, "Cutters")
ROOT = "m92fs_master"
PREFIX = "M92FS"
made = Maker(PREFIX)
magazine = Maker(PREFIX, MAG)
