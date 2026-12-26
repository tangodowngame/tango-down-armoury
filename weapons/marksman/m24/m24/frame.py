import os

from weapon_kit import live
from weapon_kit.frame import RightFrame
from weapon_kit.maker import Maker
from weapon_kit.mesh import mm_ as mm

WEAPON = "m24_sws"
REFERENCES = os.path.join(live.main_tree(), "refs", "m24-sniper-weapon-system", "images")
REFERENCE = os.path.join(REFERENCES, "imfdb-03-M24.jpg")
OTHER_SIDE = os.path.join(REFERENCES, "wp-01-M24-Sniper-Weapon-System.png")
REF_W, REF_H = 1600, 355
MUZZLE_COL, BUTT_COL = 1565.5, 40.0
OVERALL = 1.092  # with the butt pad where the picture has it, which is nearly in

FRAME = RightFrame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, 368.0, 225.0)
px, Y, Z, P = FRAME.px, FRAME.Y, FRAME.Z, FRAME.P

BORE_ROW = 131.5
BORE_Z = Z(BORE_ROW)
MUZZLE_Y, BUTT_Y = Y(MUZZLE_COL), Y(BUTT_COL)
BARREL = mm(610)  # from the bolt's face, as it is measured
BREECH_Y = MUZZLE_Y + BARREL

RECEIVER = mm(17.2)  # its radius
BASE_TOP = Z(100.5)
SCOPE_AT = (0.0, Y(625.5), BASE_TOP)  # midway between the rings
SCOPE_ROW = 71.3

BOLT_TURN, BOLT_TRAVEL = 80.0, mm(108)
PAD_OUT = mm(57)  # how far the butt pad winds out from where it is shown
PAD_SLOPE = 6.5  # degrees: it moves square to the butt's end, so down as it goes back

SCOPE = "Scope_10x"
COLLECTIONS = ("Base", SCOPE, "Cutters")
ROOT = "m24_master"
PREFIX = "M24"
made = Maker(PREFIX)


def pts(points):
    """(col, row, radius in mm) to (y, z, radius)."""
    return [(*P(c, r), mm(k)) for c, r, k in points]


def pixels(y, z):
    f = FRAME
    return f.grip_col - y / f.px(1), f.grip_row - z / f.px(1)
