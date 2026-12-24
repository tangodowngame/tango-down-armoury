import os

from weapon_kit import live
from weapon_kit.frame import RightFrame
from weapon_kit.hk_rifle import Maker

WEAPON = "ump45"
REFERENCES = os.path.join(live.main_tree(), "refs", "heckler-koch-ump", "images")
REFERENCE = os.path.join(REFERENCES, "imfdb-03-UMP45-RIS.jpg")
REF_W, REF_H = 1479, 717
MUZZLE_COL, BUTT_COL = 1462.0, 16.0
OVERALL = 0.690

GRIP_COL, GRIP_ROW = 690.0, 300.0

FRAME = RightFrame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, GRIP_COL, GRIP_ROW)
px, mm, Y, Z, P = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z, FRAME.P

MUZZLE_Y = Y(MUZZLE_COL)
BORE_ROW = 170.0
BORE_Z = Z(BORE_ROW)
BARREL = mm(200)

# Half widths. No picture gives a width: these come from what has to fit inside (the .45
# magazine, the bolt) and from the proportions of the parts seen end-on in the photographs.
UPPER_HALF = mm(18.4)
BODY_HALF = mm(21.4)
LOWER_HALF = mm(17.6)
WELL_HALF = mm(19.4)
GUARD_HALF = mm(20.6)

# The stock turns on a pin down the receiver's right side; the receiver's locking lug, which
# stands in the stock's nose, is the rearmost point when it is folded.
HINGE = (-mm(22.6), Y(553.0))
HINGE_R = mm(5.0)
SEAM_COL = 557.0
FOLDED = 0.450
LUG_END_Y = MUZZLE_Y + FOLDED

MAG_TILT = 12.4
MAG_CATCH = (0.0, *P(965.0, 313.0))

RAILS, SIGHT, GRIP, SUPPRESSOR = "Rails", "Sight_M68", "Foregrip", "Suppressor"
OPTIONS = (RAILS, SIGHT, GRIP, SUPPRESSOR)
COLLECTIONS = ("Base", "Mag_25") + OPTIONS + ("Cutters",)
ROOT = "ump45_master"
PREFIX = "UMP45"
made = Maker(PREFIX)
railed = Maker(PREFIX, RAILS)
