"""Where the Groza's shapes come from. The body is read from the right side picture of a 9x39 rifle, which wears a
grenade launcher; the front with the foregrip is read from a picture of its 7.62 mm sister and set on the body by
the carry handle's front face, which both pictures show."""
import os

from weapon_kit import live
from weapon_kit.frame import RightFrame
from weapon_kit.maker import Maker
from weapon_kit.mesh import mm_ as mm

WEAPON = "ots_14_groza"
REFERENCES = os.path.join(live.main_tree(), "refs", "ots-14-groza", "images")
REFERENCE = os.path.join(REFERENCES, "imfdb-08-OTs-14-Groza.jpg")
SISTER = os.path.join(REFERENCES, "imfdb-02-OTs-14-1A-01.jpg")
REF_W, REF_H = 2164, 1084
BUTT_COL, POST_COL = 101.0, 1504.0
SISTER_BUTT, SISTER_POST, SISTER_FRONT = 37.0, 785.0, 977.0
K = (POST_COL - BUTT_COL) / (SISTER_POST - SISTER_BUTT)  # the sister's pixels to the first picture's
# the published 565 mm of the version with the foregrip sets the scale
FRONT_COL = POST_COL + (SISTER_FRONT - SISTER_POST) * K
OVERALL = 0.565

FRAME = RightFrame(REFERENCE, REF_W, REF_H, FRONT_COL, BUTT_COL, OVERALL, 1170.0, 560.0)
Y, Z = FRAME.Y, FRAME.Z
DROOP, DROOP_FROM = 0.0157, 1000.0  # the picture's front half hangs 0.9 degrees below its receiver

BORE = 417.0
SISTER_BORE = 176.5
BORE_Z = Z(BORE)
FOOT, SISTER_FOOT = 497.0, 216.0  # the body's underside in each picture
MUZZLE = 1661.0  # from the published 500 mm of the version with a bare barrel
BARREL = mm(240)

RECEIVER, BODY = mm(18.1), mm(19.6)  # half widths; the receiver's is the AKM's, which was measured
WELL = mm(13.7)
CHANNEL = mm(14.2)

FOREGRIP, SUPPRESSOR, MAG = "Front_Foregrip", "Muzzle_Suppressor", "Mag_Groza20"
COLLECTIONS = ("Base", FOREGRIP, SUPPRESSOR, MAG, "Cutters")
OPTIONS = (SUPPRESSOR,)
ROOT = "ots_14_groza_master"
PREFIX = "GROZA"
made = Maker(PREFIX)


def P(col, row):
    """A point of the body's picture, its front half levelled."""
    return FRAME.P(col, row - DROOP * max(0.0, col - DROOP_FROM))


def Q(col, row):
    """A point of the sister's picture ahead of the body, from the bore."""
    return Y(POST_COL + (col - SISTER_POST) * K), Z(BORE + (row - SISTER_BORE) * K)


def U(col, row):
    """The same under the body, from the body's underside."""
    return Y(POST_COL + (col - SISTER_POST) * K), Z(FOOT + (row - SISTER_FOOT) * K)


def R(col, row):
    """The same at the butt."""
    return Y(BUTT_COL + (col - SISTER_BUTT) * K), Z(391 + (row - 168) * K)


def pts(points, at=P):
    """(col, row, radius in mm) to (y, z, radius)."""
    return [(*at(c, r), mm(k)) for c, r, k in points]


SELECTOR = P(355, 430)
TRIGGER = U(702, 210)
CATCH = P(595, 581)
MAG_AT = (0.0, *P(639.4, 506))
SIGHT = P(961, 167)
CARRIER_TRAVEL = mm(82)
