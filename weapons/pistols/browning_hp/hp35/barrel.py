import math

from weapon_kit import mesh
from weapon_kit.pistol import TURNED, fuse

from . import frame, shading
from .frame import Y, Z, made, mm

BORE_R, CHAMBER_R = mm(4.5), mm(5.0)
CHAMBER = mm(19.5)
# thinner behind the muzzle, so that it can tilt inside the slide
OUTER_R, BODY_R, HOOD_R = mm(6.6), mm(6.05), mm(8.1)
HOOD = (533.0, 704.0)
FLAT_ROW = 141.0  # where the hood's round top meets its flat sides
LUG = ((560, 200, 0), (690, 200, 0), (690, 222, 1), (655, 236, 1), (610, 252, 1), (575, 252, 1), (560, 236, 1))
LUG_HALF = mm(4.6)


def _barrel(bm):
    y0, y1 = frame.MUZZLE_Y, Y(680)
    mesh.lathe(bm, [(0.0, mm(5.1)), (mm(0.5), mm(6.1)), (mm(1.6), OUTER_R), (mm(11.5), OUTER_R), (mm(14), BODY_R), (y1 - y0, BODY_R)],
               (0, y0, frame.BORE_Z), (0, 1, 0), 24)


def _hood(bm):
    a0 = math.asin((Z(FLAT_ROW) - frame.BORE_Z) / HOOD_R)
    arc = [(HOOD_R * math.cos(a), frame.BORE_Z + HOOD_R * math.sin(a))
           for a in (a0 + (math.pi - 2 * a0) * k / 12 for k in range(13))]
    x = arc[0][0]
    foot = [(-x, Z(186)), (-mm(5.2), Z(203)), (mm(5.2), Z(203)), (x, Z(186))]
    c0, c1 = HOOD
    ring = arc + foot
    small = [(px * 0.93, frame.BORE_Z + (z - frame.BORE_Z) * 0.93) for px, z in ring]
    mesh.loft(bm, [[(p, y, z) for p, z in r] for r, y in ((small, Y(c1)), (ring, Y(c1 - 8)), (ring, Y(c0)))])


def _tail(bm):
    """The part of the hood over the breech, above the extractor's notch."""
    r = HOOD_R - mm(0.06)
    arc = [(r * math.sin(a), frame.BORE_Z + r * math.cos(a)) for a in (math.radians(48 - 16 * k) for k in range(7))]
    mesh.extrude_y(bm, arc + [(-mm(4.4), Z(127)), (mm(4.4), Z(127))], Y(560), frame.BREECH_Y)


def _lug(bm):
    mesh.prism(bm, mesh.fillet([(Y(c), Z(r), mm(k)) for c, r, k in LUG], 0.0, 2), -LUG_HALF, LUG_HALF)


def _bore(bm):
    y0, y1 = frame.BREECH_Y, frame.MUZZLE_Y
    length = y0 - y1
    mesh.lathe(bm, [(-mm(2), mm(5.5)), (mm(0.9), mm(5.5)), (mm(1.5), CHAMBER_R), (CHAMBER, BORE_R), (length - mm(0.4), BORE_R), (length, BORE_R + mm(0.3)),
                    (length + mm(2), BORE_R + mm(0.3))], (0, y0, frame.BORE_Z), (0, -1, 0), 18)


def _ramp(bm):
    y, z = frame.BREECH_Y, frame.BORE_Z
    mesh.cylinder(bm, (0, y + mm(9), z - mm(13.2)), (0, y - mm(6), z - mm(2.7)), mm(4.8), 10)


def build():
    made("Barrel", fuse(_barrel, _hood, _tail, _lug), shading.BARREL, 0.3, (0.0, frame.MUZZLE_Y, frame.BORE_Z), TURNED,
         sharp=34, segments=1, first=(_ramp,), cut=_bore)
