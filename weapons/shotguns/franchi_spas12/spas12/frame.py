import os

from weapon_kit import live
from weapon_kit.frame import RightFrame
from weapon_kit.shotgun import Maker

WEAPON = "spas12"
REFERENCES = os.path.join(live.main_tree(), "refs", "franchi-spas-12", "images")
REFERENCE = os.path.join(REFERENCES, "imfdb-01-SPAS12.jpg")
REF_W, REF_H = 1200, 281
MUZZLE_COL, BUTT_COL = 1182.5, 18.0
OVERALL = 1.041

GRIP_COL, GRIP_ROW = 352.0, 152.0

FRAME = RightFrame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, GRIP_COL, GRIP_ROW)
px, mm, Y, Z, P = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z, FRAME.P

BARREL = mm(546)
MUZZLE_Y = Y(MUZZLE_COL)
BREECH_Y = MUZZLE_Y + BARREL
BORE_Z = Z(54.8)
# The picture gives 18.8 mm, thinner than a 12 gauge bore and its walls.
BARREL_R = mm(10.4)

TUBE_Z = Z(87.9)
TUBE_R = mm(12.6)
TUBE_WALL = mm(1.2)
TUBE_REAR_Y = Y(574)
TUBE_FRONT_Y = Y(1176)

RECEIVER_HALF = mm(18.0)
GRIP_HALF = RECEIVER_HALF - mm(1.1)

# the forend's travel, and how far back the bolt goes with it
STROKE = mm(90)

HINGE = P(353.5, 60)
BUTT_HINGE = P(33, 109)
HOOK_AXIS_COL = 42.0

FOLDING, FIXED = "Stock_Folding", "Stock_Fixed"
COLLECTIONS = ("Base", FOLDING, FIXED, "Cutters")
ROOT = "spas12_master"
PREFIX = "SPAS12"
made = Maker(PREFIX)
folding = Maker(PREFIX, FOLDING)
fixed = Maker(PREFIX, FIXED)
