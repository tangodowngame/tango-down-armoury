from weapon_kit import mesh
from weapon_kit.pistol import TURNED, fuse

from . import frame, shading
from .frame import Y, Z, made, mm

BORE_R, CHAMBER_R = mm(5.72), mm(6.1)
CHAMBER = mm(22.8)
HOOD = 1165.0
OUTER = ((frame.BREECH_COL, 8.5), (frame.BREECH_COL + 3, 8.8), (HOOD, 8.8), (HOOD + 14, 7.35),
         (1985.0, 7.35), (1992.0, 6.95), (1997.0, 6.2))
BLOCK = (frame.BREECH_COL + 8, 1040, 285)


def _barrel(bm):
    y0 = frame.BREECH_Y
    mesh.lathe(bm, [(y0 - Y(c), mm(r)) for c, r in OUTER], (0, y0, frame.BORE_Z), (0, -1, 0), 24)


def _block(bm):
    c0, c1, row = BLOCK
    mesh.box(bm, (-mm(4.6), Y(c1), Z(row)), (mm(4.6), Y(c0), frame.BORE_Z - mm(2)))


def _bore(bm):
    y0, y1 = frame.BREECH_Y, frame.MUZZLE_Y
    length = y0 - y1
    mesh.lathe(bm, [(-mm(2), mm(6.5)), (0.0, mm(6.5)), (mm(0.5), CHAMBER_R), (CHAMBER, BORE_R),
                    (length - mm(0.4), BORE_R), (length, BORE_R + mm(0.35)),
                    (length + mm(2), BORE_R + mm(0.35))], (0, y0, frame.BORE_Z), (0, -1, 0), 20)


def _ramp(bm):
    """The feed ramp under the chamber's mouth."""
    y, z = frame.BREECH_Y, frame.BORE_Z
    mesh.cylinder(bm, (0, y + mm(6), z - mm(11)), (0, y - mm(5), z - mm(3.4)), mm(5.6), 10)


def build():
    return made("Barrel", fuse(_barrel, _block), shading.BARREL, 0.3, (0.0, frame.BREECH_Y, frame.BORE_Z), TURNED,
                sharp=38, segments=1, first=(_ramp,), cut=_bore)
