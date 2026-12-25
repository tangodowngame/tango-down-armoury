"""Three side pictures at one scale. K is the levelled right side of a Para at 3545 px, which has the
same receiver, and is the master frame; S is the stock and L the left side, laid over K at the
receiver's lower rear pin. The published 1035 mm is spread over K by three pictures of long guns."""
import os

from magazines import m249_200
from weapon_kit import live
from weapon_kit.frame import Frame, RightFrame
from weapon_kit.maker import Maker, points
from weapon_kit.mesh import mm_ as mm

WEAPON = "m249_saw"
IMAGES = os.path.join(live.main_tree(), "refs", "m249-light-machine-gun", "images")
WHOLE_GUN = (os.path.join(IMAGES, "wp-04-M249-Automatic-Rifle.jpg"), -13.0)
OVERALL = 1.035
MUZZLE, BUTT = 3995.0, -260.0
K = RightFrame(None, 3545, 1707, MUZZLE, BUTT, OVERALL, 1130.0, 960.0)
REAR_PIN = (833.0, 777.0)


def _laid(kind, scale, landmark, size=(0, 0), reference=None):
    """A picture whose pixel is `scale` of K's, with its rear pin on K's."""
    f = kind(reference, *size, 0.0, 1000.0, scale * K.mm_per_px, 0.0, 0.0)
    y, z = K.P(*REAR_PIN)
    f.grip_col = landmark[0] - f.SIDE * y / f.px(1)
    f.grip_row = landmark[1] + z / f.px(1)
    return f


S = _laid(RightFrame, 3.47, (362.0, 288.0), (1280, 549), "levelled")
L = _laid(Frame, 4.914, (562.0, 148.0))
BORE = 546.0
BORE_Z = K.Z(BORE)
BREECH, BARREL = K.Y(MUZZLE) + mm(521), mm(521)

# Half widths. No picture shows the gun from the front or above: these are judged.
BODY = mm(21.5)
COVER = mm(24.5)
HOUSING = mm(17.5)
GUARD = mm(31.0)
SHIELD = mm(21.0)

BOX_AT = (0.0, K.Y(1680), K.Z(738))
# the feedway stands where the box's belt runs
ROUND_Z, HEAD_Y = BOX_AT[2] + m249_200.FEED_Z, BOX_AT[1] + m249_200.HEAD_Y
TRAY_Z = ROUND_Z - mm(6.2)
LIP_X, LIP_R = m249_200.LIP_X, m249_200.LIP_R - mm(6.2)
HINGE = K.P(1852, 440)

BOX, BELT = m249_200.COLLECTION, "Belt_M249"
COLLECTIONS = ("Base", BOX, BELT, "Cutters")
ROOT = "m249_master"
PREFIX = "M249"
made = Maker(PREFIX)


def pts(points_, f=K):
    return points(f, points_)
