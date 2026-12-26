"""The steel tube, pierced round the barrel, with what stands on it: the sights and two wire loops for a sling."""
import math

from weapon_kit import mesh
from weapon_kit.pistol import fuse

from . import frame, shading
from .frame import BORE_Z, TUBE, TUBE_FRONT, TUBE_IN, TUBE_REAR, P, Y, Z, made, mm, radial

SEGS = 44
HOLE_R, HOLE_SEGS = mm(5.8), 20
# eight rows of four, every other row set back by about half a step
ROWS = ((0, (67.0, 110.0, 152.5, 195.5)), (45, (91.0, 134.0, 176.5, 219.0)))
SLOT_HALF = mm(2.2)
WINDOWS = ((252.6, 263.8), (274.8, 285.8))  # columns of the two slots over the barrel's block
WINDOW_ARC = (6.0, 63.0)

LOOP_ANGLE, WIRE = 37.0, mm(1.5)
# columns of each loop's feet, and of the wire's bends between them
LOOPS = (((45.0, 57.5), (62.0, 76.0, 135.0, 146.0), (150.0, 166.0)), ((573.0, 589.0), (591.0, 600.5, 666.0, 678.0), (681.0, 695.5)))
LOOP_HIGH = mm(6.6)

PLATE = (493.0, 674.0)
LEAF = ((670.0, 34.5, 0), (671.5, 27.0, 0.6), (673.0, 17.0, 0.9), (681.8, 17.0, 0.9), (682.0, 24.0, 1.5), (676.0, 34.5, 0))
FRONT_BASE = (48.0, 99.0, 21.0)  # columns, and degrees either side of the top
FRONT_STRIP = ((56.0, 33.5), (56.0, 27.5), (57.6, 23.6), (60.2, 21.6), (64.0, 21.6), (69.0, 23.4), (85.4, 29.9), (88.2, 34.0))


def _tube(bm):
    """Closed at the rear by its rounded cap, and at the front by a plate that the barrel comes through."""
    n = TUBE_REAR - TUBE_FRONT
    line = [(n, 0.0), (n, mm(11.0)), (n - mm(0.5), mm(14.2)), (n - mm(1.6), mm(16.9)), (n - mm(3.4), TUBE),
            (mm(1.1), TUBE), (mm(0.3), mm(18.6)), (0.0, mm(17.9)), (0.0, mm(16.4)), (mm(1.4), mm(16.1)), (mm(1.4), mm(9.1)), (mm(5.4), mm(9.1)),
            (mm(5.4), TUBE_IN), (n - mm(6.0), TUBE_IN), (n - mm(6.0), 0.0)]
    mesh.lathe(bm, line, (0, TUBE_FRONT, BORE_Z), (0, 1, 0), SEGS)


def _hole_row(phase):
    def cut(bm):
        for quarter in range(4):
            angle = phase + 90 * quarter
            for k, col in enumerate(ROWS[phase // 45][1]):
                if angle == 90 and k == 0:
                    continue  # the front sight stands here
                with radial(bm, angle, Y(col)):
                    mesh.lathe(bm, [(0, HOLE_R), (mm(12), HOLE_R)], (mm(12), 0, 0), (1, 0, 0), HOLE_SEGS)
    return cut


def _around(bm, points, r0, r1, between=()):
    """A cutter through the wall, its outline in (y, degrees up from the left). All triangles, since
    its walls twist and its ends are curved."""
    def at(r, y, a):
        return bm.verts.new((r * math.cos(math.radians(a)), y, BORE_Z + r * math.sin(math.radians(a))))
    rings = [[at(r, y, a) for y, a in points] for r in (r0, *between, r1)]
    n = len(points)
    middle = [sum(p[k] for p in points) / n for k in (0, 1)]
    ends = at(r0, *middle), at(r1, *middle)
    for i in range(n):
        j = (i + 1) % n
        for a, b in zip(rings, rings[1:]):
            bm.faces.new((a[i], a[j], b[j]))
            bm.faces.new((a[i], b[j], b[i]))
        bm.faces.new((rings[0][j], rings[0][i], ends[0]))
        bm.faces.new((rings[-1][i], rings[-1][j], ends[1]))


def _port(bm):
    """A long hole with full round ends, wrapped over the tube's right shoulder."""
    y0, y1, a0, a1 = frame.PORT
    per = math.radians(1) * TUBE
    half = (a1 - a0) * per / 2
    line = []
    for end, start in ((y1 - half, -90), (y0 + half, 90)):
        for k in range(17):
            a = math.radians(start + 11.25 * k)
            line.append((end + half * math.cos(a), 180 - (a0 + a1) / 2 - half * math.sin(a) / per))
    # a ring at each face of the wall keeps the edges true there
    _around(bm, line, mm(14), mm(30), (TUBE_IN - mm(0.03), TUBE - mm(0.02)))


def _slot(bm):
    y0, y1 = frame.HANDLE_Y - SLOT_HALF - mm(0.2), frame.SLOT_END
    with radial(bm, frame.HANDLE_ANGLE):
        front = [(y0 + SLOT_HALF - SLOT_HALF * math.sin(a), SLOT_HALF * math.cos(a)) for a in (math.pi * k / 8 for k in range(9))]
        mesh.loft(bm, [[(x, y, z) for y, z in [(y1, SLOT_HALF), *front, (y1, -SLOT_HALF)]] for x in (mm(13), mm(24))])


def _slot_hole(bm):
    """The round hole the handle is drawn out through."""
    with radial(bm, 37.5, frame.SLOT_END):
        mesh.lathe(bm, [(0, mm(4.9)), (mm(12), mm(4.9))], (mm(12), 0, 0), (1, 0, 0), 20)


def _windows(bm):
    a0, a1 = WINDOW_ARC
    for c0, c1 in WINDOWS:
        steps = [a0 + (a1 - a0) * k / 6 for k in range(7)]
        _around(bm, [(Y(c0), a) for a in steps] + [(Y(c1), a) for a in reversed(steps)], mm(13), mm(26))


def _feed(bm):
    mesh.box(bm, (-mm(12.2), Y(317.5), BORE_Z - mm(26)), (mm(12.2), Y(403.5), frame.FEED_Z))


def _loops(bm):
    for front, bends, rear in LOOPS:
        with radial(bm, LOOP_ANGLE):
            for c0, c1 in (front, rear):
                mesh.slab(bm, [(Y(c0), -mm(2.6), mm(1.2)), (Y(c1), -mm(2.6), mm(1.2)), (Y(c1), mm(2.6), mm(1.2)), (Y(c0), mm(2.6), mm(1.2))],
                          TUBE - mm(0.5), TUBE + mm(1.5), mm(0.4), steps=1, segs=2)
            foot, top = TUBE + mm(1.0), TUBE + LOOP_HIGH
            a, b, c, d = (Y(k) for k in bends)
            e = mm(1.6)
            path = [(foot, Y(front[1]) - mm(2.6)), (foot, a - e), (foot + e * 0.6, a + e * 0.4), (top - e * 0.7, b - e * 0.7), (top, b + e), ((top + mm(0.1)), (b + c) / 2),
                    (top, c - e), (top - e * 0.7, c + e * 0.7), (foot + e * 0.6, d - e * 0.4), (foot, d + e), (foot, Y(rear[0]) + mm(2.6))]
            mesh.sweep(bm, [(x, y, 0.0) for x, y in path], WIRE, 8)


def _plate(bm):
    """The long flat strip the rear sight is bent up from."""
    foot, top = BORE_Z + TUBE - mm(1.1), Z(28.6)
    mesh.box(bm, (-mm(5.2), Y(PLATE[0]), foot), (mm(5.2), Y(PLATE[1]), top))


def _leaf(bm):
    mesh.slab(bm, frame.pts(LEAF), -mm(4.3), mm(4.3), 0.0, segs=3)


def _notch(bm):
    mesh.box(bm, (-mm(1.5), Y(660), Z(23.4)), (mm(1.5), Y(690), Z(10)))


def _front_base(bm):
    """A saddle bent to the tube."""
    c0, c1, reach = FRONT_BASE
    r0, r1, e = TUBE - mm(0.6), TUBE + mm(2.1), mm(0.5)
    rings = []
    for y, k in ((Y(c0), e), (Y(c0) + e, 0.0), (Y(c1) - e, 0.0), (Y(c1), e)):
        top = [math.radians(90 - reach + 2 * reach * i / 8) for i in range(9)]
        rings.append([(r * math.cos(a), y, BORE_Z + r * math.sin(a)) for r, line in ((r0, top), (r1 - k, top[::-1])) for a in line])
    mesh.loft(bm, rings)


def _front_strip(bm):
    mesh.prism(bm, mesh.strip([P(*p) for p in FRONT_STRIP], mm(1.1)), -mm(0.95), mm(0.95))


def build():
    made("Receiver", _tube, shading.TUBE, 0.2, angle=179, sharp=32, segments=1, merge=mm(0.02),
         first=(_hole_row(0), _hole_row(45), _slot_hole, _port, _windows, _feed), cut=_slot)
    made("RearSight", fuse(_plate, _leaf), shading.TUBE, 0.25, angle=50, segments=1, cut=_notch)
    made("FrontSight", fuse(_front_base, _front_strip), shading.TUBE, 0.12, angle=50, segments=1)
    made("SlingLoops", _loops, shading.TUBE, 0.2, angle=60, segments=1)
