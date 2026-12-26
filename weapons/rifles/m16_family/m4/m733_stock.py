"""The Model 733's early sliding stock: a coated aluminium body on a tube with two positions."""
import math

from weapon_kit import mesh
from weapon_kit.scene import part

from . import frame, m16a2_receivers as a2, reuse
from .frame import mm
from .m733_receivers import _add, even

COLLECTION = "Stock_M733"
AXIS_Z = mm(63.15)
TUBE_R = mm(13.75)
TUBE_END_Y = mm(152.0)    # no longer than it takes to stay hidden with the stock out
PLATE_Y = (mm(38.7), mm(41.5))
RING_Y, RING_R = (mm(41.5), mm(47.3)), mm(16.3)
THREADS, THREAD_PITCH, THREAD_DEPTH = 7, mm(1.6), mm(0.55)
RAIL = [(80.0, 52.0, 0), (82.6, 49.0, 0), (90.0, 41.6, 0.8), (151.0, 41.6, 0.8), (151.0, 52.0, 0)]
RAIL_HALF = mm(4.6)

TRAVEL = mm(82.0)
FRONT_Y, BUTT_Y = mm(130.2), mm(283.5)
PIN_Y = mm(187.1)
BODY_R, BORE_R = mm(16.0), mm(14.25)
BORE_END_Y = mm(236.5)
RIB = [(130.2, 37.85, 1.5), (280.0, 37.85, 0), (280.0, 56.0, 0), (130.2, 56.0, 0)]
RIB_HALF = mm(7.6)
WEB = [(164.2, 42.0, 0), (164.2, 18.0, 0), (214.6, 18.1, 0), (280.0, -12.3, 0), (280.0, 42.0, 0)]
WEB_HALF = mm(4.2)
SLOT = [(235.5, 32.3, 2.55), (269.6, 32.3, 2.55), (269.6, 37.4, 2.55), (235.5, 37.4, 2.55)]
BOSS = [(178.6, 28.6, 0), (195.6, 28.6, 0), (195.6, 45.0, 0), (178.6, 45.0, 0)]
LIP = [(235.6, 83.1, 0), (235.6, 87.8, 1.4), (279.0, 87.8, 0), (279.0, 83.1, 0)]
LIP_POST = [(235.6, 72.0, 0), (241.9, 72.0, 0), (241.9, 85.5, 0), (235.6, 85.5, 0)]
LIP_HALF = mm(10.0)
RIVET = (mm(264.9), mm(20.5), mm(2.0))
LEVER = [(162.8, 14.9, 2.0), (200.4, 14.9, 3.0), (225.4, 1.4, 1.6), (228.4, 3.0, 1.2),
         (228.4, 16.2, 1.5), (204.3, 30.1, 4.0), (168.7, 30.1, 3.0), (162.8, 26.0, 3.0)]
LEVER_HALF = mm(8.2)
PLATE_FRONT, PLATE_R = mm(277.2), mm(4.2)
PLATE_TOP, PLATE_TOE = mm(87.8), mm(-14.7)
PLATE_HALF = (mm(16.6), mm(12.2))


def _pts(points):
    return [tuple(mm(v) for v in p) for p in points]


def _receiver_plate():
    """The plate between the receiver and the lock ring: round above, a rounded tongue below."""
    n = 16
    top = [(mm(16.35) * math.cos(math.pi * i / n), AXIS_Z + mm(16.35) * math.sin(math.pi * i / n))
           for i in range(n + 1)]
    toe = [(mm(15.6), mm(41.5)), (mm(13.7), mm(36.4)), (mm(10.8), mm(33.4)), (mm(7.4), mm(31.3)),
           (mm(3.9), mm(30.1)), (0.0, mm(29.7))]
    return top + [(-x, z) for x, z in toe] + [(x, z) for x, z in toe[-2::-1]]


def _tube(bm):
    y = mm(36.0)
    line = [(0, TUBE_R)]
    start = RING_Y[1] - y + mm(0.6)
    for k in range(THREADS):
        t = start + THREAD_PITCH * k
        line += [(t, TUBE_R), (t + THREAD_PITCH / 2, TUBE_R - THREAD_DEPTH)]
    end = TUBE_END_Y - y
    line += [(start + THREAD_PITCH * THREADS, TUBE_R), (end - mm(1.5), TUBE_R),
             (end, TUBE_R - mm(1.5))]

    def tube(b):
        mesh.lathe(b, line, (0, y, AXIS_Z), (0, 1, 0), 32)

    def rail(b):
        mesh.slab(b, _pts(RAIL), -RAIL_HALF, RAIL_HALF, mm(0.7), steps=1, segs=2)

    def stops(b):
        at = PIN_Y - TRAVEL
        mesh.cylinder(b, (0, at, mm(38)), (0, at, mm(45.5)), mm(3.1), 16)
    _add(bm, a2._combine([("", a2._solid(tube)), ("UNION", a2._solid(rail)),
                          ("DIFFERENCE", a2._solid(stops))]))
    mesh.extrude_y(bm, _receiver_plate(), *PLATE_Y)
    a, b = RING_Y
    mesh.lathe(bm, [(0, RING_R), (b - a - mm(0.7), RING_R), (b - a, RING_R - mm(0.7))],
               (0, a, AXIS_Z), (0, 1, 0), 36)


def _plate_ring(y, inset):
    top, toe = PLATE_TOP - inset, PLATE_TOE + inset
    wide, narrow = (h - inset for h in PLATE_HALF)
    pts, n = [], 12
    for i in range(n + 1):
        c, s = math.cos(math.pi * i / n), math.sin(math.pi * i / n)
        pts.append((wide * math.copysign(abs(c) ** 0.6, c), top - wide + wide * abs(s) ** 0.6))
    for i in range(n + 1):
        a = math.pi + math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        pts.append((narrow * math.copysign(abs(c) ** 0.7, c),
                    toe + mm(7) - inset + (mm(7) - inset) * math.copysign(abs(s) ** 0.7, s)))
    return [(x, y, z) for x, z in pts]


def _slide(bm):
    def body(b):
        d = BUTT_Y - mm(3.0) - FRONT_Y
        mesh.lathe(b, [(0, BODY_R - mm(0.9)), (mm(0.3), BODY_R - mm(0.35)), (mm(0.9), BODY_R),
                       (d, BODY_R)], (0, FRONT_Y, AXIS_Z), (0, 1, 0), 40)

    def plate(b):
        rings = [_plate_ring(PLATE_FRONT, mm(0.8)), _plate_ring(PLATE_FRONT + mm(0.8), 0.0)]
        for k in range(5):
            a = math.pi / 2 * k / 4
            rings.append(_plate_ring(BUTT_Y - PLATE_R * (1 - math.sin(a)),
                                     PLATE_R * (1 - math.cos(a))))
        mesh.loft(b, rings)

    def rivet(b):
        y, z, r = RIVET
        mesh.cylinder(b, (-WEB_HALF - mm(1.2), y, z), (WEB_HALF + mm(1.2), y, z), r, 14)

    def bore(b):
        mesh.cylinder(b, (0, FRONT_Y - mm(5), AXIS_Z), (0, BORE_END_Y, AXIS_Z), BORE_R, 36)

    def channel(b):
        mesh.box(b, (-RAIL_HALF - mm(0.6), FRONT_Y - mm(5), mm(40.8)),
                 (RAIL_HALF + mm(0.6), BORE_END_Y, mm(55)))

    def slab(points, half, r, segs=3):
        return a2._solid(lambda b: mesh.slab(b, _pts(points), -half, half, r, steps=2, segs=segs))
    _add(bm, a2._combine([
        ("", a2._solid(body)), ("UNION", slab(RIB, RIB_HALF, mm(1.2))),
        ("UNION", slab(WEB, WEB_HALF, mm(0.9))), ("UNION", slab(BOSS, mm(6.4), mm(0.8))),
        ("UNION", slab(LIP, LIP_HALF, mm(1.4))), ("UNION", slab(LIP_POST, LIP_HALF, mm(1.0))),
        ("UNION", a2._solid(plate)), ("UNION", a2._solid(rivet)),
        ("DIFFERENCE", slab(SLOT, mm(20), 0, 6)),
        ("DIFFERENCE", a2._solid(bore)), ("DIFFERENCE", a2._solid(channel))]))


def _latch(bm):
    mesh.slab(bm, _pts(LEVER), -LEVER_HALF, LEVER_HALF, mm(1.2), steps=2, segs=4)
    with mesh.material(1):
        mesh.lathe(bm, [(0, mm(4.2)), (mm(0.6), mm(4.9)), (mm(12), mm(4.9))], (0, PIN_Y, mm(6.6)),
                   (0, 0, 1), 20)


def inside(face):
    """The bore and the rail's channel, which the tube fills: they can do with little texture."""
    c = face.calc_center_median()
    if not mm(2) < c.y < BORE_END_Y - FRONT_Y + mm(0.5):
        return False
    return math.hypot(c.x, c.z) < BORE_R + mm(0.1) or (
        abs(c.x) < RAIL_HALF + mm(0.7) and mm(40.7) - AXIS_Z < c.z < 0)


def build():
    even(reuse.smooth(part("M733_Tube", COLLECTION, _tube, "M4_Coated")))
    slide = even(reuse.smooth(part("M733_StockSlide", COLLECTION, _slide, "M4_Coated",
                                   origin=(0.0, FRONT_Y, AXIS_Z))))
    even(reuse.smooth(part("M733_StockLatch", COLLECTION, _latch, ["M4_Coated", "M4_Steel"],
                           origin=(0.0, PIN_Y, mm(22.0)), parent=slide)))
    return slide
