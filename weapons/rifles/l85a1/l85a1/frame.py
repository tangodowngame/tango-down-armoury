"""The right side picture, whose bore is already level, mapped into metres."""
import os

from weapon_kit import live
from weapon_kit.frame import RightFrame
from weapon_kit.maker import Maker, points

WEAPON = "l85a1"
REFERENCES = os.path.join(live.main_tree(), "refs", "sa80")
REFERENCE = os.path.join(REFERENCES, "images", "imfdb-01-Sa80-l85a1.jpg")
MUZZLE_COL, BUTT_COL = 1998.0, 1.0
OVERALL = 0.785

FRAME = RightFrame(REFERENCE, 2000, 754, MUZZLE_COL, BUTT_COL, OVERALL, 905.0, 470.0)
px, mm, Y, Z, P = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z, FRAME.P

MUZZLE_Y = Y(MUZZLE_COL)
BORE_Z = Z(250)
BARREL = mm(518)

# half widths. No picture is square to the front or the top: these are judged from the oblique
# views of the A2, which has the same receiver, and from the magazine that has to fit inside
UPPER_HALF = mm(16.2)
BAND_HALF = mm(16.1)
FLANGE_HALF = mm(17.9)
WELL_HALF = mm(15.9)
WELL_IN = mm(13.5)
GUARD_HALF = mm(25.0)

# the magazine hangs 4 to 6 mm higher than in the traced picture: the three side pictures
# disagree about it by 20 mm, and this is the middle of them
MAG_CATCH = (0.0, Y(553) + mm(14.7), Z(735) + mm(141.7))
CARRIER_TRAVEL = mm(85)
COVER_HINGE = (-mm(19.6), Z(251))
SIGHT_ROW = 25.0

IRONS, SUSAT = "Sight_Irons", "Sight_SUSAT"
OPTIONS = (SUSAT,)
REPLACES = {SUSAT: IRONS}
COLLECTIONS = ("Base", "Mag_STANAG", IRONS, *OPTIONS, "Cutters")
ROOT = "l85a1_master"
PREFIX = "L85A1"
made = Maker(PREFIX)


def pts(*rows):
    """(col, row) or (col, row, radius in mm) in the picture to (y, z, radius)."""
    return points(FRAME, [r if len(r) == 3 else (*r, 0.0) for r in rows])


def section(*rows):
    """(half width in mm, row) points up the left side to a whole (x, z) section."""
    half = [(mm(x), Z(r)) for x, r in rows]
    return half + [(-x, z) for x, z in reversed(half)]


def capsule(c0, c1, r0, r1):
    r = abs(Z(r1) - Z(r0)) * 499
    return pts((c0, r0, r), (c1, r0, r), (c1, r1, r), (c0, r1, r))
