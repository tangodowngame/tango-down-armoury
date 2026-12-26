import math
import os

from weapon_kit import live
from weapon_kit.frame import Frame
from weapon_kit.pistol import Maker
from weapon_kit.pistol.magazine import Column
from weapon_kit.pistol.relief import Relief

WEAPON = "desert_eagle"
REFERENCES = os.path.join(live.main_tree(), "refs", "imi-desert-eagle", "images")
REFERENCE = os.path.join(REFERENCES, "imfdb-08-Desert-Eagle.jpg")
RIGHT_REFERENCE = os.path.join(REFERENCES, "wp-05-Desert-Eagle-p1030134.jpg")
REF_W, REF_H = 750, 443
MUZZLE_COL, BUTT_COL = 8.0, 742.5
OVERALL = 0.273

FRAME = Frame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, 580.0, 270.0)
px, mm, Y, Z, P = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z, FRAME.P
MM = 1 / FRAME.mm_per_px  # picture columns to a millimetre
RELIEF = Relief(FRAME)


def outline(pts):
    """(col, row, radius in mm) to (y, z, radius)."""
    return [(*P(c, r), mm(k)) for c, r, k in pts]


def right(c, r):
    """A point of the right side picture of the Mark I, as a column and row of the left one."""
    return 370 - (c - 370) * 1.0177, 135 + (r - 112) * 1.0177


BORE_ROW = 66.0
BORE_Z, MUZZLE_Y = Z(BORE_ROW), Y(MUZZLE_COL)
BARREL = mm(152.4)
BREECH_COL = MUZZLE_COL + 152.4 * MM
# the slide's front face, which the barrel's locking socket meets
FACE_COL = 433.0
SLIDE_FOOT, FRAME_TOP = 134.4, 138.6
SLIDE_HALF, FRAME_HALF = 15.9, 14.8
# how far the slide has come back when the stop's lug drops into its notch
TRAVEL = mm(75.0)

SAFETY_PIN = P(607.0, 67.0)
STOP_PIN = P(460.0, 156.5)
TAKEDOWN = P(370.0, 167.0)
MAG_BUTTON = P(485.0, 227.4)
HAMMER_PIN = P(665.0, 148.0)

SLOPE = 0.162  # columns back for each row down the magazine
COLUMN = Column(Y(524), Y(645), Z(423), math.degrees(math.atan(SLOPE)))
MAG_CATCH = (0.0, *MAG_BUTTON)

MAG = "Mag_7"
COLLECTIONS = ("Base", MAG, "Cutters")
ROOT = "desert_eagle_master"
PREFIX = "DEagle"
made = Maker(PREFIX)
magazine = Maker(PREFIX, MAG)
