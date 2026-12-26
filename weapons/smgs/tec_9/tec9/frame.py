import os

from mathutils import Matrix

from weapon_kit import live, mesh
from weapon_kit.frame import Frame
from weapon_kit.maker import Maker
from weapon_kit.mesh import mm_ as mm

WEAPON = "tec_9"
REFERENCE = os.path.join(live.main_tree(), "refs", "tec-9", "images", "imfdb-02-TEC-9.jpg")
MUZZLE_COL, HEEL_COL = 6.0, 743.0
OVERALL = mm(317.0)  # published for the full-size gun: muzzle to the grip's heel

FRAME = Frame(REFERENCE, 750, 627, MUZZLE_COL, HEEL_COL, OVERALL, 635.0, 300.0)
Y, Z, P, px = FRAME.Y, FRAME.Z, FRAME.P, FRAME.px


def pts(points):
    """(col, row, radius in mm) to (y, z, radius)."""
    return [(*P(c, r), mm(k)) for c, r, k in points]


MUZZLE = Y(MUZZLE_COL)
BORE_Z = Z(79.9)
BARREL = mm(127.0)
BREECH = MUZZLE + BARREL
# the tube measures 38.1 to 38.3 mm in both side pictures, so it is taken as inch and a half stock
TUBE, TUBE_IN = mm(19.05), mm(16.95)
TUBE_FRONT, TUBE_REAR = Y(39.5), Y(715.5)

HANDLE_Y, HANDLE_ANGLE = Y(374.0), 41.0  # degrees up from the left
SLOT_END = Y(538.0)
BOLT_TRAVEL = mm(66.0)
BOLT_LENGTH = mm(96.0)
FEED_Z = BORE_Z - mm(6.2)  # the bolt is open below this, for the magazine's lips
PORT = (MUZZLE + mm(134.5), MUZZLE + mm(196.0), 9.0, 80.0)  # from the right side picture: ends, and degrees up from the right

SIDE = mm(16.0)  # the flat of the lower's side and its magazine housing
MAG_AT = (0.0, Y(398.7), Z(268.2))
TRIGGER = P(502.0, 136.0)
CATCH_PIN = P(415.0, 188.0)

MAG = "Mag_TEC9"
COLLECTIONS = ("Base", MAG, "Cutters")
ROOT = "tec_9_master"
PREFIX = "TEC9"
made = Maker(PREFIX)


def radial(bm, angle, y=0.0):
    """Shapes built with +X pointing out from the bore, turned to `angle` degrees up from the left."""
    return mesh.transformed(bm, Matrix.Translation((0.0, y, BORE_Z)) @ Matrix.Rotation(-angle * 0.017453292519943295, 4, "Y"))
