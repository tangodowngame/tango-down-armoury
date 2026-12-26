"""The solid plastic stock, which folds to the left on a pin at the receiver's rear corner: its body with
the long groove, the ribbed butt plate and its button, the sling loop, and the hinge."""
import math

from mathutils import Vector

from weapon_kit import mesh
from weapon_kit.ak.furniture import Stock
from weapon_kit.shapes import across, crease, lerp_line, side_slab, stud

from . import frame, shading
from .frame import HINGE, HINGE_AXIS, P, Y, Z, made, mm, pts

TOP = [(464.8, 109.4), (415, 109), (400, 111), (380, 113.8), (350, 118), (335, 119.2), (322, 118.8), (310, 116.6), (300, 113.6),
       (292, 111), (284, 109.6), (60, 108.2), (0, 108.2)]
FOOT = [(464.8, 186.4), (400, 197.6), (350, 205.6), (300, 214.4), (270, 220.4), (250, 226.4), (200, 242.8), (150, 259.4), (100, 276),
        (75, 282.6), (55, 288), (40, 290.8), (0, 291)]
# column, half width, squareness, how much narrower the comb is
SHAPE = [(464.8, 17.4, 8.0, 0.0), (432, 17.4, 8.0, 0.0), (414, 17.1, 5.0, 0.0), (390, 16.4, 3.4, 0.02), (335, 15.6, 2.8, 0.05),
         (285, 16.2, 2.7, 0.12), (150, 17.4, 2.7, 0.18), (20, 18.0, 2.9, 0.18)]
STATIONS = (464.8, 414, 398, 376, 352, 335, 320, 308, 298, 290, 280, 240, 200, 150, 100, 72, 50, 34)
BODY = Stock([(Y(c), Z(r)) for c, r in TOP], [(Y(c), Z(r)) for c, r in FOOT],
             [(Y(c), mm(h), n, k) for c, h, n, k in SHAPE], 0.0, 32)
# row, column: where the butt plate meets the stock, and its back
SEAM = [(108, 17.6), (130, 20.2), (150, 22.4), (175, 24.6), (200, 26.4), (225, 26.0), (250, 24.4), (275, 21.8), (291, 20.0)]
BACK = [(108, 10.4), (113, 8.4), (122, 8.0), (135, 9.4), (150, 11.6), (165, 14.2), (180, 16.0), (200, 17.2), (225, 17.0), (240, 15.8),
        (255, 13.6), (268, 11.4), (280, 10.0), (287, 10.4), (291, 12.4)]
RIB_ROWS = [128 + 8.4 * k for k in range(9)] + [240.6 + 8.4 * k for k in range(5)]
BUTTON_ROW = 220.6

GROOVE = ((94, 194), (280, 163))
GROOVE_R, GROOVE_DEEP = mm(6.0), mm(2.0)
SLIT = [(86, 257.4, 1.6), (127, 250.4, 1.6), (127, 257.4, 1.6), (86, 264.4, 1.6)]
CUP = (424, 151)
CUP_R = mm(6.4)
LATCH_HOLE = ((-14.6, 134.0), (-4.4, 160.0))
TONGUE = ((-12.6, 138.0), (-6.4, 156.0))

LUGS = (mm(7.4), mm(15.2))  # how far above and below the pin's middle the receiver's lugs begin and end
KNUCKLE = mm(4.2)


def _rows(table, z):
    return Y(lerp_line(table, frame.FRAME.grip_row - z / frame.px(1)))


def _body(bm):
    rings = [BODY.ring(Y(c)) for c in STATIONS]
    rings.append([(x, _rows(SEAM, z), z) for x, _, z in BODY.ring(Y(20))])
    mesh.loft(bm, rings)


def _side_at(y, z):
    """How far the stock's side stands from the middle."""
    ring = sorted((p for p in BODY.ring(y) if p[0] >= -1e-6), key=lambda p: p[2])
    for a, b in zip(ring, ring[1:]):
        if a[2] <= z <= b[2] and b[2] > a[2]:
            return a[0] + (b[0] - a[0]) * (z - a[2]) / (b[2] - a[2])
    return 0.0


def _body_cuts(bm):
    r, deep = GROOVE_R, GROOVE_DEEP
    for s in (1, -1):
        a, b = (Vector((s * (_side_at(*P(*p)) + r - deep), *P(*p))) for p in GROOVE)
        n = (b - a).length
        ends = [(r * (1 - math.cos(t)), r * math.sin(t)) for t in (math.radians(d) for d in (0, 28, 50, 70, 90))]
        profile = [(t, q) for t, q in ends] + [(n - t, q) for t, q in reversed(ends)]
        mesh.lathe(bm, profile, a, (b - a).normalized(), 28)
    mesh.prism(bm, mesh.fillet(pts(SLIT), 0.0, 3), -mm(30), mm(30))
    across(bm, P(*CUP), CUP_R, -mm(13.6), -mm(24), 20)
    (x0, r0), (x1, r1) = LATCH_HOLE
    mesh.box(bm, (mm(x0), Y(470), Z(r1)), (mm(x1), Y(446), Z(r0)))


def _plate(bm):
    """Follows the stock's end, its back hollowed to the shoulder and closed with strips from side to side."""
    ring = BODY.ring(Y(20))
    low, high = min(p[2] for p in ring), max(p[2] for p in ring)
    middle = (low + high) / 2

    def grown(by, back):
        k = by / mm(18.0)
        out = []
        for x, _, z in ring:
            t = z + by * (z - middle) / (high - middle)
            out.append((x * (1 + k), back(max(low, min(high, t))), t))
        return out
    seam, rear = (lambda z: _rows(SEAM, z)), (lambda z: _rows(BACK, z))
    rings = [grown(-mm(0.5), seam), grown(mm(0.3), lambda z: seam(z) + mm(0.7)), grown(mm(0.3), lambda z: rear(z) - mm(2.6)),
             grown(-mm(0.5), lambda z: rear(z) - mm(0.8)), grown(-mm(2.4), rear)]
    vs = mesh.loft(bm, rings, cap=False)
    n = len(vs[0])
    for loop in (vs[0], vs[-1]):
        for k in range(n // 2):
            a, b, c, d = (loop[(n // 4 + i) % n] for i in (k, k + 1, -k - 1, -k))
            corners = list(dict.fromkeys((a, b, c, d)))
            if len(corners) > 2:
                mesh._face(bm, corners)


def _plate_ribs(bm):
    for row in RIB_ROWS:
        z = Z(row)
        half = _side_at(Y(20), z) - mm(4.4)
        y, h, out = _rows(BACK, z), mm(1.4), mm(1.2)
        mesh.prism(bm, [(y - mm(1.4), z - h), (y + out, z - h * 0.6), (y + out, z + h * 0.6), (y - mm(1.4), z + h)], -half, half)


def _button(bm):
    y, z = _rows(BACK, Z(BUTTON_ROW)), Z(BUTTON_ROW)
    mesh.lathe(bm, [(-mm(2), mm(6.3)), (mm(2.4), mm(6.3)), (mm(3.6), mm(5.4)), (mm(4.3), mm(3.4))], (0, y, z), (0, 1, 0), 16)


def _loop(bm):
    """Bent wire whose straight side turns in the cup on the stock's right. Its flat front lies along the
    receiver's rear edge."""
    deep, out = -mm(16.4), -mm(19.0)
    bow = [(424, 151, 0, deep), (424, 163, 2.0, deep), (431.4, 164.6, 2.6, out), (443, 172, 4, out), (449, 183, 3.4, out), (460, 184, 3, out),
           (452.4, 113.4, 3, out), (437, 112.6, 3.4, out), (431.4, 128, 4, out), (424, 139, 2.0, deep), (424, 150, 0, deep)]
    flat = mesh.fillet([(Y(c), Z(r), mm(k)) for c, r, k, _ in bow], 0.0, segs=3, closed=False)
    edge = [(Y(c), x) for c, _, _, x in ((424, 0, 0, deep), (430.4, 0, 0, out))]
    path = [(lerp_line(sorted(edge), y), y, z) for y, z in flat]
    mesh.sweep(bm, path, mm(1.35), 7)


def _along(t):
    return Vector(HINGE) + Vector(HINGE_AXIS) * t


def _lugs(bm):
    """The hinge plate on the receiver, its two lugs and the pin through them."""
    half = frame.RECEIVER
    side_slab(bm, 1, pts([(476, 114, 0), (510, 114, 3), (514, 126, 3), (514, 168, 3), (510, 178, 3), (476, 178, 0)]),
              half - mm(0.8), half + mm(1.4), mm(0.4))
    a, b = LUGS
    for s in (1, -1):
        lo, hi = sorted((s * a, s * b))
        ends = [_along(t) for t in (lo, hi)]
        mesh.lathe(bm, [(lo, KNUCKLE), (hi, KNUCKLE)], HINGE, HINGE_AXIS, 18)
        outline = [(Y(468.4), ends[0].z), (Y(468.4), ends[1].z), (Y(490), ends[1].z), (Y(490), ends[0].z)]
        mesh.prism(bm, outline, half - mm(1.9), HINGE[0] + mm(2.6))
    for t, u in ((b, 1), (-b, -1)):
        mesh.lathe(bm, [(-mm(1), mm(2.4)), (mm(0.8), mm(2.4)), (mm(1.4), mm(1.6))], _along(t), Vector(HINGE_AXIS) * u, 12)
    for at in ((504, 122), (504, 170)):
        stud(bm, 1, half + mm(1.4), P(*at), mm(3.0), mm(1.25), 10)


def _knuckle(bm):
    """The stock's half of the hinge."""
    a = LUGS[0] - mm(0.4)
    mesh.lathe(bm, [(-a, KNUCKLE), (a, KNUCKLE)], HINGE, HINGE_AXIS, 18)
    side_slab(bm, 1, pts([(460.6, 137, 0), (460.6, 157, 0), (447, 157, 2), (447, 137, 2)]), mm(16.4), HINGE[0] + mm(2.8), mm(0.6))


def _release(bm):
    """The button that lets the stock go."""
    x = frame.RECEIVER + mm(1.4)
    mesh.lathe(bm, [(-mm(1), mm(4.2)), (mm(1.8), mm(4.2)), (mm(2.4), mm(3.5)), (mm(2.6), mm(1.6))], (x, *P(503.4, 147)), (1, 0, 0), 16)


def _tongue(bm):
    (x0, r0), (x1, r1) = TONGUE
    mesh.box(bm, (mm(x0), Y(468), Z(r1)), (mm(x1), Y(455), Z(r0)))


def build():
    steel, plastic = shading.STEEL, shading.PLASTIC
    crease(made("StockHinge", _lugs, steel, 0.2, HINGE, 179, segments=1), 35)
    crease(made("StockRelease", _release, shading.PINS, 0.2, (frame.RECEIVER, *P(503.4, 147)), 179, segments=1), 35)
    made("StockTongue", _tongue, shading.PINS, 0.4, segments=1)
    stock = made("Stock", _body, plastic, 0.3, HINGE, 179, sharp=36, segments=1, cut=_body_cuts)
    crease(made("StockKnuckle", _knuckle, steel, 0.2, HINGE, 179, segments=1, parent=stock), 35)
    plate = crease(made("ButtPlate", _plate, shading.RUBBER, 0.2, HINGE, 179, segments=1, parent=stock), 40)
    crease(made("ButtRibs", _plate_ribs, shading.RUBBER, 0.2, HINGE, 179, segments=1, parent=plate), 30)
    crease(made("ButtButton", _button, shading.PINS, 0.2, HINGE, 179, segments=1, parent=plate), 35)
    crease(made("StockSlingLoop", _loop, steel, 0.2, (-mm(16.4), *P(*CUP)), 179, segments=1, parent=stock), 40)
