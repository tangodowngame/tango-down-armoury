"""The polymer body: the two halves of the receiver, which look like one block, with the spine and sight block on
top, the finger stop under the muzzle, the trigger guard and both grips."""
import math

import bmesh

from weapon_kit import mesh
from weapon_kit.pistol import fine_cut, fuse, plan
from weapon_kit.shapes import Contour, across, board

from . import frame, grips, shading
from .frame import BORE_Z, HALF, JACKET, MOUTH, ROOM_HALF, SPINE_HALF, P, Y, Z, box, made, mm, pts, through

# (col, row, corner radius, edge radius) in mm, round the side
SIDE = ((239.5, 98.4, 4.0, 2.6), (188.6, 238.0, 6.0, 2.4), (188.6, 266.0, 4.2, 3.2), (265, 281.5, 0, 4.0), (350, 297.0, 0, 4.4), (464, 315.0, 5.0, 4.4), (505, 283.0, 6.0, 4.4),
        (660, 283.0, 0, 4.4), (715, 281.0, 9.0, 4.4), (768, 300.0, 9.0, 4.4), (850, 307.5, 12.0, 4.6), (958, 299.5, 0, 4.6), (1088, 287.5, 0, 4.6), (1121.2, 283.0, 9.0, 4.6),
        (1121.2, 131.4, 2.6, 2.4), (1056, 131.4, 9.0, 1.6), (1022, 122.6, 9.0, 1.6), (1000, 98.4, 5.0, 2.0))

SPINE = ((246, 106, 0), (252, 97.2, 0), (258, 92.8, 0), (265, 89.8, 0), (280, 85.4, 0), (291, 77.4, 0), (299, 74.4, 0), (307, 73.2, 0), (316, 74.0, 0), (330, 78.6, 0), (347, 83.6, 0), (436, 83.6, 0),
         (447, 80.8, 0), (531, 80.8, 0), (531.6, 83.0, 0), (772, 83.0, 0), (782, 80.6, 0), (864, 80.6, 0), (864.6, 84.0, 0), (940, 84.0, 0), (940, 106, 0))
LUG_SLOTS = ((452, 531), (785, 864))
LUG_ROWS, LUG_WEB = (87.6, 95.0), mm(4.9)

SIGHT = ((932, 106, 0), (932, 86.4, 0), (950, 80.4, 0), (957, 73.0, 0), (965.4, 65.4, 0.8), (980, 65.4, 0.8), (986, 69.0, 0), (1010, 71.0, 0.4), (1010, 106, 0))
SIGHT_HALF = mm(9.6)
ROOF = ((1000, 73.4, 0), (1053, 74.4, 0.6), (1053, 81.4, 0.6), (1000, 81.4, 0))
DECK = ((984, 150, 0), (984, 103, 0), (1006, 103, 2.0), (1018, 117.4, 5.0), (1117, 117.4, 1.2), (1117, 150, 0))
DECK_HALF = mm(12.4)

STOP = ((200, 256), (188.4, 262), (185.6, 278), (181.0, 300), (174.2, 329), (174.6, 335), (178.6, 339.6), (184.6, 340.2), (188.4, 336.6), (192, 326), (199.6, 303), (205.4, 292.4), (214, 284.6),
        (227, 279.4), (244, 275), (244, 262))

GUARD_OUTER = (((456, 304), (470, 315.4), (487, 333), (512, 361.6), (528, 380)), ((528, 380), (532.6, 384.8), (538.4, 388.6), (545.6, 390.8), (556, 391.4)),
               ((630, 391.4), (638, 390.2), (646, 387.6), (655, 385.0), (663, 386.0), (671, 391.4), (678, 400)))
GUARD_INNER = (((664.4, 350), (664, 357), (660, 366), (652, 373.2), (640, 377.0), (625, 377.6)), ((560, 377.6), (552, 376.8), (545.4, 373.0), (540, 367.4)),
               ((505, 327), (500.6, 320), (498.8, 312), (500.4, 303.4), (505.6, 296), (514.4, 290), (526, 286), (543, 284.2)))
GUARD_HALF = mm(5.6)

NUB = ((1110, 200, 0), (1123, 202.0, 1.0), (1131, 208.0, 1.0), (1131, 234.0, 1.4), (1122, 241.4, 1.0), (1110, 246, 0))
NUB_HALF = mm(6.6)

# the raised pads: columns at the foot of the front and rear slopes, then at their tops
PADS = {1: (631, 647, 737, 752), -1: (618, 640, 744.6, 745.4)}
PAD_ROWS, PAD_HIGH = (182.6, 231.6), mm(4.0)

GROOVE_ROWS = tuple(110 + 15 * k for k in range(12))
GROOVE_ENDS = (281, 321, 361, 402, 444, 489, 531, 572, 594, 612, 497, 476)
GROOVE_DEEP, GROOVE_TALL = mm(0.75), mm(2.3)

DISH = ((343, 200), (381, 288))
DISH_FLOOR = ((350.6, 209), (373.4, 280))
DISH_DEEP = mm(2.4)
LATCH_SLOT = (354.2, 369.0, 214.6, 276.0)
SMALL_HOLE = P(389.0, 258.0)
HOLE_GROOVE, HOLE_END = 260, 396.0  # this groove starts again behind the hole

# the scallop round the port, on the right: its edge on the side and at its floor
SCALLOP = ((623, 92), (623.6, 104), (626, 117), (631, 131), (639, 146), (650, 159), (663, 170.4), (676, 180), (690, 187.6), (706, 192.6), (846, 192.6), (858, 188.4), (872, 180), (886, 169.4),
           (899, 156.4), (910, 142.4), (920, 126.4), (928, 110), (934, 92))
SCALLOP_FLOOR = ((658, 92), (658.4, 104), (659.4, 117), (661.6, 131), (665, 146), (670, 159), (677, 170.4), (685, 180), (694.4, 187.0), (707, 191.4), (845, 191.4), (853, 187.6), (861, 180),
                 (868, 169.4), (874, 156.4), (879, 142.4), (883, 126.4), (886, 110), (887, 92))
SCALLOP_DEEP = mm(4.1)
PORT = ((703, 127.4, 2.0), (853, 127.4, 2.4), (853, 186.4, 2.0), (703, 186.4, 1.6))

SELECTOR_POCKET = (670.6, 713.0, 265.0, 298.0)
SELECTOR_WAY = (675.0, 709.0, 270.0, 293.0)
CATCH_OVAL = ((681.2, 344.4), (704.8, 378.0))
CATCH_L = ((678.8, 353.6, 2.2), (697.0, 353.6, 2.2), (701.4, 377.6, 0.5), (744.6, 377.6, 0.6), (744.6, 398.4, 0.9), (686.6, 398.4, 2.6))
CATCH_WAY = (684.0, 696.4, 358.0, 373.0)
BOLT_CATCH = (763.6, 800.6, 162.4, 226.6)
PIN_WAY = mm(2.0)

WELL_HALF, WELL = mm(12.35), (Y(714.2), Y(845.6))
CUTOUT = (P(779.0, 654.5), mm(10.7))


def _side(bm):
    line = [(*P(c, r), mm(a), mm(e)) for c, r, a, e in SIDE]
    if mesh.area([p[:2] for p in line]) < 0:
        line.reverse()
    board(bm, Contour(line, mm(1), segs=4, longest=mm(400)), [], lambda s, y, z: HALF, lambda s, y, z, r: r, [], steps=3)


def _slab(points, half, r, steps=2):
    return lambda bm: mesh.slab(bm, pts(points) if len(points[0]) > 2 else [P(*p) for p in points], -half, half, r, steps=steps)


def _guard(bm):
    line = [p for piece in GUARD_OUTER for p in _bend(piece)] + [P(692, 420), P(720, 420), P(720, 330), P(692, 330)]
    line += [p for piece in GUARD_INNER for p in _bend(piece)] + [P(560, 270), P(470, 270)]
    clean = [p for p, q in zip(line, line[1:] + line[:1]) if math.dist(p, q) > mm(0.05)]
    mesh.slab(bm, clean, -GUARD_HALF, GUARD_HALF, mm(1.3), steps=2)


def _bend(piece):
    return [P(*p) for p in piece] if len(piece) == 5 and piece[0][0] == 456 else through(piece, 0.12)


def _pads(bm):
    for s, (a, b, c, d) in PADS.items():
        r0, r1 = PAD_ROWS
        rings = []
        for x, (c0, c1), (t, f) in ((HALF - mm(3), (a, d), (r0, r1)), (HALF, (a, d), (r0, r1)), (HALF + PAD_HIGH, (b, c), (r0 + 0.6, r1 - 0.8))):
            rings.append([(s * x, Y(c0), Z(f)), (s * x, Y(c1), Z(f)), (s * x, Y(c1), Z(t)), (s * x, Y(c0), Z(t))])
        mesh.loft(bm, rings)


def oval(box_, x0, x1, segs=5, grow=0.0):
    (c0, r0), (c1, r1) = box_
    r = (Y(c1) - Y(c0)) / 2 + grow
    line = [(Y(c0) - grow, Z(r1) - grow, r * 0.999), (Y(c1) + grow, Z(r1) - grow, r * 0.999), (Y(c1) + grow, Z(r0) + grow, r * 0.999), (Y(c0) - grow, Z(r0) + grow, r * 0.999)]
    return [[(x, y, z) for y, z in mesh.fillet(line, 0.0, segs=segs)] for x in (x0, x1)]


def _dishes(bm):
    for s in (1, -1):
        out = oval(DISH, s * (HALF + mm(0.8)), s * HALF)
        floor = oval(DISH_FLOOR, s * (HALF - DISH_DEEP), 0)[0]
        mesh.loft(bm, [out[0], out[1], floor])


def _scallop(bm):
    edge = [P(c, r) for c, r in SCALLOP]
    floor = [P(c, r) for c, r in SCALLOP_FLOOR]
    mesh.loft(bm, [[(-HALF - mm(3), *p) for p in edge], [(-HALF, *p) for p in edge], [(-HALF + SCALLOP_DEEP, *p) for p in floor]])


def _room(bm):
    """Where the bolt runs. It is lower at the rear, under the cocking handle."""
    rings = []
    for col, top, r in ((700, 116.0, 8.0), (999, 116.0, 8.0), (1001, 139.0, 3.0), (1108, 139.0, 3.0)):
        rings.append(mesh.rounded_rect(Y(col), ROOM_HALF, Z(212.0), Z(top), mm(0.5), mm(r), 4))
    mesh.loft(bm, rings)


def _hollows(bm):
    _room(bm)
    _dishes(bm)
    n = Y(338) - MOUTH
    mesh.lathe(bm, [(-mm(8), JACKET + mm(0.15)), (n, JACKET + mm(0.15))], (0, MOUTH, BORE_Z), (0, 1, 0), 40)
    box(bm, 577, 628, 250, 292, -mm(4.6), mm(4.6))
    for s in (1, -1):
        box(bm, *SELECTOR_POCKET, s * mm(9.6), s * mm(30))
        for (at, *radii) in frame.PINS:
            r = radii[0 if s > 0 else 1]
            if r:
                across(bm, at, mm(r + 0.25), s * (HALF - PIN_WAY), s * mm(30), 20)
    mesh.loft(bm, oval(CATCH_OVAL, mm(11.7), mm(30), segs=5))
    mesh.prism(bm, mesh.fillet(pts(CATCH_L), 0.0, segs=3), -mm(30), -mm(13.0))


def _ways(bm):
    mesh.cylinder(bm, (0, Y(330), BORE_Z), (0, Y(703), BORE_Z), mm(7.4), 24)
    y0, y1 = WELL
    rings = [(GRIP_FOOT_Z - mm(2), 1.4), (GRIP_FOOT_Z + mm(1.4), 0.0), (Z(208), 0.0)]
    mesh.loft(bm, [[(x, y, z) for x, y in _well_plan(y0 - mm(k), y1 + mm(k), WELL_HALF + mm(k))] for z, k in rings])
    box(bm, 867, 1020, 85.6, 97.4, -mm(4.2), mm(4.2))
    mesh.prism(bm, mesh.fillet(pts(PORT), 0.0, segs=3), -mm(30), -mm(12.4))
    box(bm, *SELECTOR_WAY, -mm(16), mm(16))
    box(bm, *CATCH_WAY, -mm(16), mm(16))
    box(bm, *BOLT_CATCH, mm(13.2), mm(30))


GRIP_FOOT_Z = Z(frame.GRIP_FOOT)


def _well_plan(y0, y1, half):
    """The magazine's own plan: narrower towards the front."""
    return mesh.fillet([(half, y1, mm(2.4)), (-half, y1, mm(2.4)), (-half, y0 + mm(8.6), mm(1.5)), (-half + mm(3.2), y0, mm(3.0)), (half - mm(3.2), y0, mm(3.0)), (half, y0 + mm(8.6), mm(1.5))],
                       0.0, steps=(3, 3, 1, 3, 3, 1))


def _cuts(bm):
    box(bm, *LATCH_SLOT, -mm(30), mm(30))
    (at, r) = CUTOUT
    mesh.cylinder(bm, (-mm(30), *at), (mm(30), *at), r, 36)
    for s in (1, -1):
        for c0, c1 in LUG_SLOTS:
            box(bm, c0, c1, *LUG_ROWS, s * LUG_WEB, s * mm(14))
    across(bm, SMALL_HOLE, mm(1.35), mm(14.5), mm(30), 12)
    # the rear sight's leaf stands in this slot
    box(bm, 966.4, 979.0, 55, 82, -mm(7.2), mm(7.2))


def _lines(bm):
    """The stepped grooves along the front, cut like the grips' ribs."""
    for row, end in zip(GROOVE_ROWS, GROOVE_ENDS):
        z = Z(row)
        for s in (1, -1):
            broken = s > 0 and row == HOLE_GROOVE
            line = [(s * (HALF + mm(1.0)), z), (s * (HALF - GROOVE_DEEP), z), (s * (HALF - GROOVE_DEEP), z - mm(0.25)), (s * HALF, z - GROOVE_TALL),
                    (s * (HALF + mm(1.0)), z - GROOVE_TALL - mm(0.9))]
            for c0, c1 in ((150, 360), (HOLE_END, end)) if broken else ((150, end),):
                mesh.extrude_y(bm, line, Y(c0), Y(c1))


def _fine(bm):
    _lines(bm)
    grips.ribs(bm)


def _crisp(ob):
    """Marks the edges where the flat sides turn into the scallop, the pads and the sunk ovals, which slope too
    gently for the bevel to find. The ribs come out of the cut flat shaded: they are smoothed round the grips and
    keep their own edges."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.dissolve_degenerate(bm, dist=mm(0.03), edges=bm.edges)
    cut = {f for f in bm.faces if not f.smooth}
    for e in bm.edges:
        ours = [f in cut for f in e.link_faces]
        if any(ours) and (not all(ours) or not e.is_manifold or e.calc_face_angle() > math.radians(28)):
            e.smooth = False
    for f in cut:
        f.smooth = True
    for e in bm.edges:
        if e.is_manifold and any(abs(f.normal.x) > 0.9999 and abs(abs(f.calc_center_median().x) - x) < mm(0.05) for f in e.link_faces for x in (HALF, HALF + PAD_HIGH)):
            if e.calc_face_angle() > math.radians(19):
                e.smooth = False
    bm.to_mesh(ob.data)
    bm.free()


def build():
    body = made("Body", fuse(_side, _slab(SPINE, SPINE_HALF, mm(1.4)), _slab(SIGHT, SIGHT_HALF, mm(0.8), 1), _slab(ROOF, mm(5.0), mm(0.6), 1), _slab(DECK, DECK_HALF, mm(1.4)),
                             _slab(STOP, mm(6.4), mm(1.9)), _guard, _slab(NUB, NUB_HALF, mm(1.2), 1), grips.grip, grips.fore, _pads),
                shading.POLYMER, 0.3, angle=46, merge=mm(0.1), segments=1, first=(_scallop, _hollows, _ways), cut=_cuts)
    fine_cut(body, _fine)
    _crisp(body)
