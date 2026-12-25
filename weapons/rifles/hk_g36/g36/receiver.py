"""The receiver with its magazine well, the front mount for the carry handle, and the bolt
carrier with the charging handle that rides on it."""
import math

from weapon_kit import mesh

from magazines import g36_30

from . import frame, shading
from .frame import BODY, BORE_Z, C, K, R, made, mm, pts
from .shapes import both, ringed_pin, side_slab

HUMP, FRONT = "hump", "front"
# round the outside, clockwise from the front; the two tops change height across the gun
OUTLINE = [(K, 1036, FRONT, 0), (K, 1822, FRONT, 0), (K, 1822, HUMP, 0.8), (K, 2312, HUMP, 0.5),
           (K, 2312, 549, 1.5), (K, 2243, 549, 2), (K, 2168, 474, 4), (K, 2150, 466, 6),
           (K, 1996, 466, 5), (K, 1982, 480, 5), (K, 1982, 605, 0.5), (K, 1851, 592, 1),
           (C, 1154, 379, 6), (C, 1121, 378, 1), (C, 1121, 341, 1),
           (K, 1466, 500, 3), (K, 1444, 520, 4), (K, 1446, 588, 2), (K, 1420, 560, 6),
           (K, 1396, 546, 4), (K, 1330, 500, 0), (K, 1290, 345, 0), (K, 1036, 345, 0)]
# half width, how far the rest of the outline is drawn in, and the row of each top
LAYERS = [(21.0, 1.1, {HUMP: 335, FRONT: 337}), (20.7, 0.35, {HUMP: 321, FRONT: 323}),
          (19.8, 0.0, {HUMP: 309, FRONT: 314}), (17.6, 0.0, {HUMP: 297, FRONT: 312}),
          (15.4, 0.0, {HUMP: 291, FRONT: 312}), (14.6, 0.0, {HUMP: 264, FRONT: 312}),
          (12.6, 0.0, {HUMP: 256, FRONT: 312})]
PORT = [(1009, 214, 1.8), (1216, 214, 1.0), (1216, 248, 1.0), (1009, 248, 1.8)]
WELL = [(828, 353, 5), (846, 344.5, 2), (1117.5, 344.5, 1), (1117.5, 382, 1), (1150, 383, 6),
        (1150, 424, 6), (1146, 500, 1), (1146, 513, 2), (1086, 509.5, 1), (859, 457, 1.5),
        (838, 424, 6), (826, 404, 3)]
TAB = [(1055, 383, 1.5), (1146, 383, 6.6), (1149, 419, 6.6), (1055, 419, 1.5)]
GUARD_PIN, WELL_PIN = K.P(1397, 507), C.P(833, 383)
MOUNT_PIN = K.P(965, 297)
CARRIER_X, CARRIER_RIGHT, CARRIER_TOP_X = mm(11.6), mm(16.4), mm(8.6)
REAR_PIN = K.P(2230, 489)
KNUCKLES, STOCK_KNUCKLES = ((136, 165), (215, 243), (288, 324)), ((165, 215), (243, 288))
PLATE = [(2288, 361, 0), (2344, 361, 4), (2366, 408, 3), (2390, 512, 6), (2376, 548, 3),
         (2288, 548, 0)]


def _layer(inset, tops):
    line = [(*f.P(c, tops.get(r, r)), r in tops) for f, c, r, _ in OUTLINE]
    flat = [(y, z) for y, z, _ in line]
    moved = mesh.offset(flat, mm(inset)) if inset else flat
    kept = [(m[0], z if top else m[1]) for m, (_, z, top) in zip(moved, line)]
    steps = [2 if k else 0 for *_, k in OUTLINE]
    out = []
    for i, ((y, z), n) in enumerate(zip(kept, steps)):
        if not n:
            out.append((y, z))
            continue
        near = [kept[i - 1], (y, z), kept[(i + 1) % len(kept)]]
        turn = mesh.fillet([(*near[0], 0), (y, z, mm(OUTLINE[i][3])), (*near[2], 0)], 0.0,
                           closed=False, steps=[0, n, 0])[1:-1]
        out += turn if len(turn) == n + 1 else [(y, z)] * (n + 1)
    return out


def shell(bm):
    layers = [(mm(x), _layer(ins, tops)) for x, ins, tops in LAYERS]
    layers += [(-x, line) for x, line in reversed(layers)]
    mesh.loft(bm, [[(x, y, z) for y, z in line] for x, line in layers])


def knuckle(bm, row0, row1, reach, out):
    """A hinge knuckle between two rows of the right-side picture, with its web back to `reach`
    standing `out` beyond the axis."""
    r = frame.HINGE_R
    z0, z1 = R.Z(row1) + mm(0.2), R.Z(row0) - mm(0.2)
    x, y = -frame.HINGE_X, frame.HINGE_Y
    e = mm(0.7)
    mesh.lathe(bm, [(0, 0), (0, r - e), (e, r), (z1 - z0 - e, r), (z1 - z0, r - e),
                    (z1 - z0, 0)], (x, y, z0), (0, 0, 1), 16)
    y0, y1 = sorted((y + math.copysign(mm(3), reach - y), reach))
    mesh.slab(bm, [(y0, z0 + mm(1.4), 0), (y1, z0 + mm(1.4), 0), (y1, z1 - mm(1.4), 0),
                   (y0, z1 - mm(1.4), 0)], x - out, -mm(10.0), mm(1.2), steps=1)


def _deflector(bm):
    """The spent-case deflector behind the port: a ridge that dies away downwards."""
    rings = []
    for row, out, near, far in ((201, 7.0, 1004, 958), (207, 8.6, 1005, 954), (243, 8.6, 1005, 954),
                                (268, 0.5, 998, 966)):
        z = R.Z(row)
        x = -BODY + mm(3)
        rings.append([(x, R.Y(near), z), (-BODY - mm(out), R.Y(988), z),
                      (-BODY - mm(out), R.Y(978), z), (x, R.Y(far), z)])
    mesh.loft(bm, rings)


def _receiver(bm):
    shell(bm)
    mesh.slab(bm, pts(K, [(2150, 262, 0), (2206, 240, 1), (2300, 240, 1), (2306, 262, 0)]),
              -mm(8), mm(8), mm(1.0), steps=1)
    _deflector(bm)
    for rows in KNUCKLES:
        knuckle(bm, *rows, K.Y(2262), mm(3.3))
    side_slab(bm, 1, pts(K, PLATE), mm(15.5), mm(24.6), mm(1.6))
    hook = pts(K, [(2214, 356, 1), (2232, 351, 1.5), (2309, 351, 1.5), (2309, 377, 1.5),
                   (2222, 380, 2)])
    side_slab(bm, 1, hook, mm(18), mm(31.4), mm(1.6))


def _receiver_cuts(bm):
    for row0, row1 in STOCK_KNUCKLES:
        mesh.cylinder(bm, (-frame.HINGE_X, frame.HINGE_Y, R.Z(row1) - mm(0.4)),
                      (-frame.HINGE_X, frame.HINGE_Y, R.Z(row0) + mm(0.4)),
                      frame.HINGE_R + mm(0.6), 20)
    slot = [(K.Y(1384), K.Z(300)), (K.Y(1384), K.Z(330)), (K.Y(2296), K.Z(330)),
            (K.Y(2296), K.Z(267)), (K.Y(1700), K.Z(267))]
    mesh.prism(bm, slot, -CARRIER_TOP_X - mm(0.7), CARRIER_TOP_X + mm(0.7))
    room = [K.P(1386, 324), K.P(2250, 324), K.P(2250, 456), K.P(1386, 456)]
    mesh.prism(bm, room, -CARRIER_RIGHT - mm(2.0), mm(12.5))
    mesh.prism(bm, mesh.fillet(pts(R, PORT), 0.0), -mm(26), -mm(13))
    mesh.cylinder(bm, (0, K.Y(1370), BORE_Z), (0, K.Y(1400), BORE_Z), mm(5.4), 16)
    g36_30.pocket(bm, frame.MAG_CATCH, above=mm(70), below=mm(-4), grow=mm(2.0))
    window = pts(K, [(2320, 420, 1.6), (2352, 420, 1.6), (2352, 497, 1.6), (2320, 497, 1.6)])
    mesh.prism(bm, mesh.fillet(window, 0.0), mm(17), mm(30))
    mesh.prism(bm, [K.P(1952, 570), K.P(1995, 570), K.P(1995, 615), K.P(1952, 615)], -mm(6.2), mm(6.2))


def _well(bm):
    mesh.slab(bm, pts(C, WELL), -frame.WELL, frame.WELL, mm(1.4), steps=2)
    # a lip up inside the receiver, so no light shows through the join
    lip = pts(C, [(840, 334, 0), (1127, 334, 0), (1127, 374, 0), (1160, 374, 0), (1160, 430, 0),
                  (1120, 430, 0), (840, 400, 0)])
    mesh.slab(bm, lip, -mm(16.4), mm(16.4), 0.0)
    both(bm, lambda b, s: side_slab(b, s, pts(C, TAB), mm(17), mm(21.4), mm(1.0), 1))


def _well_cuts(bm):
    g36_30.pocket(bm, frame.MAG_CATCH, above=mm(70), below=mm(30))


def _mount(bm):
    rows = ((262, 17.6, 926, 1034), (266, 18.8, 922, 1036), (300, 19.6, 922, 1036),
            (345, 21.0, 930, 1036), (392, 21.6, 946, 1036))
    mesh.loft(bm, [[(s * mm(x), K.Y(c), K.Z(r)) for s, c in
                    ((1, a), (1, b), (-1, b), (-1, a))] for r, x, a, b in rows])


def _mount_cuts(bm):
    def notch(b, s):
        mesh.prism(b, [K.P(998, 250), K.P(1029, 250), K.P(1029, 333), K.P(998, 333)],
                   *sorted((s * mm(16.4), s * mm(30))))
    both(bm, notch)


def _pins(bm):
    for side in (1, -1):
        ringed_pin(bm, side, frame.WELL + mm(1.8), frame.WELL_PIN, mm(4.4), mm(2.2))
        ringed_pin(bm, side, BODY, REAR_PIN, mm(5.6), mm(2.6))
        ringed_pin(bm, side, mm(19.3), MOUNT_PIN, mm(3.8), mm(2.0))
        for x, at, r in ((frame.WELL, WELL_PIN, mm(4.0)), (mm(26.0), GUARD_PIN, mm(5.2))):
            e = mm(0.6)
            mesh.lathe(bm, [(-mm(3), 0), (-mm(3), r), (mm(1.6) - e, r), (mm(1.6), r - e),
                            (mm(1.6), 0)], (side * x, *at), (side, 0, 0), 16)


def _carrier(bm):
    body = pts(K, [(1392, 326, 1), (1890, 326, 1), (1890, 438, 2), (1392, 438, 2)])
    mesh.slab(bm, body, -CARRIER_RIGHT, CARRIER_X, mm(1.2), steps=1)
    top = pts(K, [(1398, 280, 0), (1500, 278, 0), (1520, 272.5, 0), (1884, 272.5, 1),
                  (1884, 340, 0), (1398, 340, 0)])
    mesh.slab(bm, top, -CARRIER_TOP_X, CARRIER_TOP_X, mm(2.2), steps=2)
    e = mm(0.5)
    r = mm(2.6)
    mesh.lathe(bm, [(-mm(2), 0), (-mm(2), r), (mm(1.4) - e, r), (mm(1.4), r - e), (mm(1.4), 0)],
               (-CARRIER_RIGHT, *R.P(1028, 223)), (-1, 0, 0), 14)
    neck = pts(K, [(1313, 283.5, 0.5), (1398, 283.5, 0), (1398, 308, 0), (1354, 308, 1),
                   (1354, 292, 0.5), (1313, 292, 0.5)])
    mesh.slab(bm, neck, -mm(4.0), mm(4.0), mm(0.8), steps=1)


def _handle(bm):
    paddle = pts(K, [(1158, 276.5, 1.2), (1311, 276.5, 0.8), (1311, 293.5, 0.5), (1351, 293.5, 0.5),
                     (1351, 307.5, 0.5), (1158, 307.5, 1.2)])
    mesh.slab(bm, paddle, -mm(5.4), mm(5.4), mm(1.3), steps=2)
    y, z = K.P(1364, 292)
    mesh.lathe(bm, [(-mm(2.4), 0), (-mm(2.4), mm(6.6)), (mm(5.2), mm(6.6)), (mm(5.8), mm(5.8)),
                    (mm(5.8), 0)], (0, y, z), (0, 0, 1), 16)


def build():
    poly, steel = shading.POLYMER, shading.STEEL
    made("Receiver", _receiver, poly, 0.45, segments=1, cut=_receiver_cuts, merge=mm(0.2))
    made("MagWell", _well, poly, 0.4, segments=1, cut=_well_cuts, merge=mm(0.15))
    made("HandleMount", _mount, poly, 0.6, segments=1, cut=_mount_cuts)
    made("Pins", _pins, steel, 0.25, angle=179.0)
    y = K.Y(1392)
    made("BoltCarrier", _carrier, shading.CARRIER, 0.3, (0.0, y, BORE_Z), segments=1)
    made("ChargingHandle", _handle, poly, 0.3, (0.0, *K.P(1364, 292)), segments=1)
