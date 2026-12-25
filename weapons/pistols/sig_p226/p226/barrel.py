from weapon_kit import mesh
from weapon_kit.pistol import TURNED, fuse

from . import frame, shading
from .frame import Y, Z, made, mm

BORE_R, CHAMBER_R = mm(4.5), mm(5.0)
CHAMBER = mm(19.5)
OUTER_R = mm(6.95)
HOOD = mm(10.1)
# the block that fills the port, its rear end tucked under the slide: (column, top row)
BLOCK = ((549, 63.5), (557, 61.5), (708, 58.0), (709, 73.5), (727, 73.5))
LUG = (596, 214.0, mm(7.4))
ROD = (53.5, 590)


def _barrel(bm):
    length = Y(560) - frame.MUZZLE_Y
    mesh.lathe(bm, [(0.0, mm(5.5)), (mm(0.35), mm(6.3)), (mm(1.0), OUTER_R), (length, OUTER_R)],
               (0, frame.MUZZLE_Y, frame.BORE_Z), (0, 1, 0), 28)


def _block(bm):
    rings = []
    for col, top in BLOCK:
        y = frame.BREECH_Y if col == BLOCK[-1][0] else Y(col)
        right = [(HOOD, 146), (HOOD, max(88, top + 27)), (HOOD - mm(1.6), max(73.5, top + 11)), (HOOD - mm(4), top)]
        rings.append([(x, y, Z(r)) for x, r in right + [(-x, r) for x, r in reversed(right)]])
    mesh.loft(bm, rings)


def _lug(bm):
    col, row, half = LUG
    mesh.box(bm, (-half, Y(col), Z(row)), (half, frame.BREECH_Y - mm(1.5), Z(130)))


def _bore(bm):
    y0, y1 = frame.BREECH_Y, frame.MUZZLE_Y
    length = y0 - y1
    mesh.lathe(bm, [(-mm(2), mm(5.5)), (0.0, mm(5.5)), (mm(0.6), CHAMBER_R), (CHAMBER, CHAMBER_R - mm(0.1)),
                    (CHAMBER + mm(0.5), BORE_R), (length - mm(0.5), BORE_R), (length, BORE_R + mm(0.5)),
                    (length + mm(2), BORE_R + mm(0.5))], (0, y0, frame.BORE_Z), (0, -1, 0), 26)


def _ramp(bm):
    y, z = frame.BREECH_Y, frame.BORE_Z
    mesh.cylinder(bm, (0, y + mm(6), z - mm(10)), (0, y - mm(5), z - mm(2.7)), mm(4.8), 14)


def _rod(bm):
    y0, y1 = Y(ROD[0]), Y(ROD[1])
    mesh.lathe(bm, [(mm(1.2), 0.0), (mm(1.2), mm(1.7)), (0.0, mm(2.0)), (0.0, mm(3.3)), (mm(0.5), mm(3.8)),
                    (y1 - y0, mm(3.8)), (y1 - y0, 0.0)], (0, y0, frame.ROD_Z), (0, 1, 0), 18)


def build():
    made("Barrel", fuse(_barrel, _block, _lug), shading.BARREL, 0.3, (0.0, frame.MUZZLE_Y, frame.BORE_Z), TURNED,
         sharp=34, segments=1, first=(_ramp,), cut=_bore)
    made("RecoilRod", _rod, shading.BARREL, 0.2, (0.0, Y(ROD[0]), frame.ROD_Z), TURNED, segments=1)
