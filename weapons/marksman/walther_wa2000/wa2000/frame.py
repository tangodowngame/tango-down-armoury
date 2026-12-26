"""Sizes read from the side picture, which is first turned half a degree clockwise so that the barrel lies level:
tools/refmeasure.py level PICTURE --line 850 177 1300 173 --out right_level.png"""
import os

from weapon_kit import live
from weapon_kit.frame import RightFrame
from weapon_kit.maker import Maker
from weapon_kit.mesh import mm_ as mm

WEAPON = "walther_wa2000"
REFERENCES = os.path.join(live.main_tree(), "refs", "walther-wa-2000")
REFERENCE = os.path.join(REFERENCES, "work", "right_level.png")
OTHER_SIDE = os.path.join(REFERENCES, "images", "wp-01-Walther-WA-2000.jpg")
REF_W, REF_H = 1505, 554
MUZZLE_COL, BUTT_COL = 1482.5, 13.0
OVERALL = 0.905

FRAME = RightFrame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, 432.0, 352.0)
px, Y, Z, P = FRAME.px, FRAME.Y, FRAME.Z, FRAME.P

BORE_ROW = 185.0
BORE_Z = Z(BORE_ROW)
BARREL = mm(650)
BREECH_COL = 345.0  # just in front of the ejection port
MUZZLE_AT = Y(BREECH_COL) - BARREL  # inside the flash hider

PLATE, REAR_PLATE = 20.0, 19.2  # half widths of the receiver's front and rear side plates, in mm
RECEIVER_FOOT = 239.0
WINDOW = (386.0, 438.5)
TRAVEL = mm(77)  # of the bolt and the cocking handle, until the slide meets the end of its slot
SAFETY_TRAVEL = mm(5.5)
WELL = (233.6, 357.2)
WELL_HALF = 13.4

RAIL_TOP = Z(104.0)
RISER = mm(12.7)
SCOPE_AT = (0.0, Y(624.0), RAIL_TOP + RISER)
MAG_AT = (0.0, *P(236.0, 293.0))

SCOPE, MAGAZINE = "Scope_3x9", "Mag_WA2000_6"
COLLECTIONS = ("Base", MAGAZINE, SCOPE, "Cutters")
ROOT = "wa2000_master"
PREFIX = "WA2000"
made = Maker(PREFIX)


def pts(points):
    """(col, row, radius in mm) to (y, z, radius)."""
    return [(*P(c, r), mm(k)) for c, r, k in points]
