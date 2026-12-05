import math

from weapon_kit import live
from weapon_kit.frame import RightFrame

WEAPON = "psg1"
OUT = live.out(WEAPON)
REFERENCE = live.out(WEAPON, "refs", "right_5rd.jpg")
LEFT_REFERENCE = live.out(WEAPON, "refs", "left_commons.jpg")
REF_W, REF_H = 1200, 274
MUZZLE_COL, BUTT_COL = 1193.5, 5.0
OVERALL = 1.230

GRIP_COL, GRIP_ROW = 345.0, 142.0

FRAME = RightFrame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, GRIP_COL, GRIP_ROW)
MM_PER_PX = FRAME.mm_per_px
px, mm, Y, Z, P = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z, FRAME.P


LONG_MAG_K = 1188.5 / 889.0


def from_long_mag(col, row):
    return (5.0 + (col - 5.0) * LONG_MAG_K, 68.0 + (row - 52.0) * LONG_MAG_K)


LONG_MAG_FRAME = RightFrame(live.out(WEAPON, "refs", "right_20rd.jpg"), 900, 206, 894.0, 5.0,
                            OVERALL, 5.0 + (GRIP_COL - 5.0) / LONG_MAG_K,
                            52.0 + (GRIP_ROW - 68.0) / LONG_MAG_K)


MUZZLE_Y = Y(MUZZLE_COL)
BUTT_Y = Y(BUTT_COL)
BORE_ROW = 103.5
BORE_Z = Z(BORE_ROW)
BARREL = mm(650)
BOLT_FACE_Y = MUZZLE_Y + BARREL
BARREL_R = mm(11.0)

RECEIVER_REAR_COL, RECEIVER_FRONT_COL = 262.0, 550.0
RAIL_TOP_ROW = 68.0

_G3_SECTION = [(0.0, 39.2), (2.4, 39.0), (5.3, 37.5), (8.4, 33.0), (10.0, 30.0), (12.1, 28.0),
               (12.5, 25.0), (12.0, 22.0), (11.8, 21.0), (8.7, 19.0), (7.8, 16.5),
               (10.9, 15.0), (13.8, 12.0), (15.6, 9.0), (17.4, 5.0), (18.3, 2.0),
               (18.3, 1.2), (13.3, 0.6), (13.3, -5.5), (18.3, -7.5), (17.4, -10.0),
               (13.8, -17.0)]
_SHOULDER = 2.0
_SQUASH = (BORE_ROW - RAIL_TOP_ROW) * MM_PER_PX - _SHOULDER
_SQUASH /= _G3_SECTION[0][1] - _SHOULDER
RECEIVER_SECTION = [(x, z if z <= _SHOULDER else _SHOULDER + (z - _SHOULDER) * _SQUASH)
                    for x, z in _G3_SECTION]
RECEIVER_BOTTOM = -20.0
RECEIVER_HALF = mm(18.3)
RECEIVER_TOP_HALF = mm(12.5)
RECEIVER_LOWER_HALF = mm(13.8)
RECEIVER_NECK_Z = BORE_Z + mm(RECEIVER_SECTION[10][1])

HOUSING_HALF = mm(12.6)

HANDGUARD_REAR_COL = RECEIVER_FRONT_COL
HANDGUARD_HALF = mm(28.0)

STOCK_HALF = mm(24.0)
CHEEK_HALF = mm(20.0)

SCOPE_ROW = 29.0
SCOPE_Z = Z(SCOPE_ROW)
TURRET_COL = 419.0

MAG_CATCH_COL, MAG_CATCH_ROW = 469.0, 160.0
MAG_CATCH = (0.0, Y(MAG_CATCH_COL), Z(MAG_CATCH_ROW))
MAG_TILT = -math.degrees(math.atan2(7.0, 117.0))

SEAMS = {
    "receiver to stock, end cap": (0.0, Y(RECEIVER_REAR_COL), Z(90)),
    "receiver to handguard": (0.0, Y(RECEIVER_FRONT_COL), Z(90)),
    "handguard front to barrel": (0.0, Y(888), BORE_Z),
    "housing to receiver, pins": (0.0, Y(298), Z(131)),
    "housing to grip": (0.0, Y(GRIP_COL), Z(GRIP_ROW)),
    "grip to palm shelf": (0.0, Y(305), Z(234)),
    "scope mount on base": (0.0, Y(396), Z(RAIL_TOP_ROW)),
    "magazine catch in well": MAG_CATCH,
}

BEVEL_ANGLE = 50.0

COLLECTIONS = ("Base", "Scope", "Mag_20", "Cutters")
ROOT = "psg1_master"
