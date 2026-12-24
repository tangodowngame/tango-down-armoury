import math
import os

from weapon_kit import live
from weapon_kit.frame import Frame
from weapon_kit.hk_rifle import Maker

WEAPON = "g3"
REFERENCES = os.path.join(live.main_tree(), "refs", "hk-g3", "images")
REFERENCE = os.path.join(REFERENCES, "imfdb-04-G3a3.jpg")
REF_W, REF_H = 2000, 443
MUZZLE_COL, BUTT_COL = 1.0, 1998.5
OVERALL = 1.025

GRIP_COL, GRIP_ROW = 1380.0, 250.0

FRAME = Frame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, GRIP_COL, GRIP_ROW)
px, mm, Y, Z, P = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z, FRAME.P

MUZZLE_Y = Y(MUZZLE_COL)
BORE_Z = Z(127.5)
TUBE_Z = Z(75.0)
TUBE_R = mm(7.5)

HIDER_R = mm(11.0)
HIDER_LENGTH = Y(116) - MUZZLE_Y
BARREL = mm(450)
BARREL_MUZZLE_Y = Y(75)
BREECH_Y = BARREL_MUZZLE_Y + BARREL

SIGHT_Z = Z(26)
FRONT_POST_Y = Y(293)

RECEIVER_FRONT = 948.0

# (x, z) in mm from the bore, crown to floor: the G3 section the PSG1 was built from, before
# its squash. The crown is 2.6 mm lower than the model's, where the side picture has it, and
# the channel is left out here because it is cut with its rounded ends.
SECTION = [(0.0, 36.6), (2.6, 36.3), (5.4, 35.2), (8.4, 32.8), (10.4, 30.0), (12.1, 27.6),
           (12.5, 25.0), (12.0, 22.0), (11.4, 20.6), (8.7, 18.8), (7.8, 16.6),
           (10.9, 15.0), (13.8, 12.0), (15.6, 9.0), (17.4, 5.6), (18.3, 2.0), (18.3, -5.5),
           (18.1, -7.8), (17.4, -10.4), (13.8, -17.0)]
RECEIVER_HALF = mm(18.3)
WELL_HALF = mm(14.8)
HOUSING_HALF = mm(13.0)
ARM_HALF = mm(15.6)

MAG_CATCH = (0.0, Y(1126), Z(249))
MAG_TILT = -math.degrees(math.atan2(14.0, 191.0))

SUPPRESSOR = "Suppressor"
STOCK_FIXED, STOCK_SLIDE = "Stock_Fixed", "Stock_Slide"
SCOPE = "Scope_4x24"
OPTIONS = (SUPPRESSOR, STOCK_SLIDE, SCOPE)
COLLECTIONS = ("Base", "Mag_20", STOCK_FIXED, *OPTIONS, "Cutters")
ROOT = "g3a3_master"
made = Maker("G3A3")
fixed, sliding = made.into(STOCK_FIXED), made.into(STOCK_SLIDE)
