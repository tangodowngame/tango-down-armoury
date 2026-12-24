import math

from weapon_kit import hk, mesh
from weapon_kit.hk_rifle import points
from weapon_kit.hk_rifle.furniture import _ring as ring

from . import frame, shading
from .frame import FRAME, P, Y, Z, made, mm

LINE_ROW = 31.0  # the line of sight, through the hood's middle and the rear aperture
HOOD_R, HOOD_IN = mm(9.0), mm(7.2)
POST_Y = Y(1347)
LEAF_COLS = (655.0, 661.0)
# rings up the front sight's base: row, front and rear cols, half width at the front and rear
BASE = [(92, 1378.6, 1280.0, 16.8, 7.6), (79, 1378.6, 1281.0, 14.6, 8.2), (73, 1378.6, 1299.0, 13.0, 9.0),
        (66, 1378.0, 1308.5, 11.4, 9.4), (58, 1375.6, 1315.0, 10.2, 9.4), (48.7, 1371.6, 1321.0, 9.0, 9.0)]


def _front(bm):
    rings = []
    for row, front, rear, half, back in BASE:
        z, h, b = Z(row), mm(half), mm(back)
        loop = mesh.fillet([(-h, Y(front)), (h, Y(front)), (b, Y(rear)), (-b, Y(rear))], mm(2.6),
                           segs=3)
        rings.append([(x, y, z) for x, y in loop])
    mesh.loft(bm, rings)
    before = set(bm.verts)
    z, lip = Z(LINE_ROW), mm(0.6)
    y0, y1 = Y(1364), Y(1328)
    hk.sight_hood(bm, y0, y1 - y0, z, HOOD_R, HOOD_IN, segs=28, lip=lip)
    for v in bm.verts:  # its ends slope together towards the top
        if v not in before:
            t = (v.co.z - z) / HOOD_R
            v.co.y += t * (mm(2.9) if v.co.y < (y0 + y1) / 2 else -mm(2.6))


def _post(bm):
    hk.sight_post(bm, (POST_Y, Z(52), mm(1.6), mm(3.0)), (POST_Y, Z(LINE_ROW), mm(0.9), mm(1.2)))
    y, z = P(1346, 64)
    for s in (1, -1):
        mesh.lathe(bm, [(-mm(2), 0), (-mm(2), mm(1.5)), (mm(1.2), mm(1.5)), (mm(1.2), 0)],
                   (s * mm(10.0), y, z), (s, 0, 0), 10)


def _rear(bm):
    """The rear sight's housing: a saddle over the receiver, its two ears falling away to the
    rear, and the pad behind it on the left."""
    def section(row_low, half_low, row_top, half_top, r):
        return [(mm(half_low), Z(row_low), mm(0.6)), (mm(half_top), Z(row_top), mm(r))]
    steps = (1, 4)
    block = [(681.5, 128.5, 20.9, 29.0, 16.6), (680.0, 128.5, 21.6, 27.6, 17.2),
             (644.5, 128.5, 21.6, 27.6, 17.2), (643.0, 128.5, 21.0, 29.0, 16.6)]
    mesh.loft(bm, [ring(Y(c), section(low, hl, top, ht, 3.0), steps) for c, low, hl, top, ht in block])
    tail = [(650.0, 27.9), (641.0, 28.2), (600.0, 51.8), (573.0, 67.4), (563.6, 73.4)]
    mesh.loft(bm, [ring(Y(c), section(82.4, 17.3, row, 16.9 if row < 60 else 16.4, 3.0), steps)
                   for c, row in tail])
    pad = [(566, 84, 1), (638, 84, 1), (638, 125, 1), (566, 125, 1)]
    mesh.slab(bm, points(FRAME, pad), mm(16), frame.UPPER_HALF + mm(2.2), mm(1.6), steps=2)


def _rear_cuts(bm):
    floor = 64.0
    channel = [P(700, 10), P(700, floor), P(560, floor), P(560, 10)]
    mesh.prism(bm, channel, -mm(7.6), mm(7.6))
    slot = mesh.fillet(mesh.strip([P(649.5, 37), P(657, 60)], mm(2.4)), mm(1.0), segs=2)
    mesh.prism(bm, slot, -mm(30), -mm(4))
    y, z = P(588, 69)
    mesh.cylinder(bm, (mm(13), y, z), (mm(30), y, z), mm(1.3), 10)


def _leaf(bm):
    """The flip leaf standing between the ears, with its aperture, and its spindle."""
    y0, y1 = Y(LEAF_COLS[1]), Y(LEAF_COLS[0])
    tab = [(-7.2, 66), (7.2, 66), (7.2, 44), (4.6, 38), (4.6, 24), (2.8, 19), (-2.8, 19), (-4.6, 24),
           (-4.6, 38), (-7.2, 44)]
    mesh.extrude_y(bm, [(mm(x), Z(r)) for x, r in tab], y0, y1)
    base = [(676, 57, 1), (676, 66, 0), (636, 66, 0), (636, 60, 1)]
    mesh.slab(bm, points(FRAME, base), -mm(6.4), mm(6.4), mm(0.6), steps=1)


def _leaf_cuts(bm):
    y0, y1 = Y(LEAF_COLS[1]), Y(LEAF_COLS[0])
    z, m = Z(LINE_ROW), mm(1)
    mesh.lathe(bm, [(-m, 0), (-m, mm(3.4)), (mm(0.9), mm(1.9)), (y1 - y0 - mm(0.9), mm(1.9)),
                    (y1 - y0 + m, mm(3.4)), (y1 - y0 + m, 0)], (0, y0, z), (0, 1, 0), 16)


def build():
    made("FrontSight", _front, shading.POLYMER, 0.4, segments=1, angle=60)
    made("FrontPost", _post, shading.STEEL, 0.15, segments=1)
    made("RearSight", _rear, shading.POLYMER, 0.4, segments=1, cut=_rear_cuts)
    made("RearSightLeaf", _leaf, shading.STEEL, 0.15,
         (0.0, (Y(LEAF_COLS[0]) + Y(LEAF_COLS[1])) / 2, Z(60)), segments=1, cut=_leaf_cuts)
