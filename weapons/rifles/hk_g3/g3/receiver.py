import math

from weapon_kit import hk, mesh
from weapon_kit.scene import finish, part

from . import frame, furniture, lower, shading
from .frame import P, Y, Z, mm
from .settle import settle

WELL = [(983, 152, 2), (1147, 152, 2), (1140, 200, 4), (1128, 250, 2), (1118, 247.5, 1),
        (985, 195, 3)]
PANEL = [(1003, 163, 5), (1121, 163, 5), (1126, 214, 5), (1111, 226, 6), (1008, 190, 7)]
PANEL_X = frame.WELL_HALF + mm(1.2)
POCKET_HALF = mm(13.4)
BRIDGE_HALF = mm(10.4)
CHANNEL = (1000, 1516, 118.5, 138.5)
CHANNEL_DEPTH = (mm(3.4), mm(3.4))
CLAW = ((1200, 1235), (1338, 1371))
CLAW_ROWS = (71, 85)
PORT = (1000, 1152, 75, 105)
SLOT = (556, 868)
TUBE_FRONT = 300.0
SLEEVE = (846.0, 962.0)
CARRIER_REAR = 1330.0
CAP_GROW = mm(0.8)
CAP_FALL = ((1512, 0.4), (1521, 1.7), (1531, 4.0), (frame.RECEIVER_REAR, 6.9))


def _px(points):
    return [(*P(c, r), mm(k)) for c, r, k in points]


def _ring(at, grow=0.0):
    side = []
    n = len(frame.SECTION)
    pts = [(mm(x), mm(z)) for x, z in frame.SECTION]
    for i, (x, z) in enumerate(pts):
        if grow:
            (xa, za), (xb, zb) = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
            dx, dz = xb - xa, zb - za
            k = grow / math.hypot(dx, dz)
            x, z = (0.0, z + grow) if i == 0 else (x - dz * k, z + dx * k)
        side.append((x, frame.BORE_Z + z))
    right = [(x, at(z), z) for x, z in reversed(side)]
    return right + [(-x, y, z) for x, y, z in reversed(right[:-1])]


def _smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def _cap_front(z):
    """The end cap laps over the receiver along an S: further back at the crown."""
    t = _smooth((z - Z(122)) / (Z(94) - Z(122)))
    return Y(frame.CAP_LOW) + (Y(frame.CAP_TOP) - Y(frame.CAP_LOW)) * t


def _core(ring, forward=0.0):
    """The ring drawn in round the bore, so that a curved end closes in quads."""
    mid = Z(118)
    return [(x * 0.52, y - forward, mid + (z - mid) * 0.84) for x, y, z in ring]


def _receiver(bm):
    end = _ring(_cap_front)
    mesh.loft(bm, [_ring(lambda z: Y(frame.RECEIVER_FRONT)), end, _core(end)])
    mesh.slab(bm, _px(WELL), -frame.WELL_HALF, frame.WELL_HALF, mm(1.5), steps=2)
    bridge = [(1136, 155, 1), (1172, 155, 1), (1172, 247, 1), (1128, 247, 1)]
    mesh.slab(bm, _px(bridge), -BRIDGE_HALF, BRIDGE_HALF, mm(1.0), steps=1)
    for side in (1, -1):
        x0, x1 = sorted((side * (frame.WELL_HALF - mm(2.5)), side * PANEL_X))
        mesh.slab(bm, _px(PANEL), x0, x1, mm(1.0), steps=1)


def _channel(bm, inset=0.0):
    c0, c1, r0, r1 = CHANNEL
    for side in (1, -1):
        hk.pressed_channel(bm, side, frame.RECEIVER_HALF + inset, Y(c0), Y(c1), Z(r1), Z(r0),
                           tuple(d + inset for d in CHANNEL_DEPTH), mm(3.0), mm(1.2), 5)


def _receiver_cuts(bm):
    _channel(bm)
    lower.pin_hole(bm, lower.HOUSING_PIN, mm(4.6))
    pocket = [(990, 262, 0), (1124.5, 262, 0), (1131, 140, 0), (996.5, 140, 0)]
    mesh.prism(bm, [p[:2] for p in _px(pocket)], -POCKET_HALF, POCKET_HALF)
    y0, y1 = Y(966), Y(1428)
    mesh.cylinder(bm, (0, y0, frame.BORE_Z), (0, y1, frame.BORE_Z), mm(12.4), 16)
    mesh.cylinder(bm, (0, y0, frame.TUBE_Z), (0, y1, frame.TUBE_Z), mm(8.6), 12)
    mesh.box(bm, (-mm(5.6), y0 + mm(0.5), frame.BORE_Z + mm(6)),
             (mm(5.6), y1 - mm(0.5), frame.TUBE_Z - mm(2)))
    c0, c1, r0, r1 = PORT
    port = [(*P(c0, r0), mm(6)), (*P(c1, r0), mm(6)), (*P(c1, r1), mm(6)), (*P(c0, r1), mm(6))]
    mesh.prism(bm, mesh.fillet(port, 0.0, 5), -frame.RECEIVER_HALF - mm(5), -mm(4))
    r0, r1 = CLAW_ROWS
    for c0, c1 in CLAW:
        for side in (1, -1):
            x0, x1 = sorted((side * mm(11.0), side * mm(16)))
            dent = [(*P(c, r), mm(1.5)) for c, r in ((c0, r0), (c1, r0), (c1, r1), (c0, r1))]
            mesh.slab(bm, dent, x0, x1, mm(0.8), steps=1)


def _cap(bm):
    def at(col):
        return lambda z: Y(col)
    lip = _ring(_cap_front, CAP_GROW)
    rings = [_core(lip, mm(2.0)), _core(lip), lip, _ring(at(1504), CAP_GROW)]
    for col, drop in CAP_FALL:
        full = _smooth((col - 1506) / (frame.RECEIVER_REAR - 1506))
        ring = []
        for x, y, z in _ring(at(col), CAP_GROW):
            z -= mm(drop) * max(0.0, (z - frame.BORE_Z) / mm(37.4)) ** 2
            if abs(x) > mm(9):
                stock = max(abs(x), furniture.half_at(furniture.COLS[0], z, mm(0.9)))
                x = math.copysign(abs(x) + (stock - abs(x)) * full, x)
            ring.append((x, y, z))
        rings.append(ring)
    mesh.loft(bm, rings)
    arms = [(1421, 157, 1), (1541, 157, 1), (1541, 198, 2), (1421, 198, 2)]
    mesh.slab(bm, _px(arms), -frame.ARM_HALF, frame.ARM_HALF, mm(1.2), steps=1)


def _cap_cuts(bm):
    _channel(bm, CAP_GROW)
    for at in lower.ARM_PINS:
        lower.pin_hole(bm, at, mm(4.4))
    for side in (1, -1):
        x0, x1 = sorted((side * mm(8.8), side * mm(16)))
        dimple = [(*P(1450, 84), mm(2)), (*P(1516, 84), mm(3)), (*P(1516, 93), mm(3)),
                  (*P(1450, 93), mm(2))]
        mesh.slab(bm, dimple, x0, x1, mm(1.5), steps=2)


def _tube(bm):
    z, r = frame.TUBE_Z, frame.TUBE_R
    y = Y(TUBE_FRONT)
    at = lambda col: Y(col) - y
    a, b = at(SLEEVE[0]), at(SLEEVE[1])
    mesh.lathe(bm, [(0, 0), (0, mm(6.6)), (at(355), mm(6.6)), (at(370), r), (a, r),
                    (a + mm(0.8), mm(8.6)), (b, mm(8.6)), (b, 0)], (0, y, z), (0, 1, 0), 22)


def _tube_cuts(bm):
    """The left-hand slot with its bent notch at the rear, where the handle is hooked back."""
    z = frame.TUBE_Z
    y0, y1 = Y(SLOT[0]), Y(SLOT[1])
    mesh.cylinder(bm, (0, y0 - mm(2), z), (0, y1 + mm(2), z), mm(5.4), 16)
    h = mm(2.7)
    slot = [(y0, z - h, mm(2.5)), (y1, z - h, mm(2.5)), (y1, z + mm(6.2), mm(2.5)),
            (y1 - mm(11), z + mm(6.2), mm(2.5)), (y1 - mm(11), z + h, mm(1.2)),
            (y0, z + h, mm(2.5))]
    mesh.prism(bm, mesh.fillet(slot, 0.0, 3), mm(2.0), mm(12))


def _support(bm):
    """The cocking piece riding in the tube, seen through the slot."""
    y0, y1 = Y(590), Y(735)
    mesh.lathe(bm, [(0, 0), (0, mm(3.4)), (mm(1.0), mm(4.4)), (y1 - y0, mm(4.4)), (y1 - y0, 0)],
               (0, y0, frame.TUBE_Z), (0, 1, 0), 14)


HANDLE_PIVOT = (mm(6.8), Y(601), Z(66))


def _handle_ring(col, x, z, half_x, half_z, n=3.0, count=16):
    pts = []
    for k in range(count):
        a = 2 * math.pi * k / count
        c, s = math.cos(a), math.sin(a)
        pts.append((x + half_x * math.copysign(abs(c) ** (2 / n), c), Y(col),
                    z + half_z * math.copysign(abs(s) ** (2 / n), s)))
    return pts


def _cocking_handle(bm):
    """Folded forward along the tube: a steel arm on an upright pin in the slot, with a
    moulded grip on its end."""
    x, y, z = HANDLE_PIVOT
    mesh.cylinder(bm, (x, y, z - mm(5.4)), (x, y, z + mm(2.6)), mm(2.6), 12)
    foot = [(y - mm(3), frame.TUBE_Z - mm(2), mm(1)), (y + mm(3), frame.TUBE_Z - mm(2), mm(1)),
            (y + mm(3), z + mm(1), mm(1)), (y - mm(3), z + mm(1), mm(1))]
    mesh.slab(bm, foot, mm(1.0), x, mm(0.5), steps=1)
    zc = z + mm(1.0)
    mesh.loft(bm, [_handle_ring(608, mm(8.6), zc, mm(1.4), mm(1.0)),
                   _handle_ring(606, mm(8.6), zc, mm(2.5), mm(1.7)),
                   _handle_ring(580, mm(9.6), zc, mm(2.6), mm(1.8)),
                   _handle_ring(538, mm(11.4), zc, mm(2.6), mm(1.8))])
    with mesh.material(1):
        rings = []
        for col, k in ((548, 0.55), (546, 0.86), (541, 1.02), (510, 1.05),
                       (498, 0.96), (494.5, 0.80), (493, 0.5)):
            rings.append(_handle_ring(col, mm(12.6), z + mm(0.3), mm(4.5) * k, mm(6.1) * k, 3.2))
        mesh.loft(bm, rings)


def _carrier(bm):
    """Bolt head, the carrier behind it and the long carrier extension in the tube."""
    y, z = frame.BREECH_Y + mm(22), frame.BORE_Z
    tail = Y(CARRIER_REAR) - y
    mesh.lathe(bm, [(mm(1.4), 0), (mm(1.4), mm(6.0)), (0, mm(6.8)), (0, mm(8.8)),
                    (mm(22), mm(8.8)), (mm(22), mm(10.4)), (mm(24), mm(11.4)),
                    (tail, mm(11.4)), (tail, 0)], (0, y, z), (0, 1, 0), 14)
    upper = Y(972) - y
    mesh.lathe(bm, [(upper, 0), (upper, mm(6.0)), (upper + mm(1.4), mm(7.4)),
                    (tail, mm(7.4)), (tail, 0)], (0, y, frame.TUBE_Z), (0, 1, 0), 12)
    mid = (z + frame.TUBE_Z) / 2
    rings = []
    for d, k in ((mm(26), 0.80), (mm(27.2), 0.93), (mm(33), 1.0), (tail - mm(1), 1.0)):
        rings.append([(x, y + d, pz) for x, _, pz in
                      _handle_ring(0, 0.0, mid, mm(7.2) * k, mm(15), 2.5, 14)])
    mesh.loft(bm, rings)


def _made(name, build, material, width, origin=(0.0, 0.0, 0.0), **kw):
    ob = part("G3A3_" + name, "Base", build, material, origin=origin)
    finish(ob, mm(width), angle=frame.BEVEL_ANGLE, **kw)
    return settle(ob) if "cut" in kw else ob


def build():
    _made("Receiver", _receiver, shading.STEEL, 0.6, segments=1, cut=_receiver_cuts)
    _made("EndCap", _cap, shading.STEEL, 0.6, segments=1, cut=_cap_cuts)
    _made("CockingTube", _tube, shading.STEEL, 0.4, segments=1, cut=_tube_cuts)
    _made("CockingPiece", _support, shading.CARRIER, 0.3, segments=1)
    _made("CockingHandle", _cocking_handle, [shading.STEEL, shading.FURNITURE], 0.12, HANDLE_PIVOT,
          segments=1)
    _made("BoltCarrier", _carrier, shading.CARRIER, 0.2,
          (0.0, frame.BREECH_Y + mm(22), frame.BORE_Z), segments=1)
