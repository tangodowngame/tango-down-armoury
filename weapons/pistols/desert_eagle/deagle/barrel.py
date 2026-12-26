"""The fixed barrel: a round tube with a flat along its top and a long scoop down each side, and the deep
block at the muzzle that holds the gas cylinder."""
import math

import bmesh

from weapon_kit import mesh
from weapon_kit.pistol import TURNED, attach, fine_cut, fuse
from weapon_kit.pistol.relief import spline
from weapon_kit.shapes import lerp_line

from . import frame, shading
from .frame import BORE_ROW, MM, P, Y, Z, made, mm, outline

TUBE = 14.05
BORE, CHAMBER = 6.35, 7.0
# the top line: (column, row)
TOP = ((-10, 28.4), (58, 28.4), (69, 33.2), (322, 33.2), (330, 31.4), (337, 28.8), (343, 28.4), (440, 28.4))
RIB_ROW, SCOOP_ROW = 39.4, 46.8  # the rib's lower corner, and the foot of its undercut
SCOOP_TOP, FLANK_ROW, FLANK_HALF = 8.0, 101.0, 15.9
TUBE_LOW = 80.4  # where the round of the tube ends above the slide's arms
SCOOP_END, CUTTER = 298.0, 20.5  # where the scoop begins to run out, and the radius it does so by in mm

BLOCK_END = 88.6
BLOCK = ((15.9, 90.0), (15.9, 131.6), (14.7, 137.4), (10.6, 142.4), (0.0, 144.4))
LEDGE = 11.35
SHOULDER, SHOULDER_END = (13.2, 90.0, 134.0), 90.9  # half width and rows; it closes the gap in front of the slide
MUZZLE = ((-20, 10), (11, 28), (10, 34), (9.9, 47), (8.9, 62), (8.0, 74), (8.2, 82), (9.8, 90.6), (13.6, 101), (20, 116), (27.4, 132), (31.4, 141), (33.6, 146), (34, 160), (-20, 160))
SLOTS = ((101.0, 106.0), (273.0, 281.0))
FRONT_SIGHT = ((23, 31), (23, 16.4), (23.8, 13.4), (26, 11), (30, 9.9), (35, 10.4), (40, 12.8), (46.4, 16.8), (52.8, 21), (54.6, 24), (54.8, 31))
SIGHT_HALF = 1.55


def _round(row, r=TUBE):
    z = (BORE_ROW - row) / MM
    return math.sqrt(max(0.0, r * r - z * z))


def _flank(row):
    return SCOOP_TOP + (row - SCOOP_ROW) * (FLANK_HALF - SCOOP_TOP) / (FLANK_ROW - SCOOP_ROW)


def _half(col):
    """Half the section above the slide's arms, from its lowest point up to the middle of the top."""
    top = lerp_line(TOP, col)
    a0, a1 = (math.asin((BORE_ROW - r) / MM / TUBE) for r in (TUBE_LOW, top))
    arc = [a0 + (a1 - a0) * k / 8 for k in range(9)]
    return [(TUBE * math.cos(a), BORE_ROW - TUBE * math.sin(a) * MM) for a in arc] + [(0.0, top)]


def _ring(col, foot, shrink=0.0):
    half = [*reversed(foot), *_half(col)]
    k = 1 - shrink / TUBE
    ring = half + [(-x, r) for x, r in reversed(half[1:-1])]
    return [(mm(x * k), Y(col), Z(BORE_ROW + (r - BORE_ROW) * k)) for x, r in ring]


def _scoop(side):
    """The scoop's cutter: a slanting flank under the rib, which swings out in an arc at the back."""
    slope = (RIB_ROW - SCOOP_ROW) / (_round(RIB_ROW) - SCOOP_TOP)

    def build(bm):
        rings = []
        for col in (-20.0, *(SCOOP_END + 46.0 * k / 8 for k in range(9))):
            d = max(0.0, (col - SCOOP_END) / MM)
            out = CUTTER - math.sqrt(CUTTER * CUTTER - d * d)
            ring = [(_flank(r) + out, r) for r in (108.0, SCOOP_ROW)]
            ring += [(24.0, SCOOP_ROW + (24.0 - ring[1][0]) * slope), (24.0, 108.0)]
            rings.append([(side * mm(x), Y(col), Z(r)) for x, r in ring])
        mesh.loft(bm, rings)
    return build


ROUND_FOOT = ((LEDGE, 80.9), (_round(88.0), 88.0), (_round(94.6), 94.6), (_round(100.6), 100.6), (0.0, BORE_ROW + TUBE * MM))


def _tube(bm):
    stations = [(-6, 0), (58, 0), (69, 0), (BLOCK_END, 0)]
    mesh.loft(bm, [_ring(c, BLOCK) for c, _ in stations] +
              [_ring(c, ROUND_FOOT, s) for c, s in ((BLOCK_END, 0), (322, 0), (330, 0), (337, 0), (343, 0), (346.8, 0),
                                                    (347.7, 0.35), (348.6, 0), (432.2, 0))])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)


def _shoulder(bm):
    half, r0, r1 = SHOULDER
    mesh.box(bm, (-mm(half), Y(BLOCK_END - 6), Z(r1)), (mm(half), Y(SHOULDER_END), Z(r0)))


def _nose(bm):
    mesh.prism(bm, [P(*p) for p in MUZZLE], -mm(25), mm(25))


def _slots(bm):
    for c0, c1 in SLOTS:
        mesh.box(bm, (-mm(20), Y(c0), Z(40.4)), (mm(20), Y(c1), Z(10)))


def _bore(bm):
    y0 = Y(frame.MUZZLE_COL)
    mesh.lathe(bm, [(-mm(3), mm(BORE + 3.75)), (mm(0.75), mm(BORE)), (mm(119), mm(BORE)), (mm(120), mm(CHAMBER)), (mm(170), mm(CHAMBER))], (0, y0, frame.BORE_Z), (0, 1, 0), 28)


def lug(k, grow=0.0, r=10.2):
    """One of the bolt's three lugs in section, as (x, z) about the bore."""
    a0, half = math.radians(90 + 120 * k), math.radians(27 + grow * 5)
    return [((r + grow) * math.cos(a), (r + grow) * math.sin(a)) for a in (a0 - half + 2 * half * j / 4 for j in range(5))] + \
        [(5.0 * math.cos(a), 5.0 * math.sin(a)) for a in (a0 + half * 0.8, a0 - half * 0.8)]


def _socket(bm):
    """The locking socket at the breech, which the bolt's head turns in."""
    y0, y1 = Y(frame.BREECH_COL), Y(440)
    mesh.cylinder(bm, (0, y0, frame.BORE_Z), (0, y1, frame.BORE_Z), mm(8.5), 24)


def _lugs(bm):
    for k in range(3):
        mesh.extrude_y(bm, [(mm(x), frame.BORE_Z + mm(z)) for x, z in lug(k, 0.35)], Y(frame.BREECH_COL + 0.2), Y(440))


def _under(bm):
    """The frame's nose comes up under the back of the block, and the gas cylinder opens behind it."""
    mesh.box(bm, (-mm(25), Y(59.5), Z(160)), (mm(25), Y(95), Z(138.9)))
    mesh.cylinder(bm, (0, Y(74), Z(117)), (0, Y(95), Z(117)), mm(4.6), 16)


def _cross_hole(bm):
    for s in (1, -1):
        mesh.cylinder(bm, (s * mm(12.2), *P(53.6, 138.6)), (s * mm(20), *P(53.6, 138.6)), mm(1.95), 14)


def _sight(bm):
    top = spline(FRONT_SIGHT[1:-1], 1)
    mesh.slab(bm, [P(*p) for p in (FRONT_SIGHT[0], *top, FRONT_SIGHT[-1])], -mm(SIGHT_HALF), mm(SIGHT_HALF), mm(0.25), steps=1)


def build():
    barrel = made("Barrel", fuse(_tube, _shoulder), shading.BARREL, 0.3, (0.0, frame.MUZZLE_Y, frame.BORE_Z), angle=38, segments=1, merge=mm(0.04), sharp=30, first=(_scoop(1), _scoop(-1), _slots, _nose), cut=_bore)
    for cut in (_under, _cross_hole, _socket, _lugs):
        fine_cut(barrel, cut)
    attach(made("FrontSight", _sight, shading.SIGHT, 0.2, angle=TURNED, segments=1), barrel)
    return barrel
