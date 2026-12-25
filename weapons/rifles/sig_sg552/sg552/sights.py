"""The drum rear sight: a hollow drum leaning forward in an open tray, with a dial on its side."""
import math

from mathutils import Vector

from weapon_kit import mesh
from weapon_kit.shapes import crease

from . import frame, shading
from .frame import K, Y, Z, made, mm, pts

P = K.P
HALF = mm(14.6)
BASE = [(470.6, 71.5, 1), (470.6, 44, 0.8), (489, 44, 0.8), (493, 47, 2), (516.5, 57.6, 2), (525, 53, 2), (528, 44.6, 1),
        (554.6, 44.6, 0.8), (554.6, 77, 1), (531.5, 77, 0), (529, 71.5, 2), (524, 68.6, 2), (512, 68.6, 2), (507, 71.5, 2),
        (504.5, 77, 0), (476, 77, 1)]
# the drum's axis leans forward by 26 degrees
AXIS = Vector((0.0, -0.436, 0.900)).normalized()
LONG, DRUM_R, RIM_R, INSIDE = mm(20.6), mm(12.2), mm(11.3), mm(8.7)
TOP = Vector((0.0, *P(518.0, 23)))
FOOT = TOP - AXIS * LONG
DIAL = (534.6, 47.0)
SEGS = 40


def _rear(degrees):
    """Outwards from the drum's axis, turned from straight back towards the right side."""
    back, right = Vector((0.0, 0.900, 0.436)).normalized(), Vector((-1.0, 0.0, 0.0))
    a = math.radians(degrees)
    return back * math.cos(a) + right * math.sin(a)


def _base(bm):
    mesh.slab(bm, pts(BASE), -HALF, HALF, mm(0.7), steps=1)


def _base_cuts(bm):
    mesh.cylinder(bm, FOOT - AXIS * mm(1.2), TOP + AXIS * mm(20), mm(12.9), 32)
    mesh.box(bm, (-mm(11.8), Y(548), Z(62)), (mm(11.8), Y(505), Z(30)))
    for side in (1, -1):
        corner = [(side * mm(7.4), Y(469)), (side * mm(20), Y(469)), (side * mm(20), Y(498)), (side * mm(15.0), Y(498))]
        ring = [[(x, y, z) for x, y in corner] for z in (Z(90), Z(30))]
        mesh.loft(bm, ring)


def _drum(bm):
    """Knurled round its rim but for a smooth hollow at each of its four settings."""
    rings = []
    for t, r, knurl in ((0, DRUM_R - mm(0.5), 0), (mm(0.5), DRUM_R, 0), (mm(12.4), DRUM_R, 0), (mm(13.0), RIM_R, 1),
                        (LONG - mm(0.7), RIM_R, 1), (LONG, RIM_R - mm(0.7), 0), (LONG, INSIDE + mm(0.4), 0),
                        (LONG - mm(0.5), INSIDE, 0), (mm(9.0), INSIDE, 0)):
        ring = []
        for k in range(SEGS):
            a = 360.0 * k / SEGS
            near = min(abs((a - q + 180) % 360 - 180) for q in (0, 90, 180, 270))
            cut = 0.0
            if knurl:
                cut = mm(0.55) if near < 20 else (mm(0.42) if k % 2 else 0.0)
            ring.append(tuple(FOOT + AXIS * t + _rear(a) * (r - cut)))
        rings.append(ring)
    mesh.loft(bm, rings)


def _drum_cuts(bm):
    """The open notch for 100 m at the back, and the three peep holes for longer ranges."""
    y0, y1 = mm(6.0), mm(16)
    depth = mm(5.6)
    back, right = _rear(0), _rear(90)
    for w0, w1, d in ((mm(1.5), mm(1.5), depth),):
        a = TOP - AXIS * d
        b = TOP + AXIS * mm(3)
        ring = [[tuple(p + back * y + right * s) for p, s in ((a, -w0), (a, w0), (b, w1), (b, -w1))] for y in (y0, y1)]
        mesh.loft(bm, ring)
    for q in (90, 180, 270):
        c = TOP - AXIS * mm(4.6)
        d = _rear(q)
        mesh.lathe(bm, [(mm(6), mm(0.8)), (mm(10.2), mm(0.8)), (mm(10.9), mm(1.5)), (mm(14), mm(1.5))], c, d, 12)


def _fittings(bm):
    y, z = P(*DIAL)
    x = -HALF
    r = mm(8.0)
    mesh.lathe(bm, [(-mm(1), r), (mm(3.6), r), (mm(4.4), r - mm(0.8)), (mm(4.4), 0)], (x, y, z), (-1, 0, 0), 32)
    y, z = P(531, 50)
    mesh.lathe(bm, [(-mm(0.2), mm(4.2)), (mm(1.2), mm(4.2)), (mm(1.8), mm(3.6)), (mm(1.8), 0)], (HALF, y, z), (1, 0, 0), 18)
    y = Y(480.2)
    mesh.lathe(bm, [(0, mm(3.4)), (mm(2.5), mm(3.4)), (mm(2.5), mm(2.1)), (Z(37.4) - Z(46), mm(2.1)), (Z(37.4) - Z(46) + mm(0.4), mm(1.7)),
                    (Z(37.4) - Z(46) + mm(0.4), 0)], (0, y, Z(46)), (0, 0, 1), 14)


def _fitting_cuts(bm):
    y, z = P(*DIAL)
    a = math.radians(8)
    u, v = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a))
    w, n = mm(0.55), mm(6.4)
    line = [(y + u[0] * i * n + v[0] * j * w, z + u[1] * i * n + v[1] * j * w) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    mesh.prism(bm, line, -HALF - mm(6), -HALF - mm(3.2))
    y = Y(480.2)
    mesh.box(bm, (-mm(4), y - mm(0.5), Z(39.4)), (mm(4), y + mm(0.5), Z(34)))


def _loop(bm):
    """The wire loop for the sling at the back of the left side."""
    z = Z(63)
    line = [(mm(9), Y(476), z), (mm(17), Y(474), z + mm(0.4)), (mm(21.4), Y(477), z + mm(0.8)), (mm(22.4), Y(483), z + mm(0.8)),
            (mm(21.4), Y(489), z + mm(0.8)), (mm(17), Y(492), z + mm(0.4)), (mm(9), Y(491), z)]
    mesh.sweep(bm, line, mm(1.3), 8)


def build():
    made("RearSight", _base, shading.RECEIVER, 0.25, segments=1, cut=_base_cuts)
    crease(made("RearSightFittings", _fittings, shading.STEEL, 0.1, angle=179, segments=1, cut=_fitting_cuts), 35)
    made("RearSightDrum", _drum, shading.STEEL, 0.1, tuple(FOOT), angle=179, sharp=28, segments=1, cut=_drum_cuts)
    crease(made("SlingLoop", _loop, shading.STEEL, 0.1, angle=179, segments=1), 50)
