import os

from weapon_kit import live
from weapon_kit.frame import RightFrame

from . import variants

WEAPON = "m4a1"
OUT = live.out(WEAPON)
REFERENCE = os.path.join(OUT, "research", "m4-carbine", "extra", "cm-Coltm4a1.jpeg")
LEFT_REFERENCE = os.path.join(OUT, "refs", "owner_6.png")
REF_W, REF_H = 3992, 1434
MUZZLE_COL, BUTT_COL = 3968.0, 33.0
OVERALL = 0.756

GRIP_COL, GRIP_ROW = 1150.0, 745.0

FRAME = RightFrame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, GRIP_COL, GRIP_ROW)
MM_PER_PX = FRAME.mm_per_px
px, mm, Y, Z, P = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z, FRAME.P

MUZZLE_Y = Y(MUZZLE_COL)
BUTT_Y = Y(BUTT_COL)
BORE_Z = Z(416)
RECEIVER_FRONT_Y = Y(1965)
BARREL = mm(368.3)
HIDER = mm(25.4)
BOLT_FACE_Y = MUZZLE_Y + BARREL + HIDER
HIDER_REAR_Y = mm(-497.5)
RECEIVER_REAR_Y = Y(948)
SPLIT_Z = Z(492)
PIVOT_PIN = (Y(1912), Z(522))
TAKEDOWN_PIN = (Y(1095), Z(508))
RAIL_TOP_Z = Z(263)
UPPER_HALF = mm(12.5)
LOWER_HALF = mm(11.5)
WELL_HALF = mm(15.0)

TUBE_R = mm(29.1) / 2
TUBE_Z = BORE_Z - mm(2.0)
TUBE_LENGTH = mm(184.0)
STOCK_TRAVEL = mm(82.0)
STOCK_POSITIONS = 6
STOCK_OFFSETS = tuple(STOCK_TRAVEL * i / (STOCK_POSITIONS - 1) for i in range(STOCK_POSITIONS))
STOCK_MASTER_POSITION = 3

MAG_CATCH = (0.0, mm(-94.7), mm(24.9))
MAG_TILT = 0.0

SEAMS = {
    "upper to lower, pivot pin": (0.0,) + PIVOT_PIN,
    "upper to lower, takedown pin": (0.0,) + TAKEDOWN_PIN,
    "upper to barrel, barrel nut face": (0.0, RECEIVER_FRONT_Y, BORE_Z),
    "barrel nut to handguard, slip ring": (0.0, Y(2090), BORE_Z),
    "handguard to front sight base, cap": (0.0, Y(2878), BORE_Z),
    "front sight base on barrel, taper pins": (0.0, Y(3030), BORE_Z),
    "lower to receiver extension, castle nut": (0.0, RECEIVER_REAR_Y, TUBE_Z),
    "lower to grip, grip screw": (0.0, Y(1150), Z(745)),
    "carry handle on rail, clamp": (0.0, Y(1640), RAIL_TOP_Z),
    "magazine catch in well": MAG_CATCH,
}

VARIANT_COLLECTIONS = tuple(c for c in variants.COLLECTIONS if c != "Stock_Slide")
OPTIONS = ("Sight_M68", "Muzzle_KAC_QD", "Torch_Clamp", "Mag_CMag", "Mag_STANAG_Window")
# the launcher, then what it needs on the carbine and on the rifles
LAUNCHER = ("Launcher_M203", "Launcher_M203_M4", "Launcher_M203_M16")
COLLECTIONS = ("Base", "Stock_Slide", "Mag_STANAG", "Sight_CarryHandle") + OPTIONS \
    + VARIANT_COLLECTIONS + LAUNCHER + ("Cutters",)
ROOT = "m4_master"
