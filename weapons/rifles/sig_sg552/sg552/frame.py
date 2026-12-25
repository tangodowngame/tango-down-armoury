"""Three right side pictures at one scale. K is the SG 551's, and the master frame; S is the
SG 552's and D the SG 553's, laid over it at the front receiver pin and the bore."""
import os

from weapon_kit import live
from weapon_kit.frame import RightFrame
from weapon_kit.maker import Maker
from weapon_kit.mesh import mm_ as mm

WEAPON = "sig_sg552"
REFERENCES = os.path.join(live.main_tree(), "refs", "sig-sg-550", "images")
REFERENCE_551 = os.path.join(REFERENCES, "imfdb-06-Sig-551.jpg")
REFERENCE_552 = os.path.join(REFERENCES, "imfdb-10-SIG-SG552.jpg")
OVERALL_551, OVERALL_552 = mm(833), mm(733)
BARREL_552 = mm(227)

K = RightFrame(REFERENCE_551, 1400, 369, 1378.5, 20.5, OVERALL_551, 520.0, 213.0)
Y, Z, P = K.Y, K.Z, K.P
FRONT_PIN, REAR_PIN = P(784, 158.5), P(478, 145)
BORE_Z = Z(121)


def _laid(reference, size, mm_per_px, pin_col, bore_row):
    f = RightFrame(reference, *size, size[0], 0.0, mm(mm_per_px * size[0]), 0.0, 0.0)
    f.grip_col = pin_col + FRONT_PIN[0] / f.px(1)
    f.grip_row = bore_row + BORE_Z / f.px(1)
    return f


S = _laid(REFERENCE_552, (850, 256), 0.880, 549.0, 83.0)
D = _laid(None, (1422, 633), 0.5566, 897.0, 214.3)

BUTT_Y = Y(20.5)
MUZZLE_551 = Y(1378.5)
MUZZLE_552 = BUTT_Y - OVERALL_552
BREECH_Y = FRONT_PIN[0]
GAS_Z = Z(83)
SPLIT_Z = Z(121.3)  # where a handguard's halves meet

# half widths: no picture shows the rifle from the front or above, so these are judged from the
# three-quarter pictures, the magazine and the parts that must pass each other
UPPER, LOWER = mm(17.2), mm(17.6)
WELL_TOP = mm(41)
HINGE = (-mm(20.5), Y(443.5))
CARRIER_TRAVEL = mm(100)

MAG_CATCH = (0.0, D.Y(740.6), Z(187.5))

FRONT_552, FRONT_551 = "Front_552", "Front_551"
SUPPRESSOR, SUPPRESSOR_551 = "Suppressor", "Suppressor_551"
MAG = "Mag_SG550"
REPLACES = {FRONT_551: FRONT_552}
OPTIONS = (FRONT_551, SUPPRESSOR, SUPPRESSOR_551)
COLLECTIONS = ("Base", FRONT_552, MAG, *OPTIONS, "Cutters")
ROOT = "sg552_master"
PREFIX = "SG552"
made = Maker(PREFIX)


def pts(points, f=K):
    """(col, row, radius in mm) to (y, z, radius)."""
    return [(*f.P(c, r), mm(k)) for c, r, k in points]
