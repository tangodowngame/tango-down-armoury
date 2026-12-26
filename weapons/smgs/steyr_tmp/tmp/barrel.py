"""The threaded steel tube at the front, and the barrel that stands inside it. The barrel is a part of its own,
since on the real gun it turned and moved back a little as it fired."""
from weapon_kit import mesh
from weapon_kit.shapes import crease

from . import frame, shading
from .frame import BORE_Z, BREECH, JACKET, MOUTH, MUZZLE, P, Y, made, mm, pts

BORE_R = mm(4.5)
INNER = mm(8.3)
BARREL_R = mm(7.1)
# the end of the guide rod, which shows above the tube
TAB = ((213.4, 131.4, 0.7), (222, 130.0, 0), (246, 130.0, 0), (246, 141.6, 0), (219.6, 144.0, 0.6), (213.4, 139.6, 0.7))


def _jacket(bm):
    n = Y(334) - MOUTH
    line = [(mm(1.0), INNER), (0, INNER + mm(0.8)), (0, JACKET - mm(1.5)), (mm(0.35), JACKET - mm(0.75)), (mm(1.3), JACKET), (Y(150) - MOUTH, JACKET), (Y(151) - MOUTH, JACKET - mm(0.12)),
            (n, JACKET - mm(0.12)), (n, INNER)]
    mesh.lathe(bm, line, (0, MOUTH, BORE_Z), (0, 1, 0), 40, closed=True)


def _barrel(bm):
    n = BREECH - MUZZLE
    line = [(mm(0.9), BORE_R), (mm(0.3), BORE_R + mm(0.6)), (0, BORE_R + mm(1.2)), (0, BARREL_R - mm(0.7)), (mm(0.7), BARREL_R), (n, BARREL_R), (n, BORE_R)]
    mesh.lathe(bm, line, (0, MUZZLE, BORE_Z), (0, 1, 0), 24, closed=True)


def _tab(bm):
    mesh.slab(bm, pts(TAB), -mm(2.6), mm(2.6), mm(0.5), steps=1)


def build():
    crease(made("Jacket", _jacket, shading.TUBE, 0.2, (0.0, MOUTH, BORE_Z), 179, segments=1), 28)
    crease(made("Barrel", _barrel, shading.BARREL, 0.2, (0.0, BREECH, BORE_Z), 179, segments=1), 28)
    made("GuideRod", _tab, shading.STEEL, 0.2, (0.0, *P(230, 136)), segments=1, angle=60)
