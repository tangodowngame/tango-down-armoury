import math
import os

from weapon_kit import live
from weapon_kit.ak.folding_stock import FoldingStock
from weapon_kit.frame import RightFrame
from weapon_kit.maker import Maker
from weapon_kit.mesh import mm_ as mm

WEAPON = "saiga_12"
REFERENCES = os.path.join(live.main_tree(), "refs", "saiga-12", "images")
REFERENCE = os.path.join(REFERENCES, "imfdb-05-Saiga-12K.jpg")  # square to the camera
LEFT = os.path.join(REFERENCES, "wp-01-Saiga-12K.jpg")
REF_W, REF_H = 1722, 425
MUZZLE_COL, BUTT_COL = 1704.6, 20.8
OVERALL = 0.910

FRAME = RightFrame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, 540.0, 200.0)
px, Y, Z, P = FRAME.px, FRAME.Y, FRAME.Z, FRAME.P

BORE_Z = Z(93.0)
GAS_Z = Z(43.5)
BARREL = mm(430)
CROWN = 1702.0

# No picture shows the gun from the front or above. The receiver is as wide as the AK-103's, and its front half
# stands a little wider on the right, where the side picture shows a step; the plastic is judged from it and from the 12 gauge shell.
RECEIVER = mm(18.1)
FRONT_HALF = mm(19.6)
CHANNEL = mm(14.2)
WELL = mm(13.4)

REAR, FRONT = 461.7, 943.4
SELECTOR = P(570, 118)
TRIGGER = P(615.5, 149.5)
CATCH = P(736, 159)
MAG_AT = (0.0, *P(754.6, 152.4))
REAR_SIGHT = P(923, 14)
FRONT_SIGHT = P(1309.4, 16)
CARRIER_TRAVEL = mm(86)

# the AK-103's picture laid over this one by the trigger's pin, for the parts the two guns share
_A = (0.943 * 1000.0 / 1788.0) / 1000.0  # metres a pixel in it


def _over(y, z):
    return RightFrame("", 1805, 515, 1796.0, 8.0, 0.943, 624.0 + y / _A, 169.0 + z / _A)


AK = _over(*TRIGGER)
AK_GRIP = _over(TRIGGER[0] + mm(0.8), TRIGGER[1] + mm(0.7))

# the pin stands a little ahead of the receiver's rear corner, and leans so that the catch in the butt meets the
# hook at the receiver's front
AHEAD = 9.8
LEAN = math.radians(3.1)
HINGE = (mm(22.8), *P(471, 128))
STOCK = FoldingStock(AK, RECEIVER, HINGE, LEAN, lugs=(mm(7.4), mm(18.5)), ahead=AHEAD, droop=-1.4,
                     length=0.984, sides=(-1,), groove=((79, 196.5), (278, 163.3)), ribs=mm(0.6), hole=mm(1.9))
HOOK = P(906, 124.4)
HOOK_TIP = P(893, 124.4)

MAG = "Mag_Saiga12"
COLLECTIONS = ("Base", MAG, "Cutters")
ROOT = "saiga_12_master"
PREFIX = "SAIGA12"
made = Maker(PREFIX)


def folded(p):
    """Where a point (y, z) of the opened stock's middle line stands with the stock folded, and the other way
    round: half a turn about the pin."""
    a, b = STOCK.axis[1:]
    y, z = p[0] - HINGE[1], p[1] - HINGE[2]
    along = 2 * (y * a + z * b)
    return HINGE[1] + along * a - y, HINGE[2] + along * b - z


def pts(points):
    """(col, row, radius in mm) to (y, z, radius)."""
    return [(*P(c, r), mm(k)) for c, r, k in points]


def line(points):
    """(col, radius in mm) to (y, radius)."""
    return [(Y(c), mm(r)) for c, r in points]


def curve(points, steps=4):
    """A smooth line through (col, row, ...) points."""
    ends = [points[0], *points, points[-1]]
    out = []
    for a, b, c, d in zip(ends, ends[1:], ends[2:], ends[3:]):
        for k in range(steps):
            t = k / steps
            out.append(tuple(0.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3)
                             for p, q, r, s in zip(a, b, c, d)))
    return out + [tuple(points[-1])]
