import math

from .. import hk, mesh
from ..mesh import mm_ as mm
from . import points

CAP_TOP, CAP_LOW, CAP_REAR = 1461.0, 1435.0, 1541.0
CAP_LAP = (94, 122)
CAP_GROW = mm(0.8)
CAP_FALL = ((1512, 0.4), (1521, 1.7), (1531, 4.0), (CAP_REAR, 6.9))
HANDLE = (601, 66)
HANDLE_X = mm(6.8)


def _smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def flat(y):
    return lambda z: y


class Press:
    """The pressed receiver's section: (x, z) in mm from the bore, crown to floor. `mid` is the
    height its ends are drawn in round."""

    def __init__(self, section, bore_z, mid):
        self.section, self.bore_z, self.mid = section, bore_z, mid

    def ring(self, at, grow=0.0):
        side = []
        n = len(self.section)
        pts = [(mm(x), mm(z)) for x, z in self.section]
        for i, (x, z) in enumerate(pts):
            if grow:
                (xa, za), (xb, zb) = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
                dx, dz = xb - xa, zb - za
                k = grow / math.hypot(dx, dz)
                x, z = (0.0, z + grow) if i == 0 else (x - dz * k, z + dx * k)
            side.append((x, self.bore_z + z))
        right = [(x, at(z), z) for x, z in reversed(side)]
        return right + [(-x, y, z) for x, y, z in reversed(right[:-1])]

    def core(self, ring, forward=0.0):
        """The ring drawn in round the bore, so that a curved end closes in quads."""
        mid = self.mid
        return [(x * 0.52, y - forward, mid + (z - mid) * 0.84) for x, y, z in ring]


def cap_front(f):
    """The end cap laps over the receiver along an S: further back at the crown."""
    top, low = (f.Z(r) for r in CAP_LAP)

    def at(z):
        t = _smooth((z - low) / (top - low))
        return f.Y(CAP_LOW) + (f.Y(CAP_TOP) - f.Y(CAP_LOW)) * t
    return at


def shell(bm, press, front, f):
    end = press.ring(cap_front(f))
    mesh.loft(bm, [press.ring(flat(front)), end, press.core(end)])


def channel(bm, half, y0, y1, z0, z1, depth, inset=0.0):
    for side in (1, -1):
        hk.pressed_channel(bm, side, half + inset, y0, y1, z0, z1, (depth + inset, depth + inset),
                           mm(3.0), mm(1.2), 5)


def hollow(bm, y0, y1, bore_z, tube_z):
    """The room for the carrier: a bore for it, one for its extension, and the web between."""
    mesh.cylinder(bm, (0, y0, bore_z), (0, y1, bore_z), mm(12.4), 16)
    mesh.cylinder(bm, (0, y0, tube_z), (0, y1, tube_z), mm(8.6), 12)
    mesh.box(bm, (-mm(5.6), y0 + mm(0.5), bore_z + mm(6)),
             (mm(5.6), y1 - mm(0.5), tube_z - mm(2)))


def port(bm, half, y0, y1, z0, z1):
    outline = [(y0, z1, mm(6)), (y1, z1, mm(6)), (y1, z0, mm(6)), (y0, z0, mm(6))]
    mesh.prism(bm, mesh.fillet(outline, 0.0, 5), -half - mm(5), -mm(4))


def claw_dents(bm, spans, z0, z1):
    for y0, y1 in spans:
        for side in (1, -1):
            xa, xb = sorted((side * mm(11.0), side * mm(16)))
            dent = [(y, z, mm(1.5)) for y, z in ((y0, z1), (y1, z1), (y1, z0), (y0, z0))]
            mesh.slab(bm, dent, xa, xb, mm(0.8), steps=1)


def end_cap(bm, press, f, stock, arms, arm_half, fall=1.0):
    """`stock` gives the stock's half width at a height, which the cap's rear edge meets; `arms`
    is the outline that carries the stock's cross pins; `fall` scales the crown's drop at the
    rear."""
    lip = press.ring(cap_front(f), CAP_GROW)
    rings = [press.core(lip, mm(2.0)), press.core(lip), lip,
             press.ring(flat(f.Y(1504)), CAP_GROW)]
    for col, drop in CAP_FALL:
        full = _smooth((col - 1506) / (CAP_REAR - 1506))
        ring = []
        for x, y, z in press.ring(flat(f.Y(col)), CAP_GROW):
            z -= mm(drop) * fall * max(0.0, (z - press.bore_z) / mm(37.4)) ** 2
            if abs(x) > mm(9):
                x = math.copysign(abs(x) + (max(abs(x), stock(z)) - abs(x)) * full, x)
            ring.append((x, y, z))
        rings.append(ring)
    mesh.loft(bm, rings)
    mesh.slab(bm, points(f, arms), -arm_half, arm_half, mm(1.2), steps=1)


def cap_dimples(bm, f):
    for side in (1, -1):
        x0, x1 = sorted((side * mm(8.8), side * mm(16)))
        dimple = points(f, ((1450, 84, 2), (1516, 84, 3), (1516, 93, 3), (1450, 93, 2)))
        mesh.slab(bm, dimple, x0, x1, mm(1.5), steps=2)


def cocking_tube(bm, y, z, r, nose, sleeve):
    """y is its front end; `nose` (from, to) the step up to its full radius and `sleeve` the
    collar that joins it to the receiver, both measured from there."""
    a, b = sleeve
    mesh.lathe(bm, [(0, 0), (0, mm(6.6)), (nose[0], mm(6.6)), (nose[1], r), (a, r),
                    (a + mm(0.8), mm(8.6)), (b, mm(8.6)), (b, 0)], (0, y, z), (0, 1, 0), 22)


def cocking_slot(bm, y0, y1, z):
    """The left-hand slot with its bent notch at the rear, where the handle is hooked back."""
    mesh.cylinder(bm, (0, y0 - mm(2), z), (0, y1 + mm(2), z), mm(5.4), 16)
    h = mm(2.7)
    slot = [(y0, z - h, mm(2.5)), (y1, z - h, mm(2.5)), (y1, z + mm(6.2), mm(2.5)),
            (y1 - mm(11), z + mm(6.2), mm(2.5)), (y1 - mm(11), z + h, mm(1.2)),
            (y0, z + h, mm(2.5))]
    mesh.prism(bm, mesh.fillet(slot, 0.0, 3), mm(2.0), mm(12))


def cocking_piece(bm, y0, y1, z):
    """Riding in the tube, seen through the slot."""
    mesh.lathe(bm, [(0, 0), (0, mm(3.4)), (mm(1.0), mm(4.4)), (y1 - y0, mm(4.4)), (y1 - y0, 0)],
               (0, y0, z), (0, 1, 0), 14)


def _oval(y, x, z, half_x, half_z, n=3.0, count=16):
    pts = []
    for k in range(count):
        a = 2 * math.pi * k / count
        c, s = math.cos(a), math.sin(a)
        pts.append((x + half_x * math.copysign(abs(c) ** (2 / n), c), y,
                    z + half_z * math.copysign(abs(s) ** (2 / n), s)))
    return pts


def handle_pivot(f):
    return (HANDLE_X, *f.P(*HANDLE))


def cocking_handle(bm, f, tube_z):
    """Folded forward along the tube: a steel arm on an upright pin in the slot, with a
    moulded grip (the second material) on its end."""
    x, y, z = handle_pivot(f)
    mesh.cylinder(bm, (x, y, z - mm(5.4)), (x, y, z + mm(2.6)), mm(2.6), 12)
    foot = [(y - mm(3), tube_z - mm(2), mm(1)), (y + mm(3), tube_z - mm(2), mm(1)),
            (y + mm(3), z + mm(1), mm(1)), (y - mm(3), z + mm(1), mm(1))]
    mesh.slab(bm, foot, mm(1.0), x, mm(0.5), steps=1)
    zc = z + mm(1.0)
    mesh.loft(bm, [_oval(f.Y(608), mm(8.6), zc, mm(1.4), mm(1.0)),
                   _oval(f.Y(606), mm(8.6), zc, mm(2.5), mm(1.7)),
                   _oval(f.Y(580), mm(9.6), zc, mm(2.6), mm(1.8)),
                   _oval(f.Y(538), mm(11.4), zc, mm(2.6), mm(1.8))])
    with mesh.material(1):
        rings = []
        for col, k in ((548, 0.55), (546, 0.86), (541, 1.02), (510, 1.05),
                       (498, 0.96), (494.5, 0.80), (493, 0.5)):
            rings.append(_oval(f.Y(col), mm(12.6), z + mm(0.3), mm(4.5) * k, mm(6.1) * k, 3.2))
        mesh.loft(bm, rings)


def carrier(bm, y, rear, upper, bore_z, tube_z):
    """Bolt head at y, the carrier behind it to `rear`, and its extension in the tube, which
    starts at `upper`."""
    z = bore_z
    tail = rear - y
    mesh.lathe(bm, [(mm(1.4), 0), (mm(1.4), mm(6.0)), (0, mm(6.8)), (0, mm(8.8)),
                    (mm(22), mm(8.8)), (mm(22), mm(10.4)), (mm(24), mm(11.4)),
                    (tail, mm(11.4)), (tail, 0)], (0, y, z), (0, 1, 0), 14)
    lead = upper - y
    mesh.lathe(bm, [(lead, 0), (lead, mm(6.0)), (lead + mm(1.4), mm(7.4)),
                    (tail, mm(7.4)), (tail, 0)], (0, y, tube_z), (0, 1, 0), 12)
    mid = (z + tube_z) / 2
    mesh.loft(bm, [_oval(y + d, 0.0, mid, mm(7.2) * k, mm(15), 2.5, 14)
                   for d, k in ((mm(26), 0.80), (mm(27.2), 0.93), (mm(33), 1.0),
                                (tail - mm(1), 1.0))])
