"""The left side picture, whose bore is already level, mapped into metres."""
import os

from weapon_kit import live
from weapon_kit.frame import Frame
from weapon_kit.maker import Maker, points

WEAPON = "beretta_ar70"
REFERENCES = os.path.join(live.main_tree(), "refs", "beretta-ar70-90", "images")
REFERENCE = os.path.join(REFERENCES, "imfdb-04-AR7090.jpg")
MUZZLE_COL, BUTT_COL = 10.5, 1037.5
OVERALL = 0.998

FRAME = Frame(REFERENCE, 1052, 287, MUZZLE_COL, BUTT_COL, OVERALL, 694.0, 172.0)
px, mm, Y, Z, P = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z, FRAME.P

MUZZLE_Y = Y(MUZZLE_COL)
BORE_Z, GAS_Z = Z(84.7), Z(61.7)

# half widths, solved from a photograph taken from the right, in front and above, by fitting a
# camera to points whose place in the side view is known. Good to 2 or 3 mm.
UPPER, LOWER = mm(24.0), mm(24.6)
GUARD_R = mm(29.0)
HANDLE = mm(14.2)

# the STANAG magazine's catch, 40.5 mm under the bore where the M4's is 38.3: it hangs as low as in the picture
MAG_CATCH = (0.0, Y(576.0), Z(126.4))
BOLT_FACE_Y = MAG_CATCH[1] - mm(53.0)  # as far in front of the catch as the M4's
CARRIER_TRAVEL = mm(72)
# the skeleton stock's hinge pin: folded, its butt then stops level with the receiver's front
HINGE = (-mm(22.5), Y(765.8))

FIXED, SKELETON = "Stock_Fixed", "Stock_Skeleton"
OPTIONS = (SKELETON,)
REPLACES = {SKELETON: FIXED}
MAG = "Mag_STANAG"
COLLECTIONS = ("Base", FIXED, MAG, *OPTIONS, "Cutters")
ROOT = "ar70_master"
PREFIX = "AR70"
made = Maker(PREFIX)


def pts(*rows):
    """(col, row) or (col, row, radius in mm) in the picture to (y, z, radius)."""
    return points(FRAME, [r if len(r) == 3 else (*r, 0.0) for r in rows])


def section(*rows):
    """(half width in mm, row) points up the left side to a whole (x, z) section."""
    half = [(mm(x), Z(r)) for x, r in rows]
    return half + [(-x, z) for x, z in reversed(half) if x > 1e-9]


def capsule(c0, c1, r0, r1):
    r = abs(Z(r1) - Z(r0)) * 499
    return pts((c0, r0, r), (c1, r0, r), (c1, r1, r), (c0, r1, r))
