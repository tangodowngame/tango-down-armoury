import os

from weapon_kit import live
from weapon_kit.frame import Frame
from weapon_kit.pistol import Maker
from weapon_kit.pistol.magazine import Column
from weapon_kit.pistol.relief import Relief

WEAPON = "hk_mk23"
REFERENCES = os.path.join(live.main_tree(), "refs", "heckler-koch-mark-23", "images")
REFERENCE = os.path.join(REFERENCES, "imfdb-01-Mk23.jpg")
SUPPRESSED = os.path.join(REFERENCES, "imfdb-02-H-KMk23ModwKnightsSuppressor.jpg")
REF_W, REF_H = 700, 438
MUZZLE_COL, BUTT_COL = 7.3, 692.3
OVERALL = 0.24511

FRAME = Frame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, 600.0, 205.0)
px, mm, Y, Z, P = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z, FRAME.P
RELIEF = Relief(FRAME)


def outline(pts):
    """(col, row, radius in mm) to (y, z, radius)."""
    return [(*P(c, r), mm(k)) for c, r, k in pts]


BORE_ROW, ROD_ROW = 68.2, 99.5
BORE_Z, ROD_Z = Z(BORE_ROW), Z(ROD_ROW)
BARREL = mm(149.1)
MUZZLE_Y = Y(MUZZLE_COL)
BREECH_Y = MUZZLE_Y + BARREL
NOSE_COL = 45.5

# no square front or top view was found: only the 39.1 mm over the levers is published
WIDTH = mm(39.1)
SLIDE_HALF, PANEL_HALF = 14.5, 12.2
FRAME_HALF, DUST_HALF, GRIP_HALF, GUARD_HALF = 15.2, 13.4, 16.2, 6.4

HAMMER_PIN = P(633, 127)
SAFETY_PIN = P(631, 122)
DECOCKER_PIN = P(598, 143)
SLIDE_STOP_PIN = P(382, 124.5)
TRIGGER_PIN = P(420, 141)
CATCH_PIN = P(479, 217)

COLUMN = Column(Y(541), Y(646), Z(403), 17.6)
MAG_CATCH = (0.0, *P(490, 243))

MAG, SUPPRESSOR = "Mag_12", "Suppressor"
COLLECTIONS = ("Base", MAG, SUPPRESSOR, "Cutters")
ROOT = "mk23_master"
PREFIX = "MK23"
made = Maker(PREFIX)
magazine = Maker(PREFIX, MAG)
