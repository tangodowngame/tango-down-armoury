import os

from weapon_kit import live
from weapon_kit.frame import RightFrame
from weapon_kit.maker import Maker
from weapon_kit.mesh import mm_ as mm

WEAPON = "barrett_m82"
REFERENCES = os.path.join(live.main_tree(), "refs", "barrett-m82", "images")
REFERENCE = os.path.join(REFERENCES, "imfdb-03-M82a1.jpg")
OTHER_SIDE = os.path.join(REFERENCES, "wp-01-Barrett-M82A1-Independence-Day-2017-IZE-048-white.jpg")
REF_W, REF_H = 2000, 548
MUZZLE_COL, BUTT_COL = 1998.5, 1.0
OVERALL = 1.448

FRAME = RightFrame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, 455.0, 285.0)
px, Y, Z, P = FRAME.px, FRAME.Y, FRAME.Z, FRAME.P

BORE_ROW = 153.0
BORE_Z = Z(BORE_ROW)
MUZZLE_Y, BUTT_Y = Y(MUZZLE_COL), Y(BUTT_COL)
BRAKE_COL = 1858.0  # the seam where the barrel enters the brake
BARREL = mm(737)
BREECH_Y = Y(BRAKE_COL) + BARREL
RECOIL, BOLT_TRAVEL = mm(25.0), mm(175.0)

# half the receiver's outside section from the middle to the lip, (x in mm, row). The upper is one sheet folded over the barrel; the
# lower is a trough that stands inside its lips.
UPPER = [(15.5, 113.2), (29.5, 151.5), (29.5, 168.5)]
LOWER = [(19.6, 192.6), (26.4, 170.5), (26.4, 163.5)]
SHEET = 2.6
FOOT = 115.0  # the row, inside the sheet, that everything standing on its top goes down to
REAR_COL, FRONT_COL = 48.0, 1325.5
WELL_HALF = 27.6

RAIL_TOP = Z(72.0)
SCOPE_AT = (0.0, Y(646.0), RAIL_TOP)
MAG_AT = (0.0, *P(594.5, 275.0))

SCOPE, MAGAZINE = "Scope_10x", "Mag_M82_10"
COLLECTIONS = ("Base", MAGAZINE, SCOPE, "Cutters")
ROOT = "m82_master"
PREFIX = "M82"
made = Maker(PREFIX)


def pts(points):
    """(col, row, radius in mm) to (y, z, radius)."""
    return [(*P(c, r), mm(k)) for c, r, k in points]
