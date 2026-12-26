"""The two guns' common sizes, traced from a right side picture of a VSS. Columns and rows are that
picture's; the origin is where the trigger hand holds either gun. The picture was taken from close
by, so its ends are where the muzzle's and butt's middles stand, not their near edges."""
import os

from .. import live
from ..frame import RightFrame
from ..mesh import mm_ as mm

REFERENCES = os.path.join(live.main_tree(), "refs", "as-val", "images")
REFERENCE = os.path.join(REFERENCES, "imfdb-03-Vss1.jpg")
FRAME = RightFrame(REFERENCE, 2558, 876, 2478.0, 64.0, 0.894, 901.0, 555.0)
px, Y, Z, P = FRAME.px, FRAME.Y, FRAME.Z, FRAME.P

MUZZLE_Y = Y(2478)
BORE_Z = Z(390)
BARREL = mm(200)
BREECH_Y = Y(1360)

# Half widths. No picture shows either gun from the front or above square on, so these come from
# what must fit inside (two columns of 11.35 mm rims) and from the three-quarter pictures.
RIGHT, LEFT = mm(16.0), mm(16.8)  # the receiver behind the magazine well, and its whole left side
WELL_RIGHT = mm(16.9)
COVER = mm(15.3)
CHANNEL = mm(12.9)
WELL = mm(13.9)

# the magazine goes in along a line that leans this far from upright; its back edge leaves the well
# at MAG_AT
MAG_TILT = 11.0
MAG_AT = (0.0, *P(1193, 541))
WELL_DEPTH = (-mm(0.4), mm(61.2))

RAIL_COLS = (1030.0, 1343.0)
RAIL_AT = (LEFT, *P(1150, 422))  # the middle of the scope's clamp, at the rail's root
CARRIER_TRAVEL = mm(85)  # for posing, judged from the port's length
SAFETY_PIVOT = P(995, 425)
SAFETY_OFF = 14.0  # for posing: degrees about X that open the cocking handle's slot
TRIGGER_PIVOT = P(1046, 430)
CATCH_PIVOT = P(1167, 508)
LEAF_PIVOT = P(1779, 310)


def pts(points):
    """(col, row, corner radius in mm) to (y, z, radius)."""
    return [(*P(p[0], p[1]), mm(p[2]) if len(p) > 2 else 0.0) for p in points]
