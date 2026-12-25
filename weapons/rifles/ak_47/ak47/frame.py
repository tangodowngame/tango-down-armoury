import os

from weapon_kit import live
from weapon_kit.ak import SCALE
from weapon_kit.frame import RightFrame
from weapon_kit.maker import Maker
from weapon_kit.mesh import mm_ as mm

WEAPON = "ak_47"
REFERENCES = os.path.join(live.main_tree(), "refs", "ak-47", "images")
REFERENCE = os.path.join(REFERENCES, "imfdb-06-Ak-54.jpg")
REF_W, REF_H = 2000, 586
MUZZLE_COL, BUTT_COL = 1999.0, 1.0
OVERALL = 0.880

FRAME = RightFrame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, 600.0, 208.0)
px, Y, Z, P = FRAME.px, FRAME.Y, FRAME.Z, FRAME.P
assert abs(FRAME.mm_per_px - SCALE) < 1e-4

MUZZLE_Y = Y(MUZZLE_COL)
BORE_Z = Z(121.5)
GAS_Z = Z(64.0)
BARREL = mm(415)

# No picture shows the rifle from the front or above. The receiver is as wide as the AKM's,
# whose width was measured; the rest is judged from it.
RECEIVER = mm(18.1)
CHANNEL = mm(14.2)
WELL = mm(13.2)

LEAN = 0.14  # the butt joint and the butt plate both lean by this
SELECTOR = P(682, 131)
TRIGGER = P(735, 178)
CATCH = P(851.5, 233)
LEAF = P(1190, 17.5)
FRONT_SIGHT_Y = Y(1944)
MAG_AT = (0.0, *P(873.5, 200.0))
CARRIER_TRAVEL = mm(86)

SLAB = "Mag_AK762_Slab"
MAG = "Mag_AK762"
COLLECTIONS = ("Base", MAG, SLAB, "Cutters")
ROOT = "ak47_master"
PREFIX = "AK47"
made = Maker(PREFIX)


def pts(points):
    """(col, row, radius in mm) to (y, z, radius)."""
    return [(*P(c, r), mm(k)) for c, r, k in points]


def line(points):
    """(col, radius in mm) to (y, radius)."""
    return [(Y(c), mm(r)) for c, r in points]
