import math

from .. import hk, mesh
from ..mesh import mm_ as mm
from . import TURNED, points

SIGHT_ROW = 26
POST_COL = 293
HOOD = (277.0, 309.0)
HOOD_ROW = 23.5
HOOD_R, HOOD_R_IN = mm(11.0), mm(9.0)
BLOCK = (276.0, 306.0)
BLOCK_RB, BLOCK_RT = mm(11.0), mm(9.6)
SADDLE = (302.0, 334.0)
LOCK_PIN = (322.0, 105.0)
# the stem from the collar up into the hood: (row, front col, rear col, half width)
NECK = ((67.0, 278.4, 303.6, 8.0), (60.0, 278.4, 303.6, 7.2), (52.5, 278.4, 305.5, 6.0),
        (47.0, 279.0, 306.5, 6.4))
_SOFT = [(math.copysign(abs(math.cos(a)) ** 0.5, math.cos(a)),
          math.copysign(abs(math.sin(a)) ** 0.5, math.sin(a)))
         for a in (2 * math.pi * (k + 0.5) / 16 for k in range(16))]

DRUM_LEAN = -19.5
DRUM_R, DRUM_TOP, DRUM_WALL, DRUM_FOOT = mm(9.0), mm(18.6), mm(2.2), mm(1.4)
DRUM_CROWN = mm(1.6)
DRUM_AT = (1395.0, 55.0)
CHEEK_IN, CHEEK_OUT = mm(9.6), mm(12.0)
FOOT_HALF = mm(10.8)


def front(bm, f, bore_z, tube_z):
    Y, Z = f.Y, f.Z
    bz, tz = bore_z, tube_z
    y0, y1 = Y(BLOCK[0]), Y(BLOCK[1])
    with mesh.transformed(bm, mesh.SWAP_XY):
        mesh.slab(bm, hk.block_section(BLOCK_RB, BLOCK_RT, bz, tz), y0, y1, mm(1.6), steps=1)
        mesh.slab(bm, hk.block_section(mm(8.6), mm(8.3), bz + mm(4), tz), y1 - mm(1),
                  Y(SADDLE[1]), mm(1.0), steps=1)
    mesh.lathe(bm, [(-mm(1), 0), (-mm(1), mm(8.0)), (mm(0.6), mm(7.4)), (mm(1.4), mm(5.6)),
                    (mm(1.8), mm(3.0)), (mm(1.9), 0)], (0, y0, tz), (0, -1, 0), 16)
    hood_z = Z(HOOD_ROW)
    hk.sight_hood(bm, Y(HOOD[0]), Y(HOOD[1]) - Y(HOOD[0]), hood_z, HOOD_R, HOOD_R_IN, 28)
    rings = []
    for row, c0, c1, half in NECK:
        y0, y1 = Y(c0), Y(c1)
        cy, ry = (y0 + y1) / 2, (y1 - y0) / 2
        rings.append([(half_x * mm(half), cy + along * ry, Z(row)) for half_x, along in _SOFT])
    seat = (HOOD_R + HOOD_R_IN) / 2
    rings.append([(x, y, hood_z - math.sqrt(seat ** 2 - x ** 2)) for x, y, _ in rings[-1]])
    mesh.loft(bm, rings)
    y = Y(POST_COL)
    hk.sight_post(bm, (y, Z(43), mm(1.6), mm(3.2)), (y, Z(SIGHT_ROW), mm(0.9), mm(1.2)))
    lug = points(f, [(272, 107, 2), (296, 107, 2), (296, 115, 2), (272, 115, 2)])
    mesh.slab(bm, lug, mm(8.2), mm(11.8), mm(1.4), steps=2)


def front_fittings(bm, f):
    """The forend's locking pin, the cross pins and the sling loop under the block."""
    x = mm(8.5)
    for side in (1, -1):
        hk.pin_head(bm, side, mm(10.8), *f.P(289, 138), r=mm(3.4), proud=mm(1.8), segs=14)
        hk.pin_head(bm, side, mm(8.0), *f.P(323, 72), r=mm(2.8), proud=mm(1.6), segs=14)
    y, z = f.P(*LOCK_PIN)
    for side in (1, -1):
        mesh.lathe(bm, [(-mm(3), 0), (-mm(3), mm(4.6)), (mm(1.9), mm(4.6)), (mm(2.6), mm(3.9)),
                        (mm(2.6), mm(2.4)), (mm(1.2), mm(2.0)), (mm(1.2), 0)],
                   (side * x, y, z), (side, 0, 0), 16)
    top, bottom = f.Z(142), f.Z(166)
    loop = [(mm(6.5), top), (mm(10.5), top - mm(3)), (mm(9.5), bottom + mm(3)),
            (mm(5.5), bottom), (-mm(5.5), bottom), (-mm(9.5), bottom + mm(3)),
            (-mm(10.5), top - mm(3)), (-mm(6.5), top)]
    y = f.Y(317)
    path = mesh.fillet(loop, mm(4), segs=4, closed=False)
    mesh.sweep(bm, [(px, y, pz) for px, pz in path], mm(1.9), 8)


def rear_base(bm, f):
    plate = points(f, [(1322, 60, 0), (1326, 53.4, 1), (1400, 53.4, 1), (1400, 60, 0)])
    mesh.slab(bm, plate, -mm(6.4), mm(6.4), mm(0.8), steps=1)
    for c0, c1, top in ((1330, 1336, 47.0), (1365, 1371, 42.0)):
        lug = points(f, [(c0 - 1.5, 56, 0), (c0, top, 1), (c1, top, 1), (c1 + 1, 56, 0)])
        mesh.slab(bm, lug, -mm(4.0), mm(4.0), mm(0.8), steps=1)
    foot = points(f, [(1377, 66, 1.5), (1379, 56, 2), (1437, 55, 2), (1437, 66, 1.5)])
    mesh.slab(bm, foot, -FOOT_HALF, FOOT_HALF, mm(0.8), steps=1)
    cheek = points(f, [(1376, 67, 1), (1380, 53, 2), (1387, 49.5, 3), (1405, 41, 3),
                       (1408, 24.5, 3), (1420, 22.8, 9), (1433, 30, 9), (1438, 43, 8),
                       (1438, 67, 1)])
    for side in (1, -1):
        x0, x1 = sorted((side * CHEEK_IN, side * CHEEK_OUT))
        mesh.slab(bm, cheek, x0, x1, mm(0.8), steps=1)
    y, z = f.P(1427, 47)
    for side in (1, -1):
        mesh.lathe(bm, [(-mm(0.4), 0), (-mm(0.4), mm(2.7)), (mm(1.4), mm(2.7)),
                        (mm(1.9), mm(2.2)), (mm(1.9), 0)], (side * CHEEK_OUT, y, z),
                   (side, 0, 0), 14)


class Drum:
    """The rear sight drum on its leaning axis."""

    def __init__(self, f):
        self.axis = (0.0, *f.P(*DRUM_AT))
        self.sight_z = f.Z(SIGHT_ROW)
        lean = math.radians(DRUM_LEAN)
        self.bored_y = self.axis[1] + math.tan(lean) * (self.sight_z - self.axis[2])
        self.aperture_y = self.bored_y + DRUM_R / math.cos(lean)

    def _leaning(self):
        return mesh.about(self.axis, (1, 0, 0), -DRUM_LEAN)

    def build(self, bm):
        with mesh.transformed(bm, self._leaning()):
            hk.sight_drum(bm, self.axis, DRUM_R, DRUM_TOP, DRUM_FOOT, 24, DRUM_CROWN)

    def cuts(self, bm):
        """The side apertures and the open V turn with the drum; the pair in use is bored level
        through it, along the sight line to the post."""
        with mesh.transformed(bm, self._leaning()):
            hk.sight_drum_cuts(bm, self.axis, DRUM_R, DRUM_TOP, DRUM_FOOT, DRUM_WALL,
                               self.axis[2] + mm(12.6), holes=(((-1, 0, 0), mm(1.1)),))
        y, z = self.bored_y, self.sight_z
        mesh.cylinder(bm, (0, y, z), (0, y + mm(14), z), mm(1.2), 12)
        mesh.cylinder(bm, (0, y - mm(14), z), (0, y, z), mm(2.6), 14)
        mesh.lathe(bm, [(0, 0), (0, mm(1.3)), (mm(1.6), mm(3.2)), (mm(5), mm(4.4)), (mm(5), 0)],
                   (0, y + DRUM_R - mm(0.9), z), (0, 1, 0), 14)


def build(make, steel, front_f, rear_f, bore_z, tube_z):
    drum = Drum(rear_f)
    make("FrontSight", lambda bm: front(bm, front_f, bore_z, tube_z), steel, 0.4, segments=1)
    make("FrontSightFittings", lambda bm: front_fittings(bm, front_f), steel, 0.25,
         angle=TURNED, segments=1)
    make("RearSight", lambda bm: rear_base(bm, rear_f), steel, 0.35, segments=1)
    make("RearSightDrum", drum.build, steel, 0.35, drum.axis, TURNED, mm(0.15), 40,
         segments=1, cut=drum.cuts)
