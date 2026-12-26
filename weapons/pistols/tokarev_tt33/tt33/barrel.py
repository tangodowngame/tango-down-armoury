import math

from weapon_kit import mesh
from weapon_kit.pistol import TURNED, fuse

from . import frame, shading
from .frame import BREECH_COL, Y, Z, made, mm

BORE_R, CHAMBER_R = mm(3.81), mm(5.0)
CHAMBER = mm(25.0)
MUZZLE_R, BODY_R, HOOD_R = mm(6.25), mm(6.1), mm(9.1)
HOOD_FRONT = 815.0
HOOD_HALF, HOOD_FOOT = 8.0, 6.3  # its flat sides and its underside, in mm from the bore
LUG = ((1010, 220, 0), (1010, 322, 2), (1030, 334, 2), (1085, 336, 3), (1120, 322, 3), (1130, 220, 0))
LUG_HALF = mm(4.4)


def _barrel(bm):
    y0, y1 = frame.MUZZLE_Y, Y(900)
    mesh.lathe(bm, [(0.0, mm(5.0)), (mm(0.35), mm(5.75)), (mm(1.0), MUZZLE_R), (y1 - y0, BODY_R)],
               (0, y0, frame.BORE_Z), (0, 1, 0), 24)


def _hood_ring(y, inset):
    r, half, foot = HOOD_R - mm(inset), mm(HOOD_HALF - inset), mm(HOOD_FOOT - inset)
    a0 = math.asin(half / r)
    top = [(r * math.sin(a), r * math.cos(a)) for a in (a0 - 2 * a0 * k / 12 for k in range(13))]
    return [(x, y, frame.BORE_Z + z) for x, z in [(half, -foot * 0.45), *top, (-half, -foot * 0.45), (-half * 0.6, -foot), (half * 0.6, -foot)]]


def _hood(bm):
    """The locking end: round on top, flat at the sides so that the slide's nose passes over it."""
    y0, y1 = Y(HOOD_FRONT), Y(BREECH_COL)
    mesh.loft(bm, [_hood_ring(y, inset) for y, inset in ((y0, 0.7), (y0 + mm(0.7), 0.0), (y1 - mm(0.3), 0.0), (y1, 0.3))])


def _tail(bm):
    """The end of the hood, over the breech."""
    r = HOOD_R - mm(0.12)
    arc = [(r * math.sin(a), frame.BORE_Z + r * math.cos(a)) for a in (math.radians(36 - 18 * k) for k in range(5))]
    mesh.extrude_y(bm, arc + [(arc[-1][0], Z(119.5)), (arc[0][0], Z(119.5))], Y(1100), Y(frame.HOOD_COL))


def _lug(bm):
    mesh.prism(bm, mesh.fillet([(Y(c), Z(r), mm(k)) for c, r, k in LUG], 0.0, 2), -LUG_HALF, LUG_HALF)


def _bore(bm):
    y0, y1 = Y(BREECH_COL), frame.MUZZLE_Y
    length = y0 - y1
    mesh.lathe(bm, [(-mm(6), mm(5.35)), (mm(0.4), mm(5.35)), (mm(0.9), CHAMBER_R), (mm(20), mm(4.75)), (CHAMBER, BORE_R), (length - mm(0.4), BORE_R),
                    (length, BORE_R + mm(0.3)), (length + mm(2), BORE_R + mm(0.3))], (0, y0, frame.BORE_Z), (0, -1, 0), 16)


def _ramp(bm):
    y, z = Y(BREECH_COL), frame.BORE_Z
    mesh.cylinder(bm, (0, y + mm(9), z - mm(13.4)), (0, y - mm(6), z - mm(2.9)), mm(4.9), 10)


def build():
    made("Barrel", fuse(_barrel, _hood, _tail, _lug), shading.BARREL, 0.3, (0.0, frame.MUZZLE_Y, frame.BORE_Z), TURNED, sharp=34, segments=1, first=(_ramp,),
         cut=_bore)
