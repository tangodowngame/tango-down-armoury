"""The threaded barrel with its nut, and the plate behind the nut that held the hand strap."""
from weapon_kit import mesh
from weapon_kit.shapes import crease

from . import frame, shading
from .frame import BORE_Z, BREECH, FRONT, MUZZLE, Y, Z, made, mm

BORE_R, CHAMBER_R = mm(5.75), mm(6.15)
MUZZLE_R, NECK_R, ROOT_R, CREST_R, NUT_R, BACK_R = mm(8.35), mm(8.7), mm(8.55), mm(10.3), mm(11.9), mm(9.3)
THREAD = (740.0, 708.5)
TURNS = 5
SEGS = 26

# the strap's plate in side view, and its half width in mm: (column, row, half)
PLATE = ((687.6, 102.5, 5.5), (687.6, 105.5, 8.6), (687.6, 111, 10.4), (687.6, 118, 11.0), (687.6, 215, 11.0), (687.6, 224, 11.0), (690.6, 231, 10.4), (697.6, 238.5, 9.8))
PLATE_THICK = mm(1.9)


def _barrel(bm):
    def at(col):
        return Y(col) - MUZZLE
    line = [(0, BORE_R + mm(1.3)), (mm(0.4), MUZZLE_R - mm(1.6)), (mm(1.0), MUZZLE_R - mm(0.6)), (mm(2.0), MUZZLE_R), (at(741.5), MUZZLE_R), (at(740.6), ROOT_R)]
    y0, y1 = at(THREAD[0]), at(THREAD[1])
    pitch = (y1 - y0) / TURNS
    for k in range(TURNS):
        y = y0 + pitch * k
        line += [(y + pitch * 0.12, ROOT_R), (y + pitch * 0.42, CREST_R), (y + pitch * 0.62, CREST_R), (y + pitch * 0.92, ROOT_R)]
    line += [(at(703.4), NECK_R), (at(702.6), NUT_R - mm(1.0)), (at(700.6), NUT_R), (at(693), NUT_R), (at(691.0), NUT_R - mm(0.7)),
             (at(689.0), BACK_R), (BREECH - MUZZLE - mm(1), BACK_R), (BREECH - MUZZLE, BACK_R - mm(1)),
             (BREECH - MUZZLE, CHAMBER_R + mm(0.6)), (BREECH - MUZZLE - mm(0.6), CHAMBER_R), (BREECH - MUZZLE - mm(22), CHAMBER_R),
             (BREECH - MUZZLE - mm(23), BORE_R), (mm(0.9), BORE_R)]
    mesh.lathe(bm, line, (0, MUZZLE, BORE_Z), (0, 1, 0), SEGS, closed=True)


def _plate(bm):
    out = mm(11)
    line = [(Y(c), Z(r, out)) for c, r, _ in PLATE]
    n = len(line)
    ring = mesh.strip(line, PLATE_THICK)
    back, front = ring[:n], ring[n:][::-1]
    # its edges reach back to the receiver; only the lip at the foot shows how thin it is
    back = [(FRONT - mm(0.12) if i < 5 else y, z) for i, (y, z) in enumerate(back)]
    mesh.loft(bm, [[(-mm(h), *a), (mm(h), *a), (mm(h), *b), (-mm(h), *b)] for a, b, (_, _, h) in zip(front, back, PLATE)])


def _plate_cuts(bm):
    mesh.lathe(bm, [(-mm(8), mm(9.6)), (mm(8), mm(9.6))], (0, FRONT, BORE_Z), (0, 1, 0), 24)
    # the slot the strap's ring hung in
    mesh.box(bm, (-mm(6.4), Y(701), Z(235.6, mm(11))), (mm(6.4), Y(684), Z(231.0, mm(11))))


def build():
    crease(made("Barrel", _barrel, shading.BLUED, 0.2, (0.0, MUZZLE, BORE_Z), 179, segments=1), 28)
    made("StrapPlate", _plate, shading.STEEL, 0.3, (0.0, FRONT, BORE_Z), angle=50, segments=1, cut=_plate_cuts)
