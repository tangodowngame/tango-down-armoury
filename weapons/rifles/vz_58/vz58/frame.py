"""The right side picture of a vz. 58 P, at the scale of its published length."""
import os

from weapon_kit import live
from weapon_kit.frame import RightFrame
from weapon_kit.maker import Maker
from weapon_kit.mesh import mm_ as mm

WEAPON = "vz_58"
REFERENCES = os.path.join(live.main_tree(), "refs", "vz-58", "images")
REFERENCE = os.path.join(REFERENCES, "imfdb-01-Sa-vz-58-P.jpg")
OVERALL, BARREL = mm(845), mm(390)

K = RightFrame(REFERENCE, 2000, 594, 1997.5, 1.0, OVERALL, 680.0, 232.0)
px, Y, Z, P = K.px, K.Y, K.Z, K.P

MUZZLE_Y, BORE_Z = Y(1997.5), Z(108.7)
BREECH_Y = MUZZLE_Y + BARREL
GAS_Z = Z(61.5)

# No picture shows the rifle from the front or above. The top cover, the upper handguard and the
# charging handle's reach were measured from the field-stripped picture, and the lower handguard's
# width makes up the published 57 mm with that handle; the rest is judged against them.
RECEIVER, CHANNEL, WELL = mm(17.0), mm(13.3), mm(12.9)
COVER = mm(15.0)
HANDLE_REACH = mm(34.0)
GUARD = mm(22.4)

LEAN = 0.083  # the joint between receiver and stock: its foot stands this much further forward
PIN = P(587, 82)
SELECTOR, TRIGGER, CATCH = P(725, 151), P(790, 161), P(905, 161)
HANDLE = P(1111, 54)
LEAF, FRONT_POST = P(1212, 27), P(1949, 46)
MAG_AT = (0.0, *P(909.4, 173))
CARRIER_TRAVEL = mm(96)

# the V's hinge: a point on its axis, and how far the axis' head leans to the rear. It stands 2 to 3 mm
# further back than in the side picture, to make the published folded length
HINGE = (-mm(17.6), *P(529.0, 131))
HINGE_LEAN = 0.0706

FIXED, FOLDING = "Stock_Fixed", "Stock_Folding"
SUPPRESSOR = "Suppressor"
MAG = "Mag_VZ58"
REPLACES = {FOLDING: FIXED}
OPTIONS = (FOLDING, SUPPRESSOR)
COLLECTIONS = ("Base", FIXED, MAG, *OPTIONS, "Cutters")
ROOT = "vz58_master"
PREFIX = "VZ58"
made = Maker(PREFIX)


def pts(points):
    """(col, row, corner radius in mm) to (y, z, radius)."""
    return [(*P(p[0], p[1]), mm(p[2]) if len(p) > 2 else 0.0) for p in points]


def line(points):
    """(col, radius in mm) to (y, radius)."""
    return [(Y(c), mm(r)) for c, r in points]
