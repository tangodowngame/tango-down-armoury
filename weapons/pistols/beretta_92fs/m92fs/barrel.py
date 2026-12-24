from weapon_kit import mesh
from weapon_kit.pistol import TURNED, fuse

from . import frame, shading
from .frame import Y, Z, made, mm

BORE_R, CHAMBER_R = mm(4.5), mm(5.0)
CHAMBER = mm(19.5)
OUTER = ((849.0, 7.2), (853.0, 7.65), (1250.0, 7.65), (1800.0, 7.3), (1978.0, 7.25), (1985.0, 6.85),
         (1991.0, 6.1), (1995.5, 5.4), (1997.0, 5.1))
BLOCK = (852, 1125, 236)
ROD = (1190, 1909)


def _barrel(bm):
    y0 = Y(OUTER[0][0])
    mesh.lathe(bm, [(y0 - Y(c), mm(r)) for c, r in OUTER], (0, y0, frame.BORE_Z), (0, -1, 0), 26)


def _block(bm):
    c0, c1, row = BLOCK
    mesh.box(bm, (-mm(6.9), Y(c1), Z(row)), (mm(6.9), Y(c0), frame.BORE_Z - mm(1)))


def _bore(bm):
    y0, y1 = frame.BREECH_Y, frame.MUZZLE_Y
    length = y0 - y1
    mesh.lathe(bm, [(-mm(2), mm(5.5)), (0.0, mm(5.5)), (mm(0.6), CHAMBER_R), (CHAMBER, CHAMBER_R - mm(0.1)),
                    (CHAMBER + mm(0.5), BORE_R), (length - mm(0.5), BORE_R), (length, BORE_R + mm(0.5)),
                    (length + mm(2), BORE_R + mm(0.5))], (0, y0, frame.BORE_Z), (0, -1, 0), 26)


def _ramp(bm):
    """The feed ramp under the chamber's mouth."""
    y, z = frame.BREECH_Y, frame.BORE_Z
    mesh.cylinder(bm, (0, y + mm(6), z - mm(10)), (0, y - mm(5), z - mm(2.7)), mm(4.8), 14)


def _rod(bm):
    y0, y1 = Y(ROD[1]), Y(ROD[0])
    mesh.lathe(bm, [(0.0, 0.0), (mm(1.2), mm(1.4)), (0.0, mm(1.7)), (0.0, mm(3.2)), (mm(0.5), mm(3.7)),
                    (y1 - y0, mm(3.7)), (y1 - y0, 0.0)], (0, y0, frame.ROD_Z), (0, 1, 0), 16)


def build():
    made("Barrel", fuse(_barrel, _block), shading.BARREL, 0.3, (0.0, frame.BREECH_Y, frame.BORE_Z), TURNED, sharp=38,
         segments=1, first=(_ramp,), cut=_bore)
    rod = made("RecoilRod", _rod, shading.BARREL, 0.2, (0.0, Y(ROD[1]), frame.ROD_Z), TURNED, segments=1)
    return rod
