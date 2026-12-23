import math

from weapon_kit import hk, mesh
from weapon_kit.scene import finish, part

from . import frame, shading
from .frame import P, TURNED, Y, Z, mm
from .settle import settle

HOOD = (277.0, 309.0)
HOOD_Z = Z(23.5)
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
DRUM_AXIS = (0.0, Y(1395.0), Z(55.0))
CHEEK_IN, CHEEK_OUT = mm(9.6), mm(12.0)
FOOT_HALF = mm(10.8)
APERTURE_AXIS_Y = DRUM_AXIS[1] + math.tan(math.radians(DRUM_LEAN)) * (frame.SIGHT_Z - DRUM_AXIS[2])
APERTURE_Y = APERTURE_AXIS_Y + DRUM_R / math.cos(math.radians(DRUM_LEAN))


def _leaning():
    return mesh.about(DRUM_AXIS, (1, 0, 0), -DRUM_LEAN)


def _px(points):
    return [(*P(c, r), mm(k)) for c, r, k in points]


def _front(bm):
    bz, tz = frame.BORE_Z, frame.TUBE_Z
    y0, y1 = Y(BLOCK[0]), Y(BLOCK[1])
    with mesh.transformed(bm, mesh.SWAP_XY):
        mesh.slab(bm, hk.block_section(BLOCK_RB, BLOCK_RT, bz, tz), y0, y1, mm(1.6), steps=1)
        mesh.slab(bm, hk.block_section(mm(8.6), mm(8.3), bz + mm(4), tz), y1 - mm(1),
                  Y(SADDLE[1]), mm(1.0), steps=1)
    mesh.lathe(bm, [(-mm(1), 0), (-mm(1), mm(8.0)), (mm(0.6), mm(7.4)), (mm(1.4), mm(5.6)),
                    (mm(1.8), mm(3.0)), (mm(1.9), 0)], (0, y0, tz), (0, -1, 0), 16)
    hk.sight_hood(bm, Y(HOOD[0]), Y(HOOD[1]) - Y(HOOD[0]), HOOD_Z, HOOD_R, HOOD_R_IN, 28)
    rings = []
    for row, c0, c1, half in NECK:
        y0, y1 = Y(c0), Y(c1)
        cy, ry = (y0 + y1) / 2, (y1 - y0) / 2
        rings.append([(half_x * mm(half), cy + along * ry, Z(row)) for half_x, along in _SOFT])
    seat = (HOOD_R + HOOD_R_IN) / 2
    rings.append([(x, y, HOOD_Z - math.sqrt(seat ** 2 - x ** 2)) for x, y, _ in rings[-1]])
    mesh.loft(bm, rings)
    y = frame.FRONT_POST_Y
    hk.sight_post(bm, (y, Z(43), mm(1.6), mm(3.2)), (y, frame.SIGHT_Z, mm(0.9), mm(1.2)))
    lug = _px([(272, 107, 2), (296, 107, 2), (296, 115, 2), (272, 115, 2)])
    mesh.slab(bm, lug, mm(8.2), mm(11.8), mm(1.4), steps=2)


def _saddle_fittings(bm):
    """The forend's locking pin, the cross pins and the sling loop under the block."""
    x = mm(8.5)
    for side in (1, -1):
        hk.pin_head(bm, side, mm(10.8), *P(289, 138), r=mm(3.4), proud=mm(1.8), segs=14)
        hk.pin_head(bm, side, mm(8.0), *P(323, 72), r=mm(2.8), proud=mm(1.6), segs=14)
    y, z = P(*LOCK_PIN)
    for side in (1, -1):
        mesh.lathe(bm, [(-mm(3), 0), (-mm(3), mm(4.6)), (mm(1.9), mm(4.6)), (mm(2.6), mm(3.9)),
                        (mm(2.6), mm(2.4)), (mm(1.2), mm(2.0)), (mm(1.2), 0)],
                   (side * x, y, z), (side, 0, 0), 16)
    top, bottom = Z(142), Z(166)
    loop = [(mm(6.5), top), (mm(10.5), top - mm(3)), (mm(9.5), bottom + mm(3)),
            (mm(5.5), bottom), (-mm(5.5), bottom), (-mm(9.5), bottom + mm(3)),
            (-mm(10.5), top - mm(3)), (-mm(6.5), top)]
    y = Y(317)
    path = mesh.fillet(loop, mm(4), segs=4, closed=False)
    mesh.sweep(bm, [(px, y, pz) for px, pz in path], mm(1.9), 8)


def _rear_base(bm):
    plate = _px([(1322, 60, 0), (1326, 53.4, 1), (1400, 53.4, 1), (1400, 60, 0)])
    mesh.slab(bm, plate, -mm(6.4), mm(6.4), mm(0.8), steps=1)
    for c0, c1, top in ((1330, 1336, 47.0), (1365, 1371, 42.0)):
        lug = _px([(c0 - 1.5, 56, 0), (c0, top, 1), (c1, top, 1), (c1 + 1, 56, 0)])
        mesh.slab(bm, lug, -mm(4.0), mm(4.0), mm(0.8), steps=1)
    foot = _px([(1377, 66, 1.5), (1379, 56, 2), (1437, 55, 2), (1437, 66, 1.5)])
    mesh.slab(bm, foot, -FOOT_HALF, FOOT_HALF, mm(0.8), steps=1)
    cheek = _px([(1376, 67, 1), (1380, 53, 2), (1387, 49.5, 3), (1405, 41, 3), (1408, 24.5, 3), (1420, 22.8, 9),
                 (1433, 30, 9), (1438, 43, 8), (1438, 67, 1)])
    for side in (1, -1):
        x0, x1 = sorted((side * CHEEK_IN, side * CHEEK_OUT))
        mesh.slab(bm, cheek, x0, x1, mm(0.8), steps=1)
    y, z = P(1427, 47)
    mesh.lathe(bm, [(-mm(0.4), 0), (-mm(0.4), mm(2.7)), (mm(1.4), mm(2.7)), (mm(1.9), mm(2.2)),
                    (mm(1.9), 0)], (CHEEK_OUT, y, z), (1, 0, 0), 14)
    mesh.lathe(bm, [(-mm(0.4), 0), (-mm(0.4), mm(2.7)), (mm(1.4), mm(2.7)), (mm(1.9), mm(2.2)),
                    (mm(1.9), 0)], (-CHEEK_OUT, y, z), (-1, 0, 0), 14)


def _drum(bm):
    with mesh.transformed(bm, _leaning()):
        hk.sight_drum(bm, DRUM_AXIS, DRUM_R, DRUM_TOP, DRUM_FOOT, 24, DRUM_CROWN)


def _drum_cuts(bm):
    """The side apertures and the open V turn with the drum; the pair in use is bored level
    through it, along the sight line to the post."""
    sight = DRUM_AXIS[2] + mm(12.6)
    with mesh.transformed(bm, _leaning()):
        hk.sight_drum_cuts(bm, DRUM_AXIS, DRUM_R, DRUM_TOP, DRUM_FOOT, DRUM_WALL, sight,
                           holes=(((-1, 0, 0), mm(1.1)),))
    z = frame.SIGHT_Z
    axis = APERTURE_AXIS_Y
    mesh.cylinder(bm, (0, axis, z), (0, axis + mm(14), z), mm(1.2), 12)
    mesh.cylinder(bm, (0, axis - mm(14), z), (0, axis, z), mm(2.6), 14)
    mesh.lathe(bm, [(0, 0), (0, mm(1.3)), (mm(1.6), mm(3.2)), (mm(5), mm(4.4)), (mm(5), 0)],
               (0, axis + DRUM_R - mm(0.9), z), (0, 1, 0), 14)


def _made(name, build, width, origin=(0.0, 0.0, 0.0), angle=frame.BEVEL_ANGLE, **kw):
    ob = finish(part("G3A3_" + name, "Base", build, shading.STEEL, origin=origin), mm(width),
                angle=angle, **kw)
    return settle(ob, mm(0.15), 40) if "cut" in kw else ob


def build():
    _made("FrontSight", _front, 0.4, segments=1)
    _made("FrontSightFittings", _saddle_fittings, 0.25, angle=TURNED, segments=1)
    _made("RearSight", _rear_base, 0.35, segments=1)
    _made("RearSightDrum", _drum, 0.35, DRUM_AXIS, TURNED, segments=1, cut=_drum_cuts)
