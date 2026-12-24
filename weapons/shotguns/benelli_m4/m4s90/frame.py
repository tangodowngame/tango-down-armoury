import os

from weapon_kit import live
from weapon_kit.frame import RightFrame
from weapon_kit.shotgun import Maker

WEAPON = "xm1014"
# imfdb-01-M4Super90.jpg with each column moved by TILT, which stands the bore level
REFERENCE = live.out(WEAPON, "refs", "right-level.png")
REF_W, REF_H = 2696, 528
CAP_COL, BUTT_COL = 2689.0, 8.0
OVERALL = 1.010
TILT, PIVOT_COL = 0.0066, 950.0

GRIP_COL, GRIP_ROW = 850.0, 300.0


class TiltedFrame(RightFrame):
    """Points are read off the picture as it was taken; a lone row given to Z is level."""

    def P(self, col, row):
        return self.Y(col), self.Z(row + TILT * (col - PIVOT_COL))


FRAME = TiltedFrame(REFERENCE, REF_W, REF_H, CAP_COL, BUTT_COL, OVERALL, GRIP_COL, GRIP_ROW)
px, mm, Y, Z, P = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z, FRAME.P

BARREL = mm(470)
MUZZLE_Y = Y(2687.5)
BREECH_Y = MUZZLE_Y + BARREL
BORE_Z = Z(110.5)

TUBE_Z = Z(187.2)
TUBE_R = mm(12.5)
TUBE_WALL = mm(1.0)
TUBE_REAR_Y = Y(1414)
TUBE_FRONT_Y = Y(2628)

RECEIVER_HALF = mm(17.5)
ROOF_Z = Z(61.5)
GRIP_HALF = RECEIVER_HALF - mm(1.1)
RAIL_TOP = Z(37.0)

# how far the bolt goes back
BOLT_TRAVEL = mm(90)
# published: 1010 mm with the stock out, 889 mm with it in
RETRACTED = 0.889
STOCK_TILT = -14.4
STOCK_AXIS = (Y(620), Z(229))

COLLAPSIBLE, FIXED, M68 = "Stock_Collapsible", "Stock_Fixed", "Sight_M68"
COLLECTIONS = ("Base", COLLAPSIBLE, FIXED, M68, "Cutters")
ROOT = "xm1014_master"
PREFIX = "XM1014"
made = Maker(PREFIX)
collapsible = Maker(PREFIX, COLLAPSIBLE)
fixed = Maker(PREFIX, FIXED)
optic = Maker(PREFIX, M68)
