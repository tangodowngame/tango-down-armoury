"""The steel under the stock: the trigger guard, the hinged floorplate with the magazine's spring, and the sling studs."""
import math

from weapon_kit import mesh
from weapon_kit.shapes import crease

from . import frame, shading
from .frame import P, Y, Z, made, mm, pts

GUARD_OUT = [(449.0, 206, 5), (449.6, 230, 10), (454, 240.5, 14), (463, 247.6, 16), (482, 250.4, 40), (500, 249.8, 30), (515, 246.8, 16), (526.5, 239.4, 14),
             (533, 229, 14), (536.4, 214, 8), (537, 202.6, 0)]
GUARD_IN = [(518.6, 202.6, 4), (521.8, 224, 9), (519.4, 233.5, 9), (512.6, 241.6, 9), (499, 246.0, 24), (483, 246.8, 40), (468.5, 244.2, 14), (460.4, 237.4, 12),
            (456.6, 228, 12), (458.6, 206, 6)]
GUARD_HALF = mm(8.6)
PLATE = [(438, 209.0, 0.5), (441, 212.0, 1), (450, 212.4, 0), (536.4, 208.6, 0), (536.4, 200, 0), (438, 206, 0)]
FLOOR = [(538.2, 209.4, 1.2), (560, 209.0, 0), (600, 206.9, 0), (640, 204.8, 0), (661, 203.6, 5), (668, 201.6, 6), (674.5, 197.0, 1), (674.5, 191.4, 0), (538.2, 199.8, 0)]
FLOOR_HALF = mm(12.6)
HINGE = P(671, 197.4)
CATCH = [(509.6, 238.6, 2), (514, 236.4, 2), (520.5, 237.4, 1), (522.5, 242, 0), (510, 244.6, 0)]
STUDS = ((156.2, 304.6, 296.0), (1002.2, 195.4, 187.0))  # column and row of the eye, and how far up the neck goes


def _guard(bm):
    """The bow is one strip bent round, broad across the rifle and rounded at its edges."""
    n = 34
    outer = mesh.resample(mesh.fillet(pts(GUARD_OUT), 0.0, 5, closed=False), n)
    inner = mesh.resample(mesh.fillet(pts(list(reversed(GUARD_IN))), 0.0, 5, closed=False), n)
    w, rings = GUARD_HALF, []
    section = [(1.0, 0.30), (0.93, 0.08), (0.80, 0.0), (-0.80, 0.0), (-0.93, 0.08), (-1.0, 0.30), (-1.0, 0.70), (-0.93, 0.92), (-0.80, 1.0),
               (0.80, 1.0), (0.93, 0.92), (1.0, 0.70)]
    for i, (o, q) in enumerate(zip(outer, inner)):
        k = 1.0 - 0.16 * math.sin(math.pi * i / (n - 1))
        rings.append([(w * k * x, o[0] + (q[0] - o[0]) * t, o[1] + (q[1] - o[1]) * t) for x, t in section])
    mesh.loft(bm, rings)
    mesh.slab(bm, pts(PLATE), -mm(9.8), mm(9.8), mm(0.6), steps=1)
    # the button that lets the floorplate down
    mesh.slab(bm, pts(CATCH), -mm(4.4), mm(4.4), mm(0.7), steps=1)
    for side in (1, -1):
        mesh.lathe(bm, [(-mm(1.0), mm(2.0)), (mm(1.1), mm(2.0)), (mm(1.5), mm(1.6))], (side * mm(8.2), *P(526.4, 221.5)), (side, 0, 0), 12)


def _guard_cuts(bm):
    mesh.box(bm, (-mm(4.4), Y(484), Z(214.5)), (mm(4.4), Y(461), Z(190)))


def _floorplate(bm):
    mesh.slab(bm, pts(FLOOR), -FLOOR_HALF, FLOOR_HALF, mm(1.8), steps=2, segs=4)
    # the spring under the magazine's follower goes with the plate
    leaf = [(640, 201, 0), (640, 192.5, 1.7), (556, 192.5, 1.7), (556, 187.6, 1.7), (636, 187.6, 1.7), (636, 182.7, 1.7), (556, 182.7, 0)]
    line = mesh.fillet(pts(leaf), 0.0, 3, closed=False)
    edge, n, w = mesh.strip(line, mm(1.1)), len(line), mm(4.5)
    mesh.loft(bm, [[(-w, *edge[i]), (w, *edge[i]), (w, *edge[-1 - i]), (-w, *edge[-1 - i])] for i in range(n)])


def _studs(bm):
    for c, r, neck in STUDS:
        y, z = P(c, r)
        mesh.lathe(bm, [(-mm(2.3), mm(1.7)), (-mm(2.3), mm(4.0)), (-mm(1.7), mm(4.6)), (mm(1.7), mm(4.6)), (mm(2.3), mm(4.0)), (mm(2.3), mm(1.7))],
                   (0, y, z), (1, 0, 0), 20, closed=True)
        top = Z(neck)
        mesh.box(bm, (-mm(3.6), y - mm(3.9), z + mm(2.6)), (mm(3.6), y + mm(3.9), top))


def build():
    steel = shading.STEEL
    made("TriggerGuard", _guard, steel, 0.2, angle=179, sharp=48, segments=1, cut=_guard_cuts)
    crease(made("Floorplate", _floorplate, steel, 0.2, (0.0, *HINGE), 179, segments=1), 45)
    crease(made("SlingStuds", _studs, steel, 0.2, angle=179, segments=1), 40)
