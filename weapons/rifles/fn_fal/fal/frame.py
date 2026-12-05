import os

from weapon_kit import live
from weapon_kit.frame import RightFrame

WEAPON = "fal"
OUT = live.out(WEAPON)
REFERENCE = os.path.join(live.main_tree(), "refs", "fn-fal", "images", "imfdb-03-FN-FAL-old.jpg")
REF_W, REF_H = 1963, 448
MUZZLE_COL, BUTT_COL = 1947.0, 15.0
OVERALL = 1.090

GRIP_COL, GRIP_ROW = 600.0, 222.0

FRAME = RightFrame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, GRIP_COL, GRIP_ROW)
MM_PER_PX = FRAME.mm_per_px
px, mm, Y, Z, P = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z, FRAME.P

MUZZLE_Y = Y(MUZZLE_COL)
BUTT_Y = Y(BUTT_COL)
BORE_Z = Z(148)
HIDER_REAR_Y = Y(1806)
PORT_REAR_Y, PORT_FRONT_Y = Y(845), Y(967)
FOREND_REAR_Y = Y(1040)
FOREND_FRONT_Y = Y(1455)
MAG_REAR_Y, MAG_FRONT_Y = Y(825), Y(972)
REAR_SIGHT_Y = (Y(500), Y(570))
REAR_POST_Y, FRONT_POST_Y = Y(522), Y(1502)
SIGHT_RADIUS = mm(553.0)

BARREL = mm(533.0)

BARREL_READ = abs(HIDER_REAR_Y - PORT_FRONT_Y)
BARREL_TO_MUZZLE_READ = abs(MUZZLE_Y - PORT_FRONT_Y)

ROOT = "fal_master"

MAG_CATCH = (0.0, Y(827), Z(228))
MAG_TILT = 0.0

COLLECTIONS = ("Base", "Stock_Fixed", "Mag_Steel20", "Handle_Carry", "Stock_Folder", "Cutters")
