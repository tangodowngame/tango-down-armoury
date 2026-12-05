import os

from weapon_kit import live
from weapon_kit.frame import RightFrame

WEAPON = "uzi"
REFS = os.path.join(live.main_tree(), "refs", "uzi", "images")
REFERENCE = os.path.join(REFS, "imfdb-01-Uzi.jpg")
EXTENDED_REFERENCE = os.path.join(REFS, "imfdb-02-Uzi-1.jpg")
LEFT_REFERENCE = os.path.join(REFS, "wp-19-Uzi-silencer.png")
REF_W, REF_H = 750, 413
MUZZLE_COL, BUTT_COL = 741.0, 8.0
OVERALL = 0.470
OVERALL_EXTENDED = 0.640

GRIP_COL, GRIP_ROW = 248.0, 142.0

FRAME = RightFrame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, GRIP_COL, GRIP_ROW)
MM_PER_PX = FRAME.mm_per_px
px, mm, Y, Z, P = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z, FRAME.P

MUZZLE_Y = Y(MUZZLE_COL)
BUTT_Y = Y(BUTT_COL)
BORE_Z = Z(89.5)
BARREL = mm(260.0)
CHAMBER_Y = MUZZLE_Y + BARREL

REAR_EAR, FRONT_EAR = (93.5, 4.0), (569.5, 13.0)
REAR_EAR_EXT, FRONT_EAR_EXT = (585.5, 22.0), (1318.5, 27.0)
EXT_BUTT_COL = 16.0
_K = (FRONT_EAR[0] - REAR_EAR[0]) / (FRONT_EAR_EXT[0] - REAR_EAR_EXT[0])
BUTT_EXTENDED_Y = MUZZLE_Y + OVERALL_EXTENDED


def EXT(col, row):
    c1 = REAR_EAR[0] + (col - REAR_EAR_EXT[0]) * _K
    r1 = REAR_EAR[1] + (row - REAR_EAR_EXT[1]) * _K
    if col >= REAR_EAR_EXT[0]:
        return (Y(c1), Z(r1))
    ear_y = Y(REAR_EAR[0])
    t = (col - REAR_EAR_EXT[0]) / (EXT_BUTT_COL - REAR_EAR_EXT[0])
    return (ear_y + t * (BUTT_EXTENDED_Y - ear_y), Z(r1))


RECEIVER_HALF = mm(22.0)
COVER_HALF = mm(20.5)
HOUSING_HALF = mm(21.0)
GRIP_HALF = mm(17.0)
GRIP_FRAME_HALF = mm(14.5)
MAG_HALF = mm(11.0)
FOREND_HALF = mm(24.0)
EAR_OUT, EAR_IN = mm(12.0), mm(8.0)
ARM_IN, ARM_OUT = mm(22.6), mm(25.6)
BUTT_HALF = mm(27.0)

RECEIVER_REAR_COL, RECEIVER_FRONT_COL = 58.0, 600.0
RECEIVER_TOP_ROW, RECEIVER_BOTTOM_ROW = 50.0, 104.0
PORT = (275.0, 335.0, 52.0, 89.0)
MAG_FRONT_COL, MAG_BACK_COL = 317.0, 265.0
MAG_TOP_ROW, MAG_FLOOR_ROW = 145.0, 408.0
MAG_ORIGIN = (0.0, Y((MAG_FRONT_COL + MAG_BACK_COL) / 2), Z(MAG_TOP_ROW))

COLLECTIONS = ("Base", "Stock_Folded", "Stock_Extended", "Mag_32", "Cutters")
ROOT = "uzi_master"
