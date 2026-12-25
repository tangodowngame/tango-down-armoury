"""The two carry handles: the G36K's, with its red dot over a 3x sight, and the G36C's short rail
with folding iron sights."""
from mathutils import Matrix

from weapon_kit import hk, mesh, rail

from . import frame, shading
from .frame import C, K, made, mm, pts
from .shapes import both, disc, ring, screw, screw_cross, side_slab, tube

BAR = [(934, 259, 0.4), (1141, 49.5, 21), (1870, 49, 0), (1870, 150, 0), (1826, 150, 0),
       (1822, 81, 9), (1167, 81, 26), (1041, 259, 0.4)]
BAR_HALF = mm(11.8)
FORK = [(880, 236), (1120, 236), (1280, 112), (1000, 112)]
HANDLE_SCREW = K.P(1020, 222)
HOUSING_SCREWS = (K.P(1867, 222), K.P(2141, 220))
# half sections, bottom to top: (half width in mm, row)
HOUSING = [(16.6, 254.5), (16.6, 194), (17.4, 189), (20.2, 180), (20.6, 172), (20.6, 118), (19.6, 92),
           (16.4, 68), (12.0, 60)]
TUNNEL = [(20.4, 122), (22.2, 117), (22.2, 104), (20.6, 97), (17.4, 74), (15.6, 50), (14.8, 20),
          (14.4, -4), (12.8, -28), (9.6, -46), (5.5, -54)]
EYE_Z, DOT_Z = K.Z(128), K.Z(2)

LOWER = [(406, 145.6, 0.4), (453, 88, 1), (456, 78, 0.4), (1467, 78, 0.6), (1467, 140.4, 0.6),
         (1016, 140.4, 1), (932, 92, 1.5), (805, 92, 2), (760, 121, 2), (730, 121, 2), (678, 92, 2),
         (548, 92, 2), (493, 145.6, 0.6)]
RAIL_TOP = 59
RAIL_SCREWS = ((471, 109), (1170, 110), (1405, 110))
WALL = [(1316, 92, 0.6), (1316, 17, 3.2), (1389, 17, 3.5), (1463, 60, 3.5), (1467, 92, 0.6)]
EAR = [(470, 68, 0.6), (473, 49, 1), (492, 4, 2.5), (531, 4, 2.5), (549, 57, 1), (549, 68, 0.6)]
FRONT_PIVOT, REAR_PIVOT = C.P(508, 73), C.P(1330, 84)
SIGHT_ROW = 20


def _section(half, inset=0.0):
    mid = sum(K.Z(r) for _, r in half) / len(half)
    return [(mm(x) - inset, K.Z(r) + (inset if K.Z(r) < mid else -inset)) for x, r in half]


def _along(bm, half, c0, c1, lip=mm(1.0)):
    y0, y1 = K.Y(c0), K.Y(c1)
    e = lip * 0.3
    mesh.loft(bm, [ring(lambda z, y=y: y, _section(half, i)) for y, i in
                   ((y0, lip), (y0 + e, e), (y0 + lip, 0), (y1 - lip, 0), (y1 - e, e), (y1, lip))])


def _handle(bm):
    mesh.slab(bm, pts(K, BAR), -BAR_HALF, BAR_HALF, mm(3.4), steps=2, segs=5)
    _along(bm, HOUSING, 1822, 2202)
    _along(bm, TUNNEL, 1912, 2222)
    # the back-up sight on the red dot's roof: a post block, a cover and a notch block
    for c0, c1, row, half in ((1930, 1982, -76, 6.8), (1982, 2070, -61, 5.8), (2070, 2166, -67, 6.6),
                              (2166, 2212, -76, 7.6)):
        block = pts(K, [(c0, -30, 0), (c0, row, 0.8), (c1 - 1.5, row, 0.8), (c1 - 1.5, -30, 0)])
        mesh.slab(bm, block, -mm(half), mm(half), mm(1.2), steps=1)
    hood = pts(K, [(1884, -49, 0.8), (1940, -49, 0), (1940, -33, 0), (1884, -33, 0.8)])
    mesh.slab(bm, hood, -mm(7.4), mm(7.4), mm(0.8), steps=1)
    tube(bm, K.Y(2216), K.Y(2238), DOT_Z, mm(13.2), mm(9.4))
    tube(bm, K.Y(2196), K.Y(2254), EYE_Z, mm(17.3), mm(12.2), mm(1.8), 32)
    tube(bm, K.Y(1836), K.Y(1814), EYE_Z, mm(15.2), mm(12.6), segs=28)
    with mesh.material(1):
        disc(bm, K.Y(2226), DOT_Z, mm(9.8))
        disc(bm, K.Y(2238), EYE_Z, mm(12.6), 28, depth=mm(11))
        disc(bm, K.Y(1820), EYE_Z, mm(13.0), 28, side=-1)


def _handle_cuts(bm):
    mesh.prism(bm, [K.P(*p) for p in FORK], -mm(6.6), mm(6.6))
    # the red dot's window: the floor of the recess is the glass
    before = set(bm.faces)
    mesh.cylinder(bm, (0, K.Y(1900), DOT_Z), (0, K.Y(1926), DOT_Z), mm(10.6), 24)
    for f in set(bm.faces) - before:
        if all(v.co.y > K.Y(1925) for v in f.verts):
            f.material_index = 1
    notch = [(-mm(1.6), K.Z(-80)), (mm(1.6), K.Z(-80)), (mm(1.0), K.Z(-62)), (-mm(1.0), K.Z(-62))]
    mesh.extrude_y(bm, notch, K.Y(2150), K.Y(2216))
    for a, b in ((-mm(9), -mm(1.1)), (mm(1.1), mm(9))):
        mesh.box(bm, (a, K.Y(1926), K.Z(-60)), (b, K.Y(1981), K.Z(-80)))
    for side in (1, -1):
        slot = [K.P(1990, -27), K.P(2068, -27), K.P(2068, -10), K.P(1990, -10)]
        mesh.prism(bm, slot, *sorted((side * mm(12.6), side * mm(17))))


def _screws(shape):
    def build(bm):
        for side in (1, -1):
            shape(bm, side, BAR_HALF, HANDLE_SCREW)
            for at in HOUSING_SCREWS:
                shape(bm, side, mm(16.6), at)
    return build


def _rail_handle(bm):
    mesh.slab(bm, pts(C, LOWER), -mm(10.9), mm(10.9), mm(1.3), steps=1, segs=3)
    for side in (1, -1):
        for c, r in RAIL_SCREWS:
            foot = 141.5 if c < 500 else 136.5
            pad = pts(C, [(c - 18.5, foot, 0.4), (c - 18.5, r - 18.5, 5), (c + 18.5, r - 18.5, 5),
                          (c + 18.5, foot, 0.4)])
            side_slab(bm, side, pad, mm(8.4), mm(12.2), mm(0.7), 1)
        side_slab(bm, side, pts(C, WALL), mm(10.3), mm(14.0), mm(1.0), 1)
    mesh.slab(bm, pts(C, [(1330, 90, 0), (1330, 73, 0), (1440, 73, 1), (1450, 64, 2), (1461, 64, 2),
                          (1461, 90, 0)]), -mm(9.4), mm(9.4), mm(0.8), steps=1)


def _rail(bm):
    with mesh.transformed(bm, Matrix.Translation((0, 0, C.Z(RAIL_TOP)))):
        rail.rail(bm, C.Y(462), C.Y(1323), -mm(8.6), plain=(mm(27), mm(1)))
    for side in (1, -1):
        for at in RAIL_SCREWS:
            screw(bm, side, mm(12.2), C.P(*at), mm(4.3))


def _rail_cuts(bm):
    for side in (1, -1):
        for at in RAIL_SCREWS:
            screw_cross(bm, side, mm(12.2), C.P(*at), mm(4.3))


def _front_sight(bm):
    """A post between two ears, on a block that turns on a pin across the rail."""
    both(bm, lambda b, s: side_slab(b, s, pts(C, EAR), mm(5.6), mm(9.4), mm(0.9), 1))
    mesh.slab(bm, pts(C, [(471, 69, 0), (474, 47, 1), (546, 47, 1), (548, 69, 0)]), -mm(6), mm(6),
              mm(0.8), steps=1)
    y = C.Y(511)
    hk.sight_post(bm, (y, C.Z(50), mm(1.5), mm(1.6)), (y, C.Z(SIGHT_ROW), mm(0.9), mm(1.0)))
    mesh.cylinder(bm, (-mm(12.0), *FRONT_PIVOT), (mm(12.0), *FRONT_PIVOT), mm(2.6), 12)


def _rear_sight(bm):
    leaf = pts(C, [(1325, 85, 0.5), (1325, 11, 1), (1334, 11, 1), (1334, 85, 0.5)])
    mesh.slab(bm, leaf, -mm(8.2), mm(8.2), mm(0.6), steps=1)
    z = C.Z(SIGHT_ROW)
    mesh.lathe(bm, [(0, 0), (0, mm(4.6)), (mm(2.2), mm(4.0)), (mm(2.2), 0)],
               (0, C.Y(1333.5), z - mm(0.6)), (0, 1, 0), 16)


def _rear_sight_cuts(bm):
    z = C.Z(SIGHT_ROW) - mm(0.6)
    mesh.cylinder(bm, (0, C.Y(1310), z), (0, C.Y(1350), z), mm(1.8), 14)


def build():
    long, short = made.into(frame.HANDLE_K), made.into(frame.HANDLE_C)
    long("CarryHandle", _handle, [shading.POLYMER, shading.LENS], 0.3, segments=1,
         cut=_handle_cuts)
    long("HandleScrews", _screws(screw), shading.STEEL, 0.2, sharp=35, cut=_screws(screw_cross))
    short("RailHandle", _rail_handle, shading.ALLOY, 0.25, segments=1)
    short("Rail", _rail, shading.ALLOY, 0.25, sharp=35, cut=_rail_cuts)
    short("FrontSight", _front_sight, shading.STEEL, 0.2, (0.0, *FRONT_PIVOT), segments=1)
    short("RearSight", _rear_sight, shading.STEEL, 0.2, (0.0, *REAR_PIVOT), segments=1,
          cut=_rear_sight_cuts)
