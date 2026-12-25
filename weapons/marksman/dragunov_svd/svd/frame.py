import os

from weapon_kit import live
from weapon_kit.frame import RightFrame
from weapon_kit.maker import Maker
from weapon_kit.mesh import mm_ as mm

WEAPON = "dragunov_svd"
REFERENCES = os.path.join(live.main_tree(), "refs", "svd-rifle", "images")
REFERENCE = os.path.join(REFERENCES, "imfdb-04-SVD-No-25587-PSO-1.jpg")
REF_W, REF_H = 2000, 376
MUZZLE_COL, BUTT_COL = 1998.0, 2.5
OVERALL = 1.225

FRAME = RightFrame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, 455.0, 265.0)
px, Y, Z, P = FRAME.px, FRAME.Y, FRAME.Z, FRAME.P

MUZZLE_Y, BUTT_Y = Y(MUZZLE_COL), Y(BUTT_COL)
BORE_Z = Z(169.2)
GAS_Z = Z(137.3)
SIGHT_Z = Z(104)
BARREL = mm(620)
BREECH_Y = Y(861)

# Half widths. No picture shows the rifle from the front or above, so these come from what must
# fit inside (two staggered 14.5 mm rims) and from the three-quarter pictures.
RECEIVER = mm(16.6)
COVER = mm(16.2)
CHANNEL = mm(13.6)
WELL = mm(14.3)

RECEIVER_TOP, RECEIVER_FRONT = 173.3, 886.5
MAG_AT = (0.0, *P(685.4, 231.4))
CARRIER_TRAVEL = mm(94)  # as far as the port lets the handle go

RAIL_COLS = (565.0, 748.5)
RAIL_AT = (0.0, *P(638, 203))
SCOPE = "Scope_PSO1"
COLLECTIONS = ("Base", "Mag_SVD10", SCOPE, "Cutters")
ROOT = "svd_master"
PREFIX = "SVD"
made = Maker(PREFIX)


def pts(points):
    """(col, row, radius in mm) to (y, z, radius)."""
    return [(*P(c, r), mm(k)) for c, r, k in points]


def crop(col, row, scale):
    """A reader for points taken off an enlargement of the picture whose corner is (col, row)."""
    def read(points):
        return [(col + p[0] / scale, row + p[1] / scale, *p[2:]) for p in points]
    return read


REAR = crop(395, 115, 5.5)
MIDDLE = crop(380, 90, 3)
STOCK = crop(0, 100, 3)
GUARD = crop(860, 80, 3)
FRONT = crop(1330, 70, 2.8)
