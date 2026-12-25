from weapon_kit import mesh
from weapon_kit.pistol import TURNED, fuse

from . import frame, shading
from .frame import Y, Z, made, mm

BORE_R, CHAMBER_R = mm(4.5), mm(5.0)
CHAMBER = mm(19.5)
OUTER_R, REAR_R = mm(6.9), mm(6.15)
# the chamber block that fills the port: (mm from the middle, row), top to bottom. On the left it
# is cut lower, so that the slide's sloping shoulder keeps a wall over it
BLOCK = ((-3.7, 71.5), (-5.9, 89.0), (-8.4, 112.0), (-8.5, 205.0), (-6.0, 232.0), (6.0, 232.0), (8.5, 205.0), (8.4, 137.0),
         (3.7, 101.0))
BLOCK_COL = 879.0
LUG = ((1026, 225, 0), (1150, 225, 0), (1164, 262, 0), (1226, 322, 1), (1222, 336, 1), (1140, 339, 1), (1026, 339, 1))
LUG_HALF = mm(4.0)


def _barrel(bm):
    length = Y(900) - frame.MUZZLE_Y
    mesh.lathe(bm, [(0.0, mm(5.0)), (mm(0.35), mm(5.6)), (mm(0.95), mm(6.25)), (mm(1.9), OUTER_R), (mm(13), OUTER_R), (mm(14), REAR_R),
                    (length, REAR_R)],
               (0, frame.MUZZLE_Y, frame.BORE_Z), (0, 1, 0), 26)


def _block(bm):
    mesh.extrude_y(bm, [(mm(x), Z(r)) for x, r in BLOCK], Y(BLOCK_COL), frame.BREECH_Y)


def _lug(bm):
    mesh.prism(bm, mesh.fillet([(Y(c), Z(r), mm(k)) for c, r, k in LUG], 0.0, 2), -LUG_HALF, LUG_HALF)


def _bore(bm):
    y0, y1 = frame.BREECH_Y, frame.MUZZLE_Y
    length = y0 - y1
    mesh.lathe(bm, [(-mm(2), mm(5.5)), (0.0, mm(5.5)), (mm(0.6), CHAMBER_R), (CHAMBER, CHAMBER_R - mm(0.1)),
                    (CHAMBER + mm(0.5), BORE_R), (length - mm(0.4), BORE_R), (length, BORE_R + mm(0.3)),
                    (length + mm(2), BORE_R + mm(0.3))], (0, y0, frame.BORE_Z), (0, -1, 0), 20)


def _ramp(bm):
    y, z = frame.BREECH_Y, frame.BORE_Z
    mesh.cylinder(bm, (0, y + mm(9), z - mm(13.2)), (0, y - mm(5), z - mm(2.7)), mm(4.8), 14)


def build():
    made("Barrel", fuse(_barrel, _block, _lug), shading.BARREL, 0.3, (0.0, frame.MUZZLE_Y, frame.BORE_Z), TURNED,
         sharp=34, segments=1, first=(_ramp,), cut=_bore)
