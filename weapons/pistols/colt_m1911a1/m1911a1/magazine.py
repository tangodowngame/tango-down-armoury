"""The seven-round magazine: one column of .45 rounds."""
from magazines import round45

from weapon_kit import mesh
from weapon_kit.pistol import magazine as box
from weapon_kit.pistol import plan

from . import frame, receiver, shading
from .frame import COLUMN, Y, Z, mm

TOP_ROW, ROUND_ROW = 240, 322
HALF = 6.9
# (row, half width, front inset, back inset, front and back corner radii in mm)
BODY = ((1150, HALF, 0, 0, 4.2, 1.6), (330, HALF, 0, 0, 4.2, 1.6), (290, HALF, 0.2, 0, 4.2, 1.6),
        (264, 6.3, 0.5, 0.1, 3.8, 1.5), (250, 5.5, 0.9, 0.2, 3.2, 1.4), (TOP_ROW, 4.6, 1.3, 0.3, 2.6, 1.2))
PLATE = ((156, 6.4, 1190, 1.0), (166, 7.1, 1190.5, 1.4), (480, 7.1, 1233, 1.5), (505, 6.6, 1236.5, 1.5),
         (522, 5.2, 1239, 1.5), (531, 3.6, 1240.5, 1.4), (535, 2.0, 1241.5, 1.3))


def _body(bm):
    def foot(y):
        return Z(1190) - (Z(1190) - Z(1234)) * (Y(158) - y) / (Y(158) - Y(480))
    rings = [plan(COLUMN.front(Z(1230)), COLUMN.back(Z(1190)), mm(HALF), mm(4.2), mm(1.6), foot, 3)]
    rings += [plan(COLUMN.front(Z(r)) + mm(f), COLUMN.back(Z(r)) - mm(b), mm(h), mm(rf), mm(rb), Z(r), 3)
              for r, h, f, b, rf, rb in BODY]
    mesh.loft(bm, rings)


def _mouth(bm):
    box.mouth(bm, COLUMN, Z(TOP_ROW), mm(16), mm(3.7))


def _throat(bm):
    box.throat(bm, COLUMN, Z(TOP_ROW), mm(5.6), mm(21))


def _floorplate(bm):
    mesh.loft(bm, [[(mm(h), Y(c), Z(r)), (-mm(h), Y(c), Z(r)), (-mm(h), Y(c), Z(r) - mm(t)),
                    (mm(h), Y(c), Z(r) - mm(t))] for c, h, r, t in PLATE])


def _round(bm, base, rise, case, bullet, segs):
    up = mesh.about((0, 0, 0), (1, 0, 0), -rise).to_3x3()
    round45.build(bm, base, up @ mesh.Vector((0, -1, 0)), up @ mesh.Vector((0, 0, 1)), case, bullet, sides=segs)


def _rounds(bm):
    """Nose up, as they have to lie in a column that leans."""
    box.rounds(bm, COLUMN, Z(ROUND_ROW), rise=10.0, offset=0.0, drop=mm(12.3), back=mm(3.4), segs=10,
               cartridge=_round)


def build():
    mag = frame.magazine("Magazine", _body, shading.MAGAZINE, 0.3, frame.MAG_CATCH, segments=1,
                         first=(_throat,), cut=_mouth)
    frame.magazine("Floorplate", _floorplate, shading.MAGAZINE, 0.3, frame.MAG_CATCH, segments=1, parent=mag)
    frame.magazine("Rounds", _rounds, [shading.BRASS, shading.COPPER], 0.05, frame.MAG_CATCH, 179.0,
                   segments=1, parent=mag)
