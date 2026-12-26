"""The eight-round magazine: one column of 7.62 x 25 mm rounds, and a lanyard ring under its foot."""
import math

from weapon_kit import mesh
from weapon_kit.pistol import round762t
from weapon_kit.pistol import magazine as box

from . import frame, shading
from .frame import COLUMN, P, Y, Z, mm

TOP_ROW, ROUND_ROW = 264.0, 306.0
HALF = 6.4
# (row, half width, front inset, back inset, front and back corner radii in mm)
BODY = ((1306, HALF, 0.0, 0.0, 3.6, 1.6), (330, HALF, 0.0, 0.0, 3.6, 1.6), (298, 6.3, 0.2, 0.0, 3.6, 1.6), (276, 5.7, 0.5, 0.1, 3.2, 1.5), (TOP_ROW, 4.3, 1.0, 0.3, 2.4, 1.2))
# the foot: (column and row of its top face, half width, thickness in mm)
PLATE = ((1450, 1293, 3.4, 2.4), (1453, 1291.6, 5.6, 2.8), (1462, 1291.6, 7.6, 3.0), (1478, 1292.4, 8.6, 3.0), (1500, 1293.6, 9.0, 3.0), (1878, 1299, 9.0, 2.75),
         (1888, 1299.2, 8.7, 2.7), (1893, 1300, 7.8, 2.4))
RING = (1677, 1327.6, mm(3.55), mm(0.92))  # its middle, radius to the middle of the wire, wire's own


def _body(bm):
    box.body(bm, COLUMN, [(Z(r), *(mm(v) for v in rest)) for r, *rest in BODY])


def _mouth(bm):
    box.mouth(bm, COLUMN, Z(TOP_ROW), mm(16), mm(3.5))


def _throat(bm):
    box.throat(bm, COLUMN, Z(TOP_ROW), mm(4.6), mm(19))


def _floorplate(bm):
    rings = []
    for col, row, half, thick in PLATE:
        y, z = P(col, row)
        e = mm(min(0.45, half * 0.1))
        rings.append([(mm(half) - e, y, z), (-mm(half) + e, y, z), (-mm(half), y, z - e), (-mm(half), y, z - mm(thick) + e), (-mm(half) + e, y, z - mm(thick)),
                      (mm(half) - e, y, z - mm(thick)), (mm(half), y, z - mm(thick) + e), (mm(half), y, z - e)])
    mesh.loft(bm, rings)


def _ring(bm):
    col, row, r, wire = RING
    y, z = P(col, row)
    arc = [(0.0, y - r * math.cos(math.pi * k / 8), z - r * math.sin(math.pi * k / 8)) for k in range(9)]
    mesh.sweep(bm, [(0.0, y - r, z + mm(1.2)), *arc, (0.0, y + r, z + mm(1.2))], wire, 6)


def _rounds(bm):
    box.rounds(bm, COLUMN, Z(ROUND_ROW), rise=3.0, offset=0.0, drop=mm(10.3), back=mm(1.5), segs=10, cartridge=round762t.build)


def build():
    mag = frame.magazine("Magazine", _body, shading.MAGAZINE, 0.3, frame.MAG_CATCH, segments=1, first=(_throat,), cut=_mouth)
    frame.magazine("Floorplate", _floorplate, shading.MAGAZINE, 0.3, frame.MAG_CATCH, 179.0, segments=1, parent=mag)
    frame.magazine("MagazineRing", _ring, shading.STEEL, 0.2, frame.MAG_CATCH, 179.0, segments=1, parent=mag)
    frame.magazine("Rounds", _rounds, [shading.BRASS, shading.COPPER], 0.05, frame.MAG_CATCH, 179.0, segments=1, parent=mag)
