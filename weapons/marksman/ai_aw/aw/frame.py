import os

from weapon_kit import live
from weapon_kit.frame import RightFrame
from weapon_kit.maker import Maker
from weapon_kit.mesh import mm_ as mm

WEAPON = "ai_awp"
REFERENCES = os.path.join(live.main_tree(), "refs", "accuracy-international-arctic-warfare", "images")
REFERENCE = os.path.join(REFERENCES, "imfdb-01-Accuracy-International-Arctic-Warfare-Psg-90.jpg")
REF_W, REF_H = 1500, 337
MUZZLE_COL, BUTT_COL = 1485.0, 15.0
OVERALL = 1.180

FRAME = RightFrame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, 393.0, 262.0)
px, Y, Z, P = FRAME.px, FRAME.Y, FRAME.Z, FRAME.P

BORE_ROW = 150.0
BORE_Z = Z(BORE_ROW)
MUZZLE_Y, BUTT_Y = Y(MUZZLE_COL), Y(BUTT_COL)
BARREL = mm(660)
BARREL_END = Y(1455)  # inside the brake, which makes up the rest of the length
BREECH_Y = BARREL_END + BARREL

RECEIVER = mm(17.5)  # half width
RECEIVER_TOP = BORE_Z + mm(14.4)
RAIL_COLS = (475.5, 730.0)
RAIL_TOP = Z(122)
SCOPE_COL, SCOPE_ROW = 607.5, 78.3
SCOPE_AT = (0.0, Y(SCOPE_COL), RAIL_TOP)
SCOPE_HEIGHT = Z(SCOPE_ROW) - RAIL_TOP

BOLT_TURN, BOLT_TRAVEL = 60.0, mm(100)
MAG_AT = (0.0, *P(527.5, 243))

MAG, SCOPE = "Mag_AW10", "Scope_Day56"
COLLECTIONS = ("Base", MAG, SCOPE, "Cutters")
ROOT = "aw_master"
PREFIX = "AW"
made = Maker(PREFIX)


def pts(points):
    """(col, row, radius in mm) to (y, z, radius)."""
    return [(*P(c, r), mm(k)) for c, r, k in points]


def pixels(y, z):
    f = FRAME
    return f.grip_col - y / f.px(1), f.grip_row - z / f.px(1)
