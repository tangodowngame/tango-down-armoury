from weapon_kit.pistol import magazine as box

from . import frame, shading
from .frame import COLUMN, Y, Z, mm

TOP_ROW = 222
ROUND_ROW = 253
BODY = ((1237, 10.8, 0.0, 0.0, 5.2, 2.2), (430, 10.8, 0.0, 0.0, 5.2, 2.2), (345, 9.4, 0.3, 0.2, 4.4, 2.0),
        (275, 7.7, 0.6, 0.4, 3.4, 1.8), (240, 7.0, 0.8, 0.4, 3.2, 1.6), (TOP_ROW, 5.4, 1.0, 0.4, 2.6, 1.4))
PLATE = (Y(520), Y(140))


def _body(bm):
    box.body(bm, COLUMN, [(Z(r), *(mm(v) for v in rest)) for r, *rest in BODY])


def _mouth(bm):
    box.mouth(bm, COLUMN, Z(TOP_ROW), mm(16), mm(4.4))


def _throat(bm):
    box.throat(bm, COLUMN, Z(TOP_ROW), mm(6.0), mm(20))


def _floorplate(bm):
    def line(c0, r0, c1, r1):
        return lambda y: Z(r0) + (Z(r1) - Z(r0)) * (y - Y(c0)) / (Y(c1) - Y(c0))
    box.floorplate(bm, *PLATE, mm(12.6), line(145, 1236, 520, 1231), line(145, 1262, 470, 1290), mm(7.5), mm(2.0))


def _rounds(bm):
    box.rounds(bm, COLUMN, Z(ROUND_ROW), rise=2.0)


def build():
    mag = frame.magazine("Magazine", _body, shading.MAGAZINE, 0.3, frame.MAG_CATCH, segments=1,
                         first=(_throat,), cut=_mouth)
    frame.magazine("Floorplate", _floorplate, shading.PLATE, 0.3, frame.MAG_CATCH, segments=1, parent=mag)
    frame.magazine("Rounds", _rounds, [shading.BRASS, shading.COPPER], 0.05, frame.MAG_CATCH, 179.0,
                   segments=1, parent=mag)
