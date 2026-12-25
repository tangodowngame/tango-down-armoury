from weapon_kit import mesh
from weapon_kit.pistol import magazine as box

from . import frame, shading
from .frame import COLUMN, Y, Z, mm

TOP_ROW, ROUND_ROW = 168.0, 189.0
BODY = ((878.4, 10.9, 0.0, 0.0, 5.2, 2.2), (330, 10.9, 0.0, 0.0, 5.2, 2.2), (272, 9.4, 0.3, 0.2, 4.4, 2.0),
        (220, 7.7, 0.6, 0.4, 3.4, 1.8), (190, 7.0, 0.8, 0.4, 3.2, 1.6), (TOP_ROW, 5.4, 1.0, 0.4, 2.6, 1.4))
# the pressed floorplate, its front lip turned up: (column, half width, top row, thickness in mm)
PLATE = ((1201, 11.8, 878, 1.3), (1197, 13.4, 878, 1.3), (978, 13.4, 878, 1.3), (962, 13.3, 876.6, 1.3),
         (946, 13.0, 873, 1.4), (932, 12.1, 868, 1.6), (921, 10.6, 862.8, 1.6), (914, 8.6, 859, 1.6), (910, 6.0, 856.5, 1.5))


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
    box.rounds(bm, COLUMN, Z(ROUND_ROW), rise=2.0)


def build():
    mag = frame.magazine("Magazine", _body, shading.MAGAZINE, 0.3, frame.MAG_CATCH, segments=1,
                         first=(_throat,), cut=_mouth)
    frame.magazine("Floorplate", _floorplate, shading.MAGAZINE, 0.3, frame.MAG_CATCH, segments=2, parent=mag)
    frame.magazine("Rounds", _rounds, [shading.BRASS, shading.COPPER], 0.05, frame.MAG_CATCH, 179.0,
                   segments=1, parent=mag)
