import math
import os

from weapon_kit import live
from weapon_kit.ak.folding_stock import FoldingStock
from weapon_kit.frame import RightFrame
from weapon_kit.maker import Maker
from weapon_kit.mesh import mm_ as mm

WEAPON = "ak_103"
REFERENCES = os.path.join(live.main_tree(), "refs", "ak-103", "images")
# square to the camera; its stock is of the later pattern, whose outline is the first one's to a pixel
REFERENCE = os.path.join(REFERENCES, "imfdb-02-AK-103.jpg")
SISTER = os.path.join(REFERENCES, "imfdb-01-AK103.jpg")
REF_W, REF_H = 1805, 515
MUZZLE_COL, BUTT_COL = 1796.0, 8.0
OVERALL = 0.943

FRAME = RightFrame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, 530.0, 215.0)
px, Y, Z, P = FRAME.px, FRAME.Y, FRAME.Z, FRAME.P

BORE_Z = Z(109.5)
GAS_Z = Z(62.5)
CROWN = 1707.0  # the barrel's end, inside the brake
BARREL = mm(415)

# No picture shows the rifle from the front or above. The receiver is as wide as the AKM's, whose
# width was measured; the plastic is judged from it.
RECEIVER = mm(18.1)
CHANNEL = mm(14.2)
WELL = mm(13.2)

REAR, FRONT = 466.0, 958.5
SELECTOR = P(577.5, 132)
TRIGGER = P(624, 169)
CATCH = P(726, 212.5)
LEAF = P(1004, 27)
LEVER = P(1030, 34)
FRONT_SIGHT_Y = Y(1620)
MAG_AT = (0.0, *P(751.4, 183))
CARRIER_TRAVEL = mm(86)

# the pin the stock folds on, leaning back at the top, so that the folded stock lies along the receiver
LEAN = math.radians(4.7)
HINGE = (mm(22.8), *P(466, 147))
STOCK = FoldingStock(FRAME, RECEIVER, HINGE, LEAN)
HINGE_AXIS = STOCK.axis
RAIL = (592.0, 772.0, 138.0)  # the sight rail on the left: its ends and middle row

MAG = "Mag_AK762_Plastic"
COLLECTIONS = ("Base", MAG, "Cutters")
ROOT = "ak_103_master"
PREFIX = "AK103"
made = Maker(PREFIX)


def pts(points):
    """(col, row, radius in mm) to (y, z, radius)."""
    return [(*P(c, r), mm(k)) for c, r, k in points]


def line(points):
    """(col, radius in mm) to (y, radius)."""
    return [(Y(c), mm(r)) for c, r in points]


def sections(table):
    """(col, foot row, top row, half width, foot radius, top radius) for a handguard's sections."""
    return [(Y(c), mm(half), Z(foot), Z(top), mm(rf), mm(rt)) for c, foot, top, half, rf, rt in table]
