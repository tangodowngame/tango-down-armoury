"""The right side picture, levelled on its bore (it leant 0.5 degrees), mapped into metres:

tools/refmeasure.py -- level refs/famas/images/imfdb-01-Famas.jpg --line 1610 261 1920 258.3
    --out refs/famas/levelled.png
"""
import os

from weapon_kit import live
from weapon_kit.frame import RightFrame
from weapon_kit.maker import Maker, points

WEAPON = "famas"
REFERENCES = os.path.join(live.main_tree(), "refs", "famas")
REFERENCE = os.path.join(REFERENCES, "levelled.png")
MUZZLE_COL, BUTT_COL = 1952.0, 25.0
OVERALL = 0.757

FRAME = RightFrame(REFERENCE, 1978, 725, MUZZLE_COL, BUTT_COL, OVERALL, 880.0, 440.0)
px, mm, Y, Z, P = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z, FRAME.P


def pts(*rows):
    """(col, row) or (col, row, radius in mm) in the picture to (y, z, radius)."""
    return points(FRAME, [r if len(r) == 3 else (*r, 0.0) for r in rows])


MUZZLE_Y = Y(MUZZLE_COL)
BORE_Z = Z(275.45)
BARREL = mm(488)
CROWN_Y = Y(1886)
BREECH_Y = CROWN_Y + BARREL

# half widths: no picture is square to the front or the top, so these come from the
# three-quarter views, the magazine and the published calibre
HANDLE_HALF = mm(14.5)
BODY_HALF = mm(21.5)
STOCK_HALF = mm(20.5)
ARM_HALF = mm(22.0)
PLATE_HALF = mm(16.5)
WELL_HALF = mm(13.4)
CAVITY_HALF = mm(14.6)

STOCK_PIN = (630, 340)
HANDLE_PIN = (756, 201)
SIDE_SCREW = (1505, 220)
MAG_CATCH = (0.0, Y(458.5), Z(396))

GUARD, GUARD_G2 = "Guard_F1", "Guard_G2"
SUPPRESSOR, SIGHT = "Suppressor", "Sight_M68"
OPTIONS = (SUPPRESSOR, SIGHT, GUARD_G2)
REPLACES = {GUARD_G2: GUARD}
COLLECTIONS = ("Base", "Mag_25", GUARD, *OPTIONS, "Cutters")
ROOT = "famas_master"
PREFIX = "FAMAS"
made = Maker(PREFIX)


def handle_top(y):
    """The height of the handle's top, which falls towards the muzzle."""
    (y0, z0), (y1, z1) = P(746, 30), P(1556, 53)
    return z0 + (z1 - z0) * (y - y0) / (y1 - y0)
