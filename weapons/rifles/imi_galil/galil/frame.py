"""The right side picture of the short rifle (the SAR), at the scale of its published length."""
import os

from weapon_kit import live
from weapon_kit.frame import RightFrame
from weapon_kit.maker import Maker
from weapon_kit.mesh import mm_ as mm

WEAPON = "imi_galil"
REFERENCES = os.path.join(live.main_tree(), "refs", "imi-galil", "images")
REFERENCE = os.path.join(REFERENCES, "imfdb-06-Galil-SAR.jpg")
OVERALL, BARREL_SAR, BARREL_ARM = mm(850), mm(332), mm(460)

K = RightFrame(REFERENCE, 1000, 325, 997.5, 2.0, OVERALL, 362.0, 160.0)
px, Y, Z, P = K.px, K.Y, K.Z, K.P

BORE_Z, GAS_Z = Z(82), Z(52)
MUZZLE_SAR = Y(997.5)
MUZZLE_ARM = MUZZLE_SAR - (BARREL_ARM - BARREL_SAR)
# the barrel stops inside the flash hider; its breech then stands just ahead of the magazine
BARREL_END = Y(962.0) - MUZZLE_SAR
BREECH_Y = MUZZLE_SAR + BARREL_END + BARREL_SAR
# how far further forward the ARM's gas block stands, from two side pictures of it
BLOCK_AHEAD = px(52.3)

# No picture shows the rifle from the front or above. The receiver is taken to be as wide as the
# milled AK's it was drawn from; the other half widths are judged against it.
RECEIVER, CHANNEL, WELL = mm(18.0), mm(14.2), mm(12.9)
HINGE = (-mm(19.0), Y(286.0))
CARRIER_TRAVEL = mm(86)

SELECTOR, THUMB = P(380, 88.5), P(360, 112.0)
TRIGGER, CATCH = P(407.5, 112.5), P(468.5, 139.5)
APERTURE, NIGHT = P(353.5, 28), P(383, 19)
MAG_AT = (0.0, *P(481.3, 110.0))

FRONT_SAR, FRONT_ARM = "Front_SAR", "Front_ARM"
SUPPRESSOR, SUPPRESSOR_ARM = "Suppressor", "Suppressor_ARM"
MAG = "Mag_Galil35"
REPLACES = {FRONT_ARM: FRONT_SAR}
OPTIONS = (FRONT_ARM, SUPPRESSOR, SUPPRESSOR_ARM)
COLLECTIONS = ("Base", FRONT_SAR, MAG, *OPTIONS, "Cutters")
ROOT = "galil_master"
PREFIX = "GALIL"
made = Maker(PREFIX)


def pts(points):
    """(col, row, corner radius in mm) to (y, z, radius)."""
    return [(*P(p[0], p[1]), mm(p[2]) if len(p) > 2 else 0.0) for p in points]


def line(points):
    """(col, radius in mm) to (y, radius)."""
    return [(Y(c), mm(r)) for c, r in points]
