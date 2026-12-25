"""The sixteen-round magazine with its lipped foot."""
from weapon_kit import mesh
from weapon_kit.pistol import magazine as box

from . import frame, shading
from .frame import COLUMN, Y, Z, mm

TOP_ROW, ROUND_ROW = 234.0, 286.0
HALF = 10.9
# (row, half width, front inset, back inset, front and back corner radii in mm)
BODY = ((1338.5, HALF, 0.0, 0.0, 5.2, 2.2), (520, HALF, 0.0, 0.0, 5.2, 2.2), (410, 9.4, 0.3, 0.2, 4.4, 2.0),
        (320, 7.7, 0.6, 0.4, 3.4, 1.8), (268, 7.0, 0.8, 0.4, 3.2, 1.6), (TOP_ROW, 5.4, 1.0, 0.4, 2.6, 1.4))
# the pressed foot, its front lip turned up: (column, half width, top row, thickness in mm)
PLATE = ((1876, 11.0, 1342, 2.0), (1872, 11.7, 1341.5, 2.1), (1555, 11.7, 1339.5, 2.1), (1540, 11.7, 1337, 1.5), (1520, 11.6, 1332.5, 1.3),
         (1498, 11.2, 1327.5, 1.3), (1475, 10.1, 1321.5, 1.3), (1455, 8.6, 1316, 1.3), (1440, 6.6, 1311.5, 1.25), (1431, 4.4, 1308.5, 1.2),
         (1427.5, 2.4, 1307.5, 1.1))


def _body(bm):
    box.body(bm, COLUMN, [(Z(r), *(mm(v) for v in rest)) for r, *rest in BODY])


def _mouth(bm):
    box.mouth(bm, COLUMN, Z(TOP_ROW), mm(16), mm(4.4))


def _throat(bm):
    box.throat(bm, COLUMN, Z(TOP_ROW), mm(6.0), mm(20))


def _floorplate(bm):
    mesh.loft(bm, [[(mm(h), Y(c), Z(r)), (-mm(h), Y(c), Z(r)), (-mm(h), Y(c), Z(r) - mm(t)),
                    (mm(h), Y(c), Z(r) - mm(t))] for c, h, r, t in PLATE])


def _rounds(bm):
    box.rounds(bm, COLUMN, Z(ROUND_ROW), rise=3.0)


def build():
    mag = frame.magazine("Magazine", _body, shading.MAGAZINE, 0.3, frame.MAG_CATCH, segments=1,
                         first=(_throat,), cut=_mouth)
    frame.magazine("Floorplate", _floorplate, shading.MAGAZINE, 0.3, frame.MAG_CATCH, segments=1, parent=mag)
    frame.magazine("Rounds", _rounds, [shading.BRASS, shading.COPPER], 0.05, frame.MAG_CATCH, 179.0,
                   segments=1, parent=mag)
