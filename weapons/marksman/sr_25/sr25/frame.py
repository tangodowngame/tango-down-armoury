import os

from weapon_kit import live
from weapon_kit.frame import RightFrame
from weapon_kit.maker import Maker
from weapon_kit.mesh import mm_ as mm

WEAPON = "sr_25"
REFERENCES = os.path.join(live.main_tree(), "refs", "sr-25", "images")
REFERENCE = os.path.join(REFERENCES, "imfdb-02-SR25.jpg")  # square to the side, with the suppressor on
OTHER_SIDE = os.path.join(REFERENCES, "wp-01-SR-25-pic02.jpg")
REF_W, REF_H = 4798, 1113
# The rail's slots, 10.008 mm apart, lie 40.1 columns apart. The bare muzzle is not in this picture: it is
# put 508 mm from the bolt's face, and the main picture fitted over this one puts it 12 columns further on.
MUZZLE_COL, BUTT_COL = 4048.0, 34.0
OVERALL = 1.0015

FRAME = RightFrame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, 1290.0, 745.0)
px, Y = FRAME.px, FRAME.Y
BORE_COL, BORE_ROW, TILT = 2110.0, 453.0, 0.0046  # the picture hangs a quarter of a degree out of level
BORE_Z = FRAME.Z(BORE_ROW)


def Z(row, col=1700.0):
    """The height of a row, read level at that column."""
    return BORE_Z + px(BORE_ROW - TILT * (col - BORE_COL) - row)


def P(col, row):
    return Y(col), Z(row, col)


def up(z):
    """mm above the bore."""
    return BORE_Z + mm(z)


MUZZLE_Y, BUTT_Y = Y(MUZZLE_COL), Y(BUTT_COL)
BARREL = mm(508.0)
BOLT_FACE_Y = MUZZLE_Y + BARREL

RAIL_TOP = 33.2  # mm above the bore, one height from the rear sight to the front of the fore-end
SEAM = -18.8     # where the upper receiver meets the lower
UPPER_HALF, WELL_HALF, LOWER_HALF, HUMP_HALF = mm(18.0), mm(18.6), mm(16.6), mm(17.9)
RECEIVER_FRONT = 2060.0
FORE_REAR, FORE_FRONT = 2168.0, 3344.0

MAG_AT = (0.0, Y(1694), up(SEAM))
SCOPE_AT = (0.0, Y(1821), up(RAIL_TOP))
SCOPE_AXIS = 32.4  # above the rail

SCOPE, SUPPRESSOR, MAGAZINE = "Scope_10x", "Suppressor", "Mag_SR25_20"
COLLECTIONS = ("Base", MAGAZINE, SCOPE, SUPPRESSOR, "Cutters")
OPTIONS = (SUPPRESSOR,)
ROOT = "sr25_master"
PREFIX = "SR25"
made = Maker(PREFIX)


def pts(points):
    """(col, row, radius in mm) to (y, z, radius)."""
    return [(*P(c, r), mm(k)) for c, r, k in points]
