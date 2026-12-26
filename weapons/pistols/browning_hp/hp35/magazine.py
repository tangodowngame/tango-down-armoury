"""The thirteen-round magazine with its flat, lipped foot."""
from weapon_kit import mesh
from weapon_kit.pistol import magazine as box

from . import frame, shading
from .frame import COLUMN, P, Z, mm

TOP_ROW, ROUND_ROW = 193.0, 226.0
HALF = 9.8
# (row, half width, front inset, back inset, front and back corner radii in mm)
BODY = ((806, HALF, 0.0, 0.0, 5.0, 2.0), (340, HALF, 0.0, 0.0, 5.0, 2.0), (290, 9.3, 0.3, 0.2, 4.4, 1.9), (244, 7.7, 0.6, 0.4, 3.4, 1.7),
        (214, 7.0, 0.8, 0.4, 3.0, 1.5), (TOP_ROW, 5.4, 1.0, 0.4, 2.6, 1.3))
# the foot: (column and row of its top face in the picture, half width, thickness in mm)
PLATE = ((134.6, 819.4, 8.6, 0.8), (139, 814.4, 9.6, 1.9), (146, 811.9, 10.6, 2.35), (160, 811.4, 11.1, 2.4), (330, 805.2, 11.1, 2.4), (349, 804.6, 10.8, 2.4),
         (360, 806, 9.8, 2.15), (366, 807.6, 8.2, 1.8), (368.4, 809.4, 6.2, 1.2))


def _body(bm):
    box.body(bm, COLUMN, [(Z(r), *(mm(v) for v in rest)) for r, *rest in BODY])


def _mouth(bm):
    box.mouth(bm, COLUMN, Z(TOP_ROW), mm(16), mm(4.4))


def _throat(bm):
    box.throat(bm, COLUMN, Z(TOP_ROW), mm(5.8), mm(20))


def _floorplate(bm):
    rings = []
    for col, row, half, thick in PLATE:
        y, z = P(col, row)
        rings.append([(mm(half), y, z), (-mm(half), y, z), (-mm(half), y, z - mm(thick)), (mm(half), y, z - mm(thick))])
    mesh.loft(bm, rings)


def _rounds(bm):
    box.rounds(bm, COLUMN, Z(ROUND_ROW), rise=3.0, segs=10)


def build():
    mag = frame.magazine("Magazine", _body, shading.MAGAZINE, 0.3, frame.MAG_CATCH, segments=1,
                         first=(_throat,), cut=_mouth)
    frame.magazine("Floorplate", _floorplate, shading.FLOOR, 0.3, frame.MAG_CATCH, segments=1, parent=mag)
    frame.magazine("Rounds", _rounds, [shading.BRASS, shading.COPPER], 0.05, frame.MAG_CATCH, 179.0,
                   segments=1, parent=mag)
