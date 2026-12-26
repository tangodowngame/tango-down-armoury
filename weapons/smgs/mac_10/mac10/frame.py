import os

from weapon_kit import live
from weapon_kit.frame import RightFrame
from weapon_kit.maker import Maker
from weapon_kit.mesh import mm_ as mm

WEAPON = "mac_10"
REFERENCES = os.path.join(live.main_tree(), "refs", "mac-10", "images")
REFERENCE = os.path.join(REFERENCES, "imfdb-02-MAC1045.jpg")
REF_W, REF_H = 819, 870

HALF = mm(23.5)  # half the lower receiver's width: 50 mm published, over the selector
UPPER = mm(21.7)
WELL = mm(14.8)
ARM = mm(20.0)  # the middle of each of the stock's arms

# The picture was taken from close by: the stock's far arm is 7% smaller than the near one and lies
# towards the picture's middle, and the gun's underside shows. Both fit a camera 620 mm away, level
# with this column and row. A point is read off the picture with its distance from the gun's middle.
MIDDLE_COL, MIDDLE_ROW, AWAY = 405.0, 312.0, mm(620.0)
MUZZLE_COL, REAR_COL = 811.0, 88.5
WITHOUT_STOCK = mm(269.0)
SCALE = WITHOUT_STOCK / (MUZZLE_COL - MIDDLE_COL + (MIDDLE_COL - REAR_COL) * (1 - HALF / AWAY))
GRIP_COL, GRIP_ROW = 300.0, 335.0

FRAME = RightFrame(REFERENCE, REF_W, REF_H, MUZZLE_COL, MUZZLE_COL - mm(269) / SCALE, mm(269), GRIP_COL, GRIP_ROW)


def px(n, out=0.0):
    return n * SCALE * (1 - out / AWAY)


def Y(col, out=0.0):
    return px(MIDDLE_COL - col, out) - px(MIDDLE_COL - GRIP_COL)


def Z(row, out=0.0):
    return px(MIDDLE_ROW - row, out) - px(MIDDLE_ROW - GRIP_ROW)


def P(col, row, out=0.0):
    return (Y(col, out), Z(row, out))


def pts(points, out=0.0):
    """(col, row, radius in mm) to (y, z, radius)."""
    return [(*P(c, r, out), mm(k)) for c, r, k in points]


REAR, FRONT, MUZZLE = Y(REAR_COL, HALF), Y(683.5, HALF), Y(MUZZLE_COL)
FLOOR, TOP = Z(230, HALF), Z(66, UPPER)
SHEET = mm(1.6)
BORE_Z = Z(144.3)
BARREL = mm(146.0)
BREECH = MUZZLE + BARREL
BOLT_TRAVEL = mm(54.0)
KNOB_Y = Y(555.5)
SIGHT_Z = TOP + mm(7.4)

# published: 295 mm over the folded stock and 548 mm with it out. The picture gives 299 mm for the first
FOLDED, EXTENDED = mm(295.0), mm(548.0)
PIN_COL, PIN_ROW = 35.5, 272.5
STOCK_BACK = Y(11, HALF)
STOCK_SHIFT = MUZZLE + FOLDED - STOCK_BACK
PIN = (0.0, Y(PIN_COL, HALF) + STOCK_SHIFT, Z(PIN_ROW, HALF))
BUTT_TURN = 115.6  # degrees, from lying on the receiver to the shoulder

TRIGGER = P(432.5, 185.5, HALF)
SELECTOR = P(546, 183, HALF)
TAKEDOWN = P(660, 193.5, HALF)
REAR_PIN = P(155, 180.5, HALF)
SCREW = P(659, 112, UPPER)
MAG_CATCH = P(246, 452, mm(8))
MAG_HALF = mm(12.7)
MAG_AT = (0.0, Y(293.5, MAG_HALF), Z(475, MAG_HALF))

SUPPRESSED = mm(545.0) - FOLDED  # how much further forward the suppressor reaches

MAG, SUPPRESSOR = "Mag_MAC10", "Suppressor"
COLLECTIONS = ("Base", MAG, SUPPRESSOR, "Cutters")
ROOT = "mac_10_master"
PREFIX = "MAC10"
made = Maker(PREFIX)
