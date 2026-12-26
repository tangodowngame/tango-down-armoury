import os

from weapon_kit import live
from weapon_kit.frame import Frame
from weapon_kit.maker import Maker
from weapon_kit.mesh import mm_ as mm

WEAPON = "rpk"
REFERENCES = os.path.join(live.main_tree(), "refs", "rpk", "images")
# the folding-stocked RPKS, square to the camera: the same gun but for the hinge
REFERENCE = os.path.join(REFERENCES, "imfdb-05-RPKSN.jpg")
REF_W, REF_H = 1700, 475
MUZZLE_COL, BUTT_COL = 1.0, 1697.0
OVERALL = 1.040

FRAME = Frame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, 1255.0, 175.0)
px, Y, Z, P = FRAME.px, FRAME.Y, FRAME.Z, FRAME.P

MUZZLE_Y = Y(MUZZLE_COL)
BORE_Z = Z(88.3)
GAS_Z = Z(46.5)
BARREL = mm(590)

# No picture shows the gun from the front or above: the receiver is as wide as the AKM's, whose
# width was measured, and the trunnion's bulge and the wood are judged from it.
RECEIVER = mm(18.1)
BULGE = mm(20.4)
CHANNEL = mm(14.2)
WELL = mm(13.2)

REAR = 1326.0  # the receiver's rear face
SELECTOR = P(1225, 100)
TRIGGER = P(1186, 134)
CATCH = P(1100, 172.5)
LEVER = P(835, 20.5)
LEAF = P(857, 11.5)
FRONT_SIGHT_Y = Y(40)
MAG_AT = (0.0, *P(1084.0, 149.0))
CARRIER_TRAVEL = mm(86)

MAG = "Mag_AK762_40"
DRUM = "Mag_AK762_Drum"
COLLECTIONS = ("Base", MAG, DRUM, "Cutters")
ROOT = "rpk_master"
PREFIX = "RPK"
made = Maker(PREFIX)


def pts(points):
    """(col, row, radius in mm) to (y, z, radius)."""
    return [(*P(c, r), mm(k)) for c, r, k in points]


def line(points):
    """(col, radius in mm) to (y, radius)."""
    return [(Y(c), mm(r)) for c, r in points]


def near(at, *points):
    """(mm back, mm up, radius in mm) from the (y, z) point `at`."""
    return [(at[0] + mm(y), at[1] + mm(z), mm(k)) for y, z, k in points]
