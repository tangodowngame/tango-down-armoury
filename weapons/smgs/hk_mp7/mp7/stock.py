"""The butt on its two bars, the end cap it slides through, and the cocking handle above it."""
import math

from weapon_kit import mesh
from weapon_kit.shapes import across, lerp_line, side_slab

from . import frame, shading
from .frame import P, Y, Z, by_row, made, mm, pts, px
from .receiver import BAR_ROWS, BAR_X, FOOT, REAR_SEAM, REAR_SIDE, ROD_R, ROD_ROW

CAP_REAR = 1232.0
CAP_ROWS = (105.4, 328.0)
SLOT = (1212.6, 1223.4, 130, 185)
BUFFER = (1228, 1261, 222.5, 278)
BUFFER_HALF = mm(8.0)

BACK = [(1348, 151.4), (1352, 154.2), (1355, 160), (1355.8, 168), (1355.2, 180), (1353.2, 200), (1350, 222), (1347, 248), (1345, 280), (1344, 312), (1344.2, 348),
        (1346.2, 380), (1350.2, 412), (1356, 441), (1362.8, 469), (1367.6, 484), (1369.4, 492.4), (1367.6, 499), (1362, 503.4), (1354, 505)]
FRONT = [(1233.6, 151.4), (1233.6, 180), (1233.6, 260), (1233.6, 318), (1234.4, 332), (1240, 349.4), (1251, 382), (1262, 415), (1270, 452), (1277, 475), (1283, 488.6), (1291, 497.6), (1301, 502.8),
         (1313, 505)]
BUTT_ROWS = (151.4, 153.4, 158, 166, 182, 210, 250, 332, 380, 424, 460, 480, 491, 498, 502.6, 505)
BUTT_HALF = [(151.4, 12.6), (153, 13.6), (156, 14.4), (161, 15.0), (168, 15.5), (194, 17.2), (210, 17.4), (332, 17.4), (440, 16.8), (505, 16.4)]
WEB = [(1238, 326, 0), (1232.6, 326, 0), (1232.6, 328.8, 0), (1219.6, 328.8, 0), (1219.8, 331, 0), (1240, 389, 0), (1273.6, 478, 0), (1278.6, 485.6, 0), (1286, 491, 0), (1310, 488, 0)]
WEB_HALF = mm(12.6)
WEB_WINDOWS = ([(1231.6, 362), (1238.6, 362), (1254.4, 404), (1247.4, 404)], [(1252, 416), (1259, 416), (1278, 468), (1271, 468)])
HOLES = (P(1336.4, 454), P(1343, 482))
HOLE_R = px(10.8)
TEETH, TEETH_ROWS = px(7.7), (160.0, 497.0)

NOSE_HALF = mm(15.85)
HANDLE = (1240.0, 1266.0, 93.0, 148.4)


def _cap(bm):
    def ring(cols, inset):
        side = [(r, x - inset) for r, x in REAR_SIDE[:-1]] + [(CAP_ROWS[0], 14.6 - inset)]
        low = CAP_ROWS[1] - mm(inset) / px(1)
        line = [(20.2 + x - inset, low - up) for x, up in FOOT] + [(x, r) for r, x in side]
        left = [(mm(x), Y(cols(r)), Z(r)) for x, r in line]
        return left + [(-x, y, z) for x, y, z in reversed(left)]

    def seam(row):
        return lerp_line(REAR_SEAM, row)
    mesh.loft(bm, [ring(lambda r: seam(r) + 0.2, 0.15), ring(lambda r: CAP_REAR, 0.15)])


def _box(bm, c0, c1, r0, r1, x0, x1):
    mesh.box(bm, (x0, Y(c0), Z(r1)), (x1, Y(c1), Z(r0)))


def _cap_cuts(bm):
    for s in (1, -1):
        _box(bm, 1195, 1250, BAR_ROWS[0] - 5.6, BAR_ROWS[1] + 5.6, *sorted((s * (BAR_X[0] - mm(1.5)), s * (NOSE_HALF + mm(0.3)))))
    y, z = P(1190, ROD_ROW)
    mesh.cylinder(bm, (0, y, z), (0, Y(1250), z), ROD_R + mm(0.5), 16)
    c0, c1, r0, r1 = SLOT
    line = [(*P(c, r), mm(0.9)) for c, r in ((c0, r1), (c1, r1), (c1, r0), (c0, r0))]
    mesh.prism(bm, mesh.fillet(line, 0.0, segs=2), mm(13.4), mm(30))
    # the butt's nose stands in the cap's rear face
    _box(bm, 1225.6, 1250, 158, 323, -NOSE_HALF - mm(0.3), NOSE_HALF + mm(0.3))
    # on the right the release lever lies in a deeper step
    _box(bm, 1211, 1240, 128, 194, -mm(30), -mm(16.95))


def _buffer(bm):
    c0, c1, r0, r1 = BUFFER
    mesh.slab(bm, pts([(c0, r0, 0), (c1, r0, 1), (c1, r1, 1), (c0, r1, 0)]), -BUFFER_HALF, BUFFER_HALF, mm(0.8), steps=1)


def _comb(bm, side, cols, rows, inner, valley, crest, tops, thick):
    """A slide with ribs across it, drawn as one section and run along the gun."""
    line = [(inner, rows[0]), (valley, rows[0])]
    for r in tops:
        line += [(valley, r), (crest, r), (crest, r + thick), (valley, r + thick)]
    line += [(valley, rows[1]), (inner, rows[1])]
    mesh.extrude_y(bm, [(side * mm(x), Z(r)) for x, r in line][::side], Y(cols[0]), Y(cols[1]))


def _release(bm):
    """The stock's catch: a ribbed slide on the left and a lever with a ribbed pad on the right."""
    c0, c1, _, _ = SLOT
    _comb(bm, 1, (c0 + 1, c1 - 1), (140, 184), 15.0, 15.8, 17.3, [141 + 3.8 * k for k in range(7)], 2.2)
    side_slab(bm, -1, pts([(1212.4, 132, 0), (1224, 132, 0), (1224, 169, 0), (1212.4, 169, 0)]), mm(17.4), mm(19.0), mm(0.5))
    _comb(bm, -1, (1216, 1236.6), (168, 191.4), 17.75, 20.3, 21.4, [171 + 4 * k for k in range(5)], 2)


def _butt(bm):
    front, back = by_row(FRONT), by_row(BACK)
    rings = []
    for row in BUTT_ROWS:
        h = mm(lerp_line(BUTT_HALF, row))
        y0, y1, z = Y(front(row)), Y(back(row)), Z(row)
        outline = [(h, y0, mm(1.6)), (h, y1, mm(5.0)), (-h, y1, mm(5.0)), (-h, y0, mm(1.6))]
        rings.append([(x, y, z) for x, y in mesh.fillet(outline, 0.0, steps=(1, 4, 4, 1))])
    mesh.loft(bm, rings)
    mesh.slab(bm, pts([(1227, 160, 0), (1238, 160, 0), (1238, 321, 0), (1227, 321, 0)]), -NOSE_HALF, NOSE_HALF, 0.0)
    mesh.slab(bm, pts(WEB), -WEB_HALF, WEB_HALF, 0.0)


def _butt_cuts(bm):
    c0, c1, r0, r1 = BUFFER
    _box(bm, 1210, c1 + 2, r0 - 2.4, r1 + 2.4, -BUFFER_HALF - mm(0.6), BUFFER_HALF + mm(0.6))
    for at in HOLES:
        across(bm, at, HOLE_R, -mm(30), mm(30), 20)
    for window in WEB_WINDOWS:
        for s in (1, -1):
            mesh.prism(bm, mesh.fillet([P(*p) for p in window], mm(0.8), segs=2), *sorted((s * mm(9.6), s * mm(30))))


def _bars(bm):
    r0, r1 = BAR_ROWS
    for s in (1, -1):
        rings = []
        x0, x1 = BAR_X
        for col, inset in ((448, mm(0.8)), (450.4, 0.0), (1236, 0.0)):
            line = [(x1 - inset, Z(r1) + inset, mm(1.6)), (x1 - inset, Z(r0) - inset, mm(1.6)), (x0 + inset, Z(r0) - inset, mm(0.8)), (x0 + inset, Z(r1) + inset, mm(0.8))]
            rings.append([(s * x, Y(col), z) for x, z in mesh.fillet(line, 0.0, steps=(3, 3, 1, 1))])
        mesh.loft(bm, rings)


def _handle(bm):
    c0, c1, r0, r1 = HANDLE
    # seen from above: a wide T whose wings are ribbed ahead of a plain rear edge
    half = [(mm(4.6), 1234.0), (mm(12.0), 1235.0), (mm(17.0), 1238.0), (mm(18.4), 1246.4), (mm(18.4), 1259.0), (mm(15.6), c1)]
    plan = half + [(-x, c) for x, c in reversed(half)]
    rings = []
    for row, inset in ((r0, mm(1.3)), (r0 + 1.6, mm(0.4)), (r0 + 4.4, 0.0), (r1 - 4.0, 0.0), (r1 - 1.4, mm(0.4)), (r1, mm(1.2))):
        line = mesh.offset([(x, Y(c)) for x, c in plan], inset) if inset else [(x, Y(c)) for x, c in plan]
        rings.append([(x, y, Z(row)) for x, y in line])
    mesh.loft(bm, rings)
    link = [(1226.4, 104.6, 0), (1226.4, 97, 1.4), (1229, 95, 0.6), (1240, 95, 0), (1240, 104.6, 0)]
    mesh.slab(bm, pts(link), -mm(4.8), mm(4.8), mm(0.6), steps=1)


def _handle_cuts(bm):
    for k in range(5):
        c = 1237.4 + 3.4 * k
        for s in (1, -1):
            _box(bm, c, c + 1.5, 88, 152, *sorted((s * mm(16.4 + min(k, 2) * 0.75), s * mm(30))))


def _rod(bm):
    z = Z(ROD_ROW)
    mesh.lathe(bm, [(0, ROD_R - mm(0.5)), (mm(0.5), ROD_R), (Y(1240) - Y(368), ROD_R)], (0, Y(368), z), (0, 1, 0), 14)


def build():
    polymer = shading.POLYMER
    made("EndCap", _cap, polymer, 0.35, segments=1, angle=35, cut=_cap_cuts)
    made("Buffer", _buffer, polymer, 0.2, segments=1, angle=60)
    made("StockRelease", _release, shading.CONTROL, 0.2, segments=1)
    at = (0.0, *P(1290, 199))
    butt = made("Stock", _butt, shading.BUTT, 0.35, at, merge=mm(0.12), segments=1, cut=_butt_cuts)
    made("StockBars", _bars, shading.BAR, 0.2, at, segments=1, angle=60, parent=butt)
    grip = (0.0, *P(1250, 120))
    handle = made("CockingHandle", _handle, polymer, 0.25, grip, segments=1, cut=_handle_cuts)
    made("CockingRod", _rod, shading.STEEL, 0.2, grip, segments=1, angle=60, parent=handle)
