import math

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, Y, Z, mm, px

HOOD_Z = Z(frame.HOOD_TOP_ROW + 12)
HOOD_R, HOOD_R_IN = px(12), px(9.6)
DRUM_AXIS = (0.0, frame.REAR_SIGHT_Y, Z(33))
SIGHT_LINE_Z = Z(23.5)
DRUM_R = mm(10.5)
DRUM_TOP = mm(17)
DRUM_WALL = mm(2.4)
BASE_HALF = mm(9.5)
BLOCK = (39, 57)


BLOCK_RB = mm(10.8)


def _block_section(rb=BLOCK_RB):
    tz, bz = frame.TUBE_Z, frame.BORE_Z
    rt = mm(9.8)
    pts = [(rb * math.cos(a), bz + rb * math.sin(a))
           for a in (math.radians(-90 + 90 * k / 4) for k in range(5))]
    pts += [(rt * math.cos(a), tz + rt * math.sin(a))
            for a in (math.radians(90 * k / 4) for k in range(9))]
    pts += [(rb * math.cos(a), bz + rb * math.sin(a))
            for a in (math.radians(180 + 90 * k / 4) for k in range(5))]
    return pts[:-1]


def _front(bm, rb=BLOCK_RB, hood_segs=32):
    tz, bz = frame.TUBE_Z, frame.BORE_Z
    y0, y1 = Y(BLOCK[0]), Y(BLOCK[1])
    with mesh.transformed(bm, mesh.SWAP_XY):
        mesh.slab(bm, _block_section(rb), y0, y1, mm(1.6), steps=1)
    mesh.lathe(bm, [(-mm(0.5), mm(8.2)), (mm(1.2), mm(8.2)), (mm(1.2), mm(7.0)),
                    (mm(2.4), mm(5.2)), (mm(3.0), mm(2.6)), (mm(3.2), 0)],
               (0, y0, tz), (0, -1, 0), 24)
    zc = (tz + bz) / 2
    side = (mm(9.8) + rb) / 2
    mesh.lathe(bm, [(-mm(1), 0), (-mm(1), mm(3.6)), (mm(1.2), mm(3.6)), (mm(1.8), mm(3.0)),
                    (mm(1.8), 0)], (side, Y(48), zc), (1, 0, 0), 16)
    lip = mm(0.6)
    length = Y(59) - Y(41)
    mesh.lathe(bm, [(0, HOOD_R_IN + lip), (0, HOOD_R - lip), (lip, HOOD_R),
                    (length - lip, HOOD_R), (length, HOOD_R - lip), (length, HOOD_R_IN + lip),
                    (length - lip, HOOD_R_IN), (lip, HOOD_R_IN)], (0, Y(41), HOOD_Z),
               (0, 1, 0), hood_segs, closed=True)
    neck = [(*P(44, 32), mm(1)), (*P(55.5, 32), mm(1)), (*P(55.8, 39.5), mm(3)),
            (*P(54.5, 45), 0.0), (*P(41.5, 45), 0.0), (*P(42.2, 39.5), mm(3))]
    mesh.slab(bm, neck, -mm(5), mm(5), mm(1.2), steps=2)
    (yr, zr), (yt, zt) = P(50, 33), P(50, 24.5)
    rings = []
    for (y, z, w, d) in ((yr, zr, mm(1.2), mm(3.2)), (yt, zt, mm(0.75), mm(1.1))):
        rings.append([(-w, y - d, z), (w, y - d, z), (w, y + d, z), (-w, y + d, z)])
    mesh.loft(bm, rings)
    lz = bz - mm(4)
    x0, x1, x2 = (mm(8), mm(16.5), mm(17.5)) if rb == BLOCK_RB else \
        (rb - mm(2.8), rb + mm(5.7), rb + mm(6.7))
    path = mesh.fillet([(x0, Y(42.5)), (x1, Y(42.5)), (x2, Y(48.5)),
                        (x1, Y(54.5)), (x0, Y(54.5))], mm(3), segs=4, closed=False)
    mesh.sweep(bm, [(x, y, lz) for x, y in path], mm(1.5), 8)


def _rear_base(bm):
    base = mesh.fillet([P(368, 45), P(372, 33.5), P(412, 33.5), P(417, 45)], mm(2))
    mesh.slab(bm, base, -BASE_HALF, BASE_HALF, mm(1.5), steps=2)
    x, y, z = DRUM_AXIS
    mesh.lathe(bm, [(-mm(2), 0), (-mm(2), DRUM_R + mm(0.6)), (mm(1.2), DRUM_R + mm(0.6)),
                    (mm(1.6), DRUM_R + mm(0.2)), (mm(1.6), 0)], (x, y, Z(33.5)), (0, 0, 1),
               DRUM_SEGS)
    mesh.lathe(bm, [(0, 0), (0, mm(2.6)), (mm(1.6), mm(2.6)), (mm(2.1), mm(2.1)), (mm(2.1), 0)],
               (-BASE_HALF + mm(0.3), Y(404), Z(38.5)), (-1, 0, 0), 12)


DRUM_SEGS = 24
DRUM_FOOT = mm(1.9)


def _drum(bm):
    x, y, z = DRUM_AXIS
    r, top = DRUM_R, DRUM_TOP
    prof = [(-mm(0.3), 0), (-mm(0.3), mm(6)), (DRUM_FOOT, mm(6)), (DRUM_FOOT, r - mm(0.5)),
            (DRUM_FOOT + mm(0.5), r)]
    crown = mm(4)
    for k in range(5):
        a = math.radians(90 * k / 4)
        prof.append((top - crown + crown * math.sin(a), r - crown + crown * math.cos(a)))
    prof += [(top, 0)]
    mesh.lathe(bm, prof, (x, y, z), (0, 0, 1), DRUM_SEGS)


def _drum_cuts(bm):
    x, y, z = DRUM_AXIS
    inner = DRUM_R - DRUM_WALL
    mesh.cylinder(bm, (x, y, z + mm(3.5)), (x, y, z + DRUM_TOP - mm(2.4)), inner, 16)
    sz = SIGHT_LINE_Z
    for d, r in (((0, 1, 0), mm(0.8)), ((-1, 0, 0), mm(1.1)), ((0, -1, 0), mm(1.4))):
        a = (x + d[0] * (inner - mm(1)), y + d[1] * (inner - mm(1)), sz)
        b = (x + d[0] * (DRUM_R + mm(2)), y + d[1] * (DRUM_R + mm(2)), sz)
        mesh.cylinder(bm, a, b, r, 10)
        mesh.lathe(bm, [(0, 0), (0, r + mm(0.15)), (mm(1.9), mm(4.0)), (mm(3.5), mm(5.0)),
                        (mm(3.5), 0)], (x + d[0] * (DRUM_R - mm(1.8)),
                                        y + d[1] * (DRUM_R - mm(1.8)), sz), d, 12)
    top = z + DRUM_TOP + mm(1)
    v = [(y - mm(3.2), top), (y + mm(3.2), top), (y, sz - mm(0.5))]
    mesh.prism(bm, v, inner - mm(1), DRUM_R + mm(2))
    for k in range(4):
        a = math.radians(45 + 90 * k)
        c = (x + math.cos(a) * (DRUM_R + mm(1.6)), y + math.sin(a) * (DRUM_R + mm(1.6)))
        mesh.cylinder(bm, (c[0], c[1], z + DRUM_FOOT + mm(2.5)), (c[0], c[1], z + DRUM_TOP + mm(1)),
                      mm(3), 8)


def build():
    front = part("MP5_FrontSight", "Base", _front, "MP5_Steel")
    finish(front, mm(0.4), segments=1, angle=50)
    base = part("MP5_RearSight", "Base", _rear_base, "MP5_Steel")
    finish(base, mm(0.5), segments=2, angle=50)
    drum = part("MP5_RearSightDrum", "Base", _drum, "MP5_Steel", origin=DRUM_AXIS)
    finish(drum, mm(0.4), segments=1, angle=50, cut=_drum_cuts)
