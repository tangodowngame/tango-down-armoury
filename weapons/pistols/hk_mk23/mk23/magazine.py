"""The twelve-round .45 magazine with its stepped floorplate."""
import math

from magazines import round45
from weapon_kit import mesh
from weapon_kit.pistol import magazine as box

from . import frame, shading
from .frame import COLUMN, Z, mm, outline

TOP_ROW, ROUND_ROW = 101.0, 119.5
HALF = 12.0
# (row, half width, front inset, back inset, front and back corner radii in mm)
BODY = ((409, HALF, 0.0, 0.0, 5.0, 2.2), (190, HALF, 0.0, 0.0, 5.0, 2.2), (160, 10.8, 0.2, 0.2, 4.6, 2.0),
        (132, 8.6, 0.5, 0.4, 3.6, 1.8), (113, 7.9, 0.7, 0.4, 3.2, 1.6), (TOP_ROW, 6.4, 0.9, 0.4, 2.8, 1.4))
PLATE = ((518.6, 424.6, 1.2), (521.4, 410.5, 0.8), (547.9, 410.5, 0.3), (550.4, 402.1, 0.4), (661.3, 402.1, 0.2), (671.4, 427.2, 0.6), (521, 427.2, 1.0))
PLATE_HALF = 15.7


def _body(bm):
    box.body(bm, COLUMN, [(Z(r), *(mm(v) for v in rest)) for r, *rest in BODY])


def _mouth(bm):
    box.mouth(bm, COLUMN, Z(TOP_ROW), mm(17), mm(5.4))


def _throat(bm):
    box.throat(bm, COLUMN, Z(TOP_ROW), mm(7.0), mm(22))


def _floorplate(bm):
    mesh.slab(bm, outline(PLATE), -mm(PLATE_HALF), mm(PLATE_HALF), mm(1.0), steps=2, segs=2)


def _plate_well(bm):
    """The magazine's body stands in the plate."""
    box.well(bm, COLUMN, Z(412.5), Z(390), mm(HALF + 0.1), mm(0.1), mm(5.0), mm(2.2))


def _cartridge(bm, base, rise, case, bullet, segs):
    a = math.radians(rise)
    round45.build(bm, base, (0.0, -math.cos(a), math.sin(a)), (0.0, math.sin(a), math.cos(a)), case, bullet, sides=segs)


def _rounds(bm):
    box.rounds(bm, COLUMN, Z(ROUND_ROW), rise=4.0, offset=mm(3.0), drop=mm(11.8), back=mm(2.0), segs=14, cartridge=_cartridge)


def build():
    mag = frame.magazine("Magazine", _body, shading.MAGAZINE, 0.3, frame.MAG_CATCH, segments=1, first=(_throat,), cut=_mouth)
    frame.magazine("Floorplate", _floorplate, shading.PLATE, 0.2, frame.MAG_CATCH, 179.0, segments=1, parent=mag)
    frame.magazine("Rounds", _rounds, [shading.BRASS, shading.COPPER], 0.05, frame.MAG_CATCH, 179.0, segments=1, parent=mag)
