import os

from weapon_kit import live
from weapon_kit.frame import RightFrame
from weapon_kit.maker import Maker
from weapon_kit.mesh import mm_ as mm

WEAPON = "zastava_m70"
REFERENCES = os.path.join(live.main_tree(), "refs", "zastava-m70-assault-rifle", "images")
PICTURE = os.path.join(REFERENCES, "wp-01-M70AB2.jpg")
SISTER = os.path.join(REFERENCES, "wp-04-M70AB3.jpg")
# Columns and rows in this package are millimetres on the squared up picture (picture.py): the
# selector's axle is at column 300 and the bore at row 100. Its pixels are half that.
REFERENCE = live.out(WEAPON, "picture", "squared.png")
REF_W, REF_H = 1860, 680
MUZZLE_COL, BUTT_COL = 897.0, -0.4

FRAME = RightFrame(REFERENCE, REF_W, REF_H, 2 * MUZZLE_COL, 2 * BUTT_COL, mm(MUZZLE_COL - BUTT_COL), 528.0, 276.0)


def Y(col):
    return FRAME.Y(2 * col)


def Z(row):
    return FRAME.Z(2 * row)


def P(col, row):
    return Y(col), Z(row)


BORE_Z = Z(100)
GAS_Z = Z(74.7)
CROWN = 880.0  # the barrel's end, inside the slanted muzzle piece
BARREL = mm(415)

# No picture shows the rifle from the front or above. The receiver is as wide as the AKM's, whose
# width was measured, and the stock's from how far its far arm stands behind its near one.
RECEIVER = mm(18.1)
BULGE = mm(20.2)
CHANNEL = mm(14.2)
WELL = mm(13.2)

SELECTOR = P(300, 104.2)
TRIGGER = P(323.3, 124.9)
CATCH = P(374.7, 149.1)
LEAF = P(503.5, 53.0)
LEVER = P(520, 58)
SIGHT_PIVOT = P(740.5, 81.7)
FRONT_SIGHT_Y = Y(853.6)
MAG_AT = (0.0, *P(384.3, 134.6))
CARRIER_TRAVEL = mm(86)

HINGE = P(264.5, 116.5)
PLATE = P(31.2, 126.0)

MAG = "Mag_AK762"
COLLECTIONS = ("Base", MAG, "Cutters")
ROOT = "m70_master"
PREFIX = "M70"
made = Maker(PREFIX)


def pts(points):
    """(col, row, radius in mm) to (y, z, radius)."""
    return [(*P(c, r), mm(k)) for c, r, k in points]


def line(points):
    """(col, radius in mm) to (y, radius)."""
    return [(Y(c), mm(r)) for c, r in points]


def wood(table):
    """(col, foot row, top row, half width, foot radius, top radius) for a handguard's sections."""
    return [(Y(c), mm(half), Z(foot), Z(top), mm(rf), mm(rt)) for c, foot, top, half, rf, rt in table]
