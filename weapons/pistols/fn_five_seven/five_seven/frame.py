import os

from weapon_kit import live
from weapon_kit.frame import RightFrame
from weapon_kit.pistol import Maker
from weapon_kit.pistol.magazine import Column
from weapon_kit.pistol.relief import Relief

WEAPON = "fn_five_seven"
REFERENCES = os.path.join(live.main_tree(), "refs", "fn-five-seven", "images")
REFERENCE = os.path.join(REFERENCES, "imfdb-01-FN-Five-seveN.jpg")
LATER_LEFT = os.path.join(REFERENCES, "wp-03-FN5711.jpg")
REF_W, REF_H = 500, 351
MUZZLE_COL, BUTT_COL = 493.9, 8.1
OVERALL = 0.208

FRAME = RightFrame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, 100.0, 225.0)
px, mm, Y, Z, P = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z, FRAME.P
RELIEF = Relief(FRAME)


def outline(pts):
    """(col, row, radius in mm) to (y, z, radius)."""
    return [(*P(c, r), mm(k)) for c, r, k in pts]


BORE_ROW = 46.5
BORE_Z = Z(BORE_ROW)
MUZZLE_Y = Y(492.6)
BARREL = mm(122.0)
BREECH_Y = MUZZLE_Y + BARREL
# where the slide meets the frame, and the picture's columns of the slide's rear shell and port
PARTING = 69.4
BREECH_COL = 206.9  # the breech face, just behind the port's rear edge
TRAVEL = mm(52.0)

# widths follow the later pistol's rear view, scaled so that its grip pads span the published 36 mm
SHELL_HALF, FRONT_HALF = 14.9, 13.85
FRAME_HALF, GUARD_HALF = 15.6, 6.2

TRIGGER_PIN = P(215, 109)
FRONT_PIN = P(314, 104)
MIDDLE_PIN = P(268, 84)
REAR_PINS = (P(22.3, 83), P(70.3, 82.6))
STOP_PIN = P(158, 93)
CATCH_AT = P(172, 176)

COLUMN = Column(Y(160), Y(51), Z(205), 15.5)
MAG_CATCH = (0.0, *CATCH_AT)

MAG = "Mag_20"
COLLECTIONS = ("Base", MAG, "Cutters")
ROOT = "fn57_master"
PREFIX = "FN57"
made = Maker(PREFIX)
magazine = Maker(PREFIX, MAG)
