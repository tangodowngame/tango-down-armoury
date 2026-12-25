"""Three side pictures at one scale. K is the G36K's left side, and the master frame; C and R are
the G36C's left and right sides, laid over it at the bore and the receiver's rear edge."""
import os

from weapon_kit import live
from weapon_kit.frame import Frame, RightFrame
from weapon_kit.maker import Maker
from weapon_kit.mesh import mm_ as mm

WEAPON = "hk_g36"
REFERENCES = os.path.join(live.main_tree(), "refs", "heckler-koch-g36", "images")
REFERENCE = os.path.join(REFERENCES, "imfdb-09-G36K-with-STANAG-mag-adaptor.jpg")
REF_W, REF_H = 3362, 1194
OVERALL = 0.860

K = Frame(REFERENCE, REF_W, REF_H, 28.0, 3322.0, OVERALL, 2150.0, 640.0)
BORE_Z = K.Z(418)
REAR_Y = K.Y(2314)
WELL_PIN = K.P(1820, 585)


def _laid(kind, size, muzzle, butt, mm_per_px, landmark, to):
    f = kind(None, *size, muzzle, butt, mm(mm_per_px * abs(butt - muzzle)), 0.0, 0.0)
    f.grip_col = landmark[0] - f.SIDE * to[0] / f.px(1)
    f.grip_row = landmark[1] + to[1] / f.px(1)
    return f


C = _laid(Frame, (2305, 898), 8.0, 2302.0, 0.3162, (1537, 274), (REAR_Y, BORE_Z))
R = _laid(RightFrame, (2000, 750), 1917.0, 74.0, 0.3936, (1014, 238), (WELL_PIN[0], BORE_Z))

MUZZLE_K, MUZZLE_C = K.Y(28), C.Y(8)
BARREL_K, BARREL_C = mm(318), mm(228)
BREECH_Y = K.Y(1461)

# half widths: no picture shows the gun from the front or above, so these are judged from the
# three-quarter pictures and made to add up to the published 64 mm
BODY = mm(21.0)
WELL = mm(19.6)
HINGE_X, HINGE_R = mm(21.8), mm(10.0)
HINGE_Y = R.Y(686)

MAG_CATCH = (0.0, *C.P(1076, 512))
CARRIER_TRAVEL = mm(92)

FRONT_K, HANDLE_K, STOCK_K = "Front_K", "Handle_K", "Stock_K"
FRONT_C, HANDLE_C, STOCK_C = "Front_C", "Handle_C", "Stock_C"
SUPPRESSOR, SUPPRESSOR_C = "Suppressor", "Suppressor_C"
REPLACES = {FRONT_C: FRONT_K, HANDLE_C: HANDLE_K, STOCK_C: STOCK_K}
OPTIONS = (FRONT_C, HANDLE_C, STOCK_C, SUPPRESSOR, SUPPRESSOR_C)
COLLECTIONS = ("Base", FRONT_K, HANDLE_K, STOCK_K, "Mag_G36", *OPTIONS, "Cutters")
ROOT = "g36_master"
PREFIX = "G36"
made = Maker(PREFIX)


def pts(f, points):
    """(col, row, radius in mm) to (y, z, radius)."""
    return [(*f.P(c, r), mm(k)) for c, r, k in points]
