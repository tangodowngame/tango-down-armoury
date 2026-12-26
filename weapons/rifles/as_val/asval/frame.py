import os

from weapon_kit.frame import RightFrame
from weapon_kit.maker import Maker
from weapon_kit.mesh import mm_ as mm
from weapon_kit.val import sizes

WEAPON = "as_val"
# The Val's outline comes from the one picture of a whole Val, set on the shared frame by its muzzle
# and bore; the stock's details from a picture of the later ASM, set on it by the receiver's rear.
REFERENCE = os.path.join(sizes.REFERENCES, "imfdb-01-AS-Val.jpg")
OVERALL = 0.875
_MUZZLE, _BUTT, _BORE = 774.0, 18.5, 47.3
_PX = OVERALL / (_MUZZLE - _BUTT)
FRAME = RightFrame(REFERENCE, 816, 226, _MUZZLE, _BUTT, OVERALL, _MUZZLE + sizes.MUZZLE_Y / _PX,
                   _BORE + sizes.BORE_Z / _PX)
px, Y, Z, P = FRAME.px, FRAME.Y, FRAME.Z, FRAME.P

HINGE_X, HINGE_Y = mm(18.6), Y(222.5)

SCOPE = "Scope_PSO1"
MAG = "Mag_AsVal20"
COLLECTIONS = ("Base", MAG, SCOPE, "Cutters")
OPTIONS = (SCOPE,)
ROOT = "as_val_master"
PREFIX = "ASVAL"
made = Maker(PREFIX)


def pts(points):
    """(col, row, corner radius in mm) in the Val's picture to (y, z, radius)."""
    return [(*P(p[0], p[1]), mm(p[2]) if len(p) > 2 else 0.0) for p in points]
