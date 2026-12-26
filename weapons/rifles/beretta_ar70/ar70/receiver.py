"""The two pressed steel housings with their rivets, and the bolt carrier with its handle."""
import math

from mathutils import Vector
from weapon_kit import mesh
from weapon_kit.maker import TURNED
from weapon_kit.shapes import crease, lerp_line, side_slab

from . import frame, shading
from .frame import LOWER, P, Y, Z, capsule, made, mm, pts, section

FRONT, REAR = 494.5, 742.0
# half the upper's section, (half width in mm, row): a flange, a side that leans in, a round shoulder
SIDE = [(24.0, 94.3), (24.0, 76.6), (23.1, 75.6), (22.5, 67), (21.6, 60.5), (19.8, 56.0), (17.0, 53.0),
        (13.6, 51.4), (10.0, 51.0)]
CAVITY = [(-18.6, 73.5), (-18.6, 60.0), (-16.4, 55.0), (15.0, 55.0), (15.0, 73.5)]
CARRIER = [(-18.0, 72.6), (-18.0, 60.4), (-15.6, 56.2), (14.2, 56.2), (14.2, 72.6)]
PORT = pts((521, 56.8), (574.5, 56.8), (574.5, 71, 6), (521, 71))
SLOT = pts((570, 56.8), (668, 56.8), (668, 64.6), (570, 64.6))
# the strip that covers the slot behind the port, standing off the shoulder
COVER = [(13.0, 53.0), (13.4, 50.6), (18.2, 51.6), (21.6, 54.8), (23.6, 59.6), (24.6, 65.2), (22.0, 65.2),
         (19.6, 58.0), (17.6, 55.0)]
POCKET = (529.4, 595.6)  # columns of the magazine well
POCKET_HALF = mm(13.5)

LOWER_LINE = pts((495.6, 97), (495.6, 111, 1), (501.5, 117.5, 6), (521, 136.6, 3), (601, 136.6), (603, 134.6),
                 (749.8, 134.6), (749.8, 97))
FLOOR = pts((598, 130), (752, 130), (750.6, 142.6, 3.8), (736, 143.2, 2), (600, 141.4, 3.8))
SILL = pts((506, 112), (499.4, 117.4, 1), (516.6, 142.2, 2), (528.4, 144, 1.5), (529.6, 134), (520, 130))
HEEL = pts((744, 119.6), (753, 119.6, 0.8), (753, 134.4, 0.8), (749.6, 141, 0.8), (744, 141))
GROOVES = {1: ((532.0, 592.0, 100.2, 105.0), (532.0, 570.0, 123.2, 128.0)),
           -1: ((533.0, 594.0, 100.2, 105.0), (533.0, 594.0, 123.2, 128.0))}
RIVET_R, RIVET_HIGH = mm(3.8), mm(1.7)
UPPER_RIVETS = ((504.6, 57), (504.8, 70.6), (504.8, 83.6), (538.5, 83.6), (609, 83.6), (662, 83.6), (726.5, 83.6))
LOWER_RIVETS = {1: ((741.6, 108.6), (728.2, 121), (741.4, 130)),
                -1: ((742, 103), (729.2, 103), (729.2, 116), (742, 127.4), (602.6, 104), (602.6, 128))}
FRONT_PIN = (517.6, 104.2)
HANDLE_COL = 529.5
HANDLE_FOOT, HANDLE_TIP = (-15.0, 64.2), (-47.6, 39.4)  # x in mm, row


def side_at(row):
    """The upper's half width at a row, and how steeply it leans."""
    line = sorted((r, x) for x, r in SIDE)
    x = lerp_line(line, row)
    return mm(x), (lerp_line(line, row + 1) - lerp_line(line, row - 1)) / (2 * frame.px(1) * 1000)


def _upper(bm):
    mesh.extrude_y(bm, section(*SIDE), Y(REAR), Y(FRONT))


def _cavity(bm):
    mesh.extrude_y(bm, [(mm(x), Z(r)) for x, r in CAVITY], Y(516), Y(672))
    c0, c1 = POCKET
    wide = POCKET_HALF + mm(1.3)
    mesh.box(bm, (-wide, Y(c0 - 1.4), Z(100)), (wide, Y(c1 + 1.4), Z(70)))


def _port(bm):
    side_slab(bm, -1, PORT, mm(12), mm(40), segs=4)


def _slot(bm):
    side_slab(bm, -1, SLOT, mm(12), mm(40))


def _cover(bm):
    mesh.extrude_y(bm, [(-mm(x), Z(r)) for x, r in COVER], Y(740.5), Y(612))


def _panel(bm):
    """A raised panel on the strip's shoulder."""
    a, b = Vector((-mm(21.6), Z(54.8))), Vector((-mm(23.6), Z(59.6)))
    along = (b - a).normalized()
    out = Vector((-along.y, along.x)) if along.y > 0 else Vector((along.y, -along.x))
    mid, half, r = (a + b) / 2, mm(1.9), mm(1.9)
    y0, y1 = Y(615), Y(661)
    line = mesh.fillet([(y0, -half, 0.45 * r), (y1, -half, r), (y1, half, r), (y0, half, 0.45 * r)], 0.0, 4)
    rings = []
    for lift, inset in ((-mm(0.8), 0.0), (mm(1.0), 0.0), (mm(1.4), mm(0.5))):
        ring = []
        for y, t in mesh.offset(line, inset) if inset else line:
            q = mid + along * t + out * lift
            ring.append((q.x, y, q.y))
        rings.append(ring)
    top = mesh.loft(bm, rings)[-1]
    # the top in strips across, as one long face bakes with specks along its triangles
    bm.faces.remove(next(f for f in top[0].link_faces if len(f.verts) == len(top)))
    n = len(top)
    for i in range(n // 2 - 1):
        bm.faces.new((top[i], top[i + 1], top[n - 2 - i], top[n - 1 - i]))


def _rear(bm):
    """The block that closes the upper housing, falling away towards the stock."""
    foot = 97.0
    rings = []
    for col, top, inset in ((738, 52.2, 1.0), (742.4, 52.2, 1.0), (744.0, 54.8, 1.2), (747.6, 65.6, 1.8), (749.4, 69.0, 2.6)):
        k = (foot - top) / (foot - 51.0)
        rings.append([(x, Y(col), z) for x, z in section(*((x - inset, foot - (foot - r) * k) for x, r in [(24.0, 95.6), *SIDE[1:]]))])
    mesh.loft(bm, rings)


def _lower(bm):
    mesh.slab(bm, LOWER_LINE, -LOWER, LOWER, mm(2.0), steps=2, segs=4)
    mesh.box(bm, (-mm(21.4), Y(498), Z(102)), (mm(21.4), Y(746), Z(91)))
    mesh.slab(bm, FLOOR, -mm(16.5), mm(16.5), mm(3.2), steps=2, segs=2)
    mesh.slab(bm, SILL, -mm(17.5), mm(17.5), mm(1.2), steps=1, segs=3)
    mesh.slab(bm, HEEL, -mm(20.0), mm(20.0), mm(1.4), steps=1)


def _well(bm):
    c0, c1 = POCKET
    mesh.box(bm, (-POCKET_HALF, Y(c0), Z(160)), (POCKET_HALF, Y(c1), Z(80)))
    mesh.box(bm, (-mm(4.4), Y(661), Z(150)), (mm(4.4), Y(645), Z(124)))


def _grooves(bm):
    for side, lines in GROOVES.items():
        for a, b, r0, r1 in lines:
            mesh.flared_cut(bm, capsule(a, b, r0, r1), side * (LOWER - mm(1.8)), side * LOWER, mm(0.7), steps=1, segs=4)


def _dome(bm, side, x, at, lean=0.0, r=RIVET_R, high=RIVET_HIGH, segs=10):
    mesh.lathe(bm, [(-mm(1.0), r), (high * 0.4, r), (high, r * 0.6), (high, 0)],
               (side * x, *P(*at)), Vector((side, 0, lean)).normalized(), segs)


def _rivets(bm):
    for side in (1, -1):
        for at in UPPER_RIVETS:
            x, lean = side_at(at[1])
            _dome(bm, side, x, at, lean)
        for at in LOWER_RIVETS[side]:
            _dome(bm, side, LOWER, at)
    _dome(bm, 1, side_at(89)[0], (589.4, 89), r=mm(2.8), high=mm(1.4))
    for side in (1, -1):
        _dome(bm, side, side_at(89)[0], (674, 89.4), r=mm(1.9), high=mm(1.3), segs=8)


def _head(bm, side, x, at, r, high, dish=0.0, segs=14):
    """A flat pin head, with a hollow in its middle if it has one."""
    line = [(-mm(1.0), r), (high - mm(0.5), r), (high, r - mm(0.5))]
    line += [(high, dish), (mm(1.15), dish * 0.8), (mm(1.15), 0)] if dish else [(high, 0)]
    mesh.lathe(bm, line, (side * x, *P(*at)), (side, 0, 0), segs)


def _pins(bm):
    """The cross pins; the front one goes through a tab that laps down over the lower housing."""
    tab = pts((508.4, 88.6, 1.2), (526.8, 88.6, 1.2), (526.8, 113.4, 8.9), (508.4, 113.4, 8.9))
    side_slab(bm, 1, tab, mm(22), LOWER + mm(1.5), mm(0.5), segs=6)
    _head(bm, 1, LOWER + mm(1.5), FRONT_PIN, mm(4.0), mm(2.0), mm(2.2))
    _head(bm, -1, LOWER, (517.4, 105.6), mm(6.2), mm(1.4), segs=18)
    _head(bm, -1, LOWER, (511.4, 121.6), mm(3.0), mm(2.0), mm(1.6))
    for side in (1, -1):
        _head(bm, side, LOWER, (654.8, 116.4), mm(3.0), mm(1.9), mm(1.2))
    _head(bm, 1, LOWER, (728.8, 105), mm(3.8), mm(2.0), mm(2.0))


def _carrier(bm):
    mesh.extrude_y(bm, [(mm(x), Z(r)) for x, r in CARRIER], Y(592), Y(522.4))


def _carrier_cuts(bm):
    mesh.cylinder(bm, (0, Y(518), frame.BORE_Z), (0, Y(560), frame.BORE_Z), mm(9), 20)
    mesh.box(bm, (-mm(30), Y(556), Z(66.8)), (-mm(16.6), Y(552), Z(50)))


def _handle(bm):
    """A post that leans out and up from the slot, ending in a hollow-faced cap."""
    a, b = (Vector((mm(x), Y(HANDLE_COL), Z(r))) for x, r in (HANDLE_FOOT, HANDLE_TIP))
    n = (b - a).length
    line = [(0, 0), (0, mm(2.3)), (mm(12.4), mm(2.3)), (mm(13.2), mm(4.9)), (mm(15.2), mm(4.9)), (mm(16.2), mm(3.9)),
            (n - mm(7.0), mm(3.7)), (n - mm(5.4), mm(5.2)), (n - mm(0.7), mm(5.5)), (n, mm(4.9)), (n, mm(3.9)),
            (n - mm(1.6), mm(3.5)), (n - mm(1.6), 0)]
    mesh.lathe(bm, line, a, b - a, 16)


def build():
    steel = shading.RECEIVER
    made("Upper", _upper, steel, 0.4, segments=1, first=(_cavity, _port), cut=_slot)
    made("RearBlock", _rear, steel, 0.4, segments=1)
    made("SlotCover", _cover, steel, 0.3, segments=1)
    made("SlotPanel", _panel, steel, 0.1, angle=TURNED, segments=1)
    made("Lower", _lower, steel, 0.4, segments=1, first=(_well,), cut=_grooves)
    made("Rivets", _rivets, shading.STEEL, 0.1, angle=TURNED, segments=1)
    crease(made("Pins", _pins, shading.STEEL, 0.1, angle=TURNED, segments=1), 34)
    origin = (0.0, Y(HANDLE_COL), frame.BORE_Z)
    carrier = made("BoltCarrier", _carrier, shading.PHOSPHATE, 0.3, origin, segments=1, cut=_carrier_cuts)
    made("CockingHandle", _handle, shading.PHOSPHATE, 0.2, origin, angle=60, segments=1, parent=carrier)
