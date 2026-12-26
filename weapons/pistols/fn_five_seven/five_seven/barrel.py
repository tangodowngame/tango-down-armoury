"""The barrel, with its thicker chamber end that fills the port."""
from weapon_kit import mesh
from weapon_kit.pistol import TURNED

from . import frame, shading
from .frame import BREECH_Y, MUZZLE_Y, Y, made, mm

BORE_R, CHAMBER_R, CHAMBER = mm(2.85), mm(4.05), mm(27.0)
# the outside from the muzzle back: (column, radius in mm)
LINE = ((492.6, 3.6), (492.0, 4.6), (490.8, 5.2), (440, 5.25), (420, 5.25), (400, 5.35), (330, 5.7), (258.6, 5.9), (258.0, 5.55), (257.0, 5.55), (256.4, 6.3), (219.4, 6.3))


def _tube(bm):
    line = [(Y(c) - MUZZLE_Y, mm(r)) for c, r in LINE]
    length = BREECH_Y - MUZZLE_Y
    mesh.lathe(bm, line + [(length, mm(5.2))], (0, MUZZLE_Y, frame.BORE_Z), (0, 1, 0), 24)


def _bore(bm):
    length = BREECH_Y - MUZZLE_Y
    mesh.lathe(bm, [(-mm(2), mm(4.6)), (0.0, mm(4.6)), (mm(0.5), CHAMBER_R), (CHAMBER, CHAMBER_R), (CHAMBER + mm(2.5), BORE_R),
                    (length - mm(0.7), BORE_R), (length, mm(3.4)), (length + mm(2), mm(3.4))], (0, BREECH_Y, frame.BORE_Z), (0, -1, 0), 20)


def build():
    made("Barrel", _tube, shading.BARREL, 0.2, (0.0, MUZZLE_Y, frame.BORE_Z), TURNED, sharp=30, segments=1, cut=_bore)
