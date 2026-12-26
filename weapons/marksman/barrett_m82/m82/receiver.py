"""The upper receiver, folded from one sheet, with the scope's mount and the bases it carries; and the
bolt carrier that runs in it."""
import math

from weapon_kit import mesh, shapes

from . import frame, shading, sheet, sights
from .frame import BORE_Z, FOOT, FRAME, P, Y, Z, made, mm, pts

SLOTS = [976.0 + 40.93 * i for i in range(8)]
SLOT = 15.0
PORT = [(466, 148.5, 3), (548, 148.5, 6), (590, 132.5, 8), (819, 132.5, 5), (819, 176, 0),
        (466, 176, 0)]
MOUNT = [(551, 84.5, 0.6), (746, 84.5, 0.6), (746, FOOT, 0), (551, FOOT, 0)]
MOUNT_HALF, RAIL_HALF = 12.4, 10.4
WINDOWS = [(561, 611.5), (622, 673.5), (683.5, 735)]
RAIL_NOTCHES = [607.5, 642.0, 699.5]
BRACKET = [(893, FOOT, 0), (893, 97.6, 0.4), (896, 99.6, 0.4), (922, 99.6, 0.4), (925, 97.6, 0.4), (925, FOOT, 0)]
HANDLE_ROW = 106.3
CARRIER = [(12.0, 119.5), (24.6, 153.0), (24.6, 160.0), (21.6, 161.0), (21.6, 166.5)]
CARRIER_COLS = (523.0, 808.0)
TAIL, TAIL_RINGS = 425.0, (510.0, 495.0, 484.0)


def hole(bm, at, r, half, segs=16):
    mesh.cylinder(bm, (-half, *at), (half, *at), r, segs)


def rail_section(z):
    """The rail that the scope's rings grip, down to the mount."""
    side = [(8.2, Z(86) - z), (8.2, -mm(3.3)), (RAIL_HALF, -mm(3.0)), (RAIL_HALF, 0.0)]
    side = [(mm(x), z + v) for x, v in side]
    return side + [(-x, v) for x, v in reversed(side)]


def _upper(bm):
    sheet.folded(bm, frame.UPPER, 3.4, mm(frame.SHEET), Y(frame.FRONT_COL), Y(frame.REAR_COL))
    front = Y(frame.FRONT_COL) + mm(1.5)
    sheet.plug(bm, frame.UPPER, 3.4, mm(1.2), front, front + mm(9))
    rear = Y(frame.REAR_COL) - mm(1.5)
    sheet.plug(bm, frame.UPPER, 3.4, mm(1.3), rear - mm(4), rear)
    mesh.slab(bm, pts(MOUNT), -mm(MOUNT_HALF), mm(MOUNT_HALF), mm(0.8), steps=1, segs=1)
    mesh.extrude_y(bm, rail_section(frame.RAIL_TOP), Y(743), Y(554))
    mesh.slab(bm, pts(BRACKET), -mm(8.6), mm(8.6), mm(1.0), steps=1, segs=1)
    sights.bases(bm)


def _top_slot(bm, col, r=mm(4.2), reach=mm(6.4), n=6):
    ring = []
    for end in (1, -1):
        for k in range(n + 1):
            a = math.pi * (k / n - 0.5)
            ring.append((end * r * math.sin(a), Y(col) + end * (reach + r * math.cos(a))))
    mesh.loft(bm, [[(x, y, z) for x, y in ring] for z in (Z(125), Z(104))])


def _upper_cuts(bm):
    mesh.cylinder(bm, (0, Y(1340), BORE_Z), (0, Y(1300), BORE_Z), mm(15.0), 40)
    mesh.prism(bm, mesh.fillet(pts(PORT), 0.0, segs=4), -mm(40), -mm(9))
    for c in SLOTS:
        side = [(c - SLOT, 129.4, 6.3), (c + SLOT, 129.4, 6.3), (c + SLOT, 147.0, 6.3), (c - SLOT, 147.0, 6.3)]
        mesh.prism(bm, mesh.fillet(pts(side), 0.0, segs=5), -mm(40), mm(40))
    for c in SLOTS:
        if not sights.covers(c):
            _top_slot(bm, c)
    for a, b in WINDOWS:
        r = 5.7
        mesh.prism(bm, mesh.fillet(pts([(a, 93, r), (b, 93, r), (b, 109, r), (a, 109, r)]), 0.0, segs=4), -mm(30), mm(30))
    for c in RAIL_NOTCHES:
        mesh.box(bm, (-mm(20), Y(c + 3.4), Z(76.4)), (mm(20), Y(c - 3.4), Z(60)))
    mesh.cylinder(bm, (0, Y(935), Z(HANDLE_ROW)), (0, Y(880), Z(HANDLE_ROW)), mm(3.9), 16)
    hole(bm, P(52, 155), mm(2.8), mm(40))


def _carrier(bm):
    side = [(mm(x), Z(r)) for x, r in CARRIER]
    mesh.extrude_y(bm, side + [(-x, z) for x, z in reversed(side)], Y(CARRIER_COLS[1]), Y(CARRIER_COLS[0]))
    # the recoil spring's housing behind and the bolt's head in front
    a, b = Y(CARRIER_COLS[0]) - mm(1), Y(TAIL)
    steps = [(a, mm(8.6))]
    for c in TAIL_RINGS:
        steps += [(Y(c + 1.4), mm(8.6)), (Y(c + 1.4) + mm(0.1), mm(10.4)), (Y(c - 1.4) - mm(0.1), mm(10.4)), (Y(c - 1.4), mm(8.6))]
    shapes.turned(bm, steps + [(b, mm(8.6))], Z(156), 16)
    shapes.turned(bm, [(Y(837), mm(10.0)), (Y(835), mm(11.5)), (Y(CARRIER_COLS[1]) + mm(1), mm(11.5))], BORE_Z, 16)


def _carrier_cuts(bm):
    # room for the magazine's lips and the cartridges between them
    mesh.box(bm, (-mm(19.8), Y(812), Z(170)), (mm(19.8), Y(560), Z(159.4)))


def _cocking(bm):
    line = mesh.fillet([(-22.0, 157.0, 0), (-36.0, 157.0, 5.0), (-37.4, 175, 40), (-37.6, 198.0, 0)], 0.0, segs=4, closed=False)
    path = [(mm(x), Y(795 + (r - 157) * 0.10), Z(r)) for x, r in line]
    mesh.sweep(bm, path, mm(3.7), 12)
    x, y, z = path[-1]
    mesh.lathe(bm, [(-mm(1.0), mm(3.7)), (mm(0.6), mm(4.3)), (mm(2.0), mm(4.1)), (mm(3.0), mm(2.9))], (x, y, z), (0, 0, -1), 12)


def build():
    made("Receiver", _upper, shading.RECEIVER, 0.45, segments=1, cut=_upper_cuts)
    at = (0.0, Y(CARRIER_COLS[1]), BORE_Z)
    carrier = made("BoltCarrier", _carrier, shading.CARRIER, 0.6, at, segments=1, cut=_carrier_cuts)
    shapes.crease(made("ChargingHandle", _cocking, shading.STEEL, 0.2, (0.0, Y(795), Z(157)), 179, segments=1, parent=carrier), 40)
