import os

from weapon_kit import live
from weapon_kit.frame import RightFrame
from weapon_kit.maker import Maker
from weapon_kit.mesh import mm_ as mm

WEAPON = "m21_sws"
REFERENCES = os.path.join(live.main_tree(), "refs", "m14-rifle", "images")
REFERENCE = os.path.join(REFERENCES, "imfdb-01-M14-rifle.jpg")
OTHER_SIDE = os.path.join(REFERENCES, "wp-05-M14-rifle-USA-7-62x51mm-Special-presentation-rifle-Serial-No.jpg")
REF_W, REF_H = 4859, 876
MUZZLE_COL, BUTT_COL = 4828.0, 30.0
OVERALL = 1.126

FRAME = RightFrame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, 1245.0, 385.0)
px, Y, Z, P = FRAME.px, FRAME.Y, FRAME.Z, FRAME.P

BORE_ROW = 168.0
BORE_Z = Z(BORE_ROW)
MUZZLE_Y, BUTT_Y = Y(MUZZLE_COL), Y(BUTT_COL)
BARREL = mm(559)
BREECH_Y = Y(2133)
BARREL_END = BREECH_Y - BARREL  # inside the flash hider, where its slots begin

TRAVEL = mm(80)  # of the operating rod and the bolt
RIGHT, LEFT = mm(17.3), mm(17.5)  # the receiver's half widths

MAG_AT = (0.0, *P(1826, 425))
SCOPE_AT = (0.0, Y(1997), BORE_Z + mm(35.0))  # the top of the mount's rail, midway between the rings

MAG, SCOPE, SUPPRESSOR = "Mag_M14_20", "Scope_M21", "Suppressor"
COLLECTIONS = ("Base", MAG, SCOPE, SUPPRESSOR, "Cutters")
OPTIONS = (SUPPRESSOR,)
ROOT = "m21_master"
PREFIX = "M21"
made = Maker(PREFIX)


def pts(points):
    """(col, row, radius in mm) to (y, z, radius)."""
    return [(*P(c, r), mm(k)) for c, r, k in points]


def pixels(y, z):
    f = FRAME
    return f.grip_col - y / f.px(1), f.grip_row - z / f.px(1)
