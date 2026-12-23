"""The M68 close combat optic and the ring that clamps its tube.

Origin: the middle of the front rim, on the optical axis, tube along +Y. The ring's foot
stands FOOT below the axis: a gun's mount offers a flat there, FOOT_Y long and
2 * FOOT_HALF wide.
"""
import math

from weapon_kit import mesh
from weapon_kit.scene import finish

from .placing import fitted
from .shading import material

mm = mesh.mm_

SET = "CCO"
LENGTH = mm(130.0)
FOOT = mm(25.8)
FOOT_Y = (mm(82.0), mm(107.5))
FOOT_HALF = mm(10.5)
LOW_R = mm(22.0)
RING_T = (mm(84.0), mm(106.0))
LENS_T = (mm(5.0), mm(126.0))
SEGS = 24


def _body(bm):
    prof = [(LENS_T[0], 0), (LENS_T[0], mm(16.5)), (0, mm(16.5)), (0, mm(21.0)),
            (mm(1.5), mm(22.0)), (mm(28.0), mm(22.0)), (mm(34.0), mm(15.5)),
            (mm(46.0), mm(15.5)), (mm(48.0), mm(18.0)), (mm(82.0), mm(18.0)),
            (mm(84.0), mm(15.5)), (mm(108.0), mm(15.5)), (mm(112.0), mm(18.5)),
            (mm(128.5), mm(19.0)), (LENGTH, mm(18.0)), (LENGTH, mm(14.0)), (LENS_T[1], mm(14.0)),
            (LENS_T[1], 0)]
    mesh.lathe(bm, prof, (0, 0, 0), (0, 1, 0), SEGS)
    for f in bm.faces:
        ys = [v.co.y for v in f.verts]
        if max(ys) - min(ys) < 1e-7 and min(abs(ys[0] - t) for t in LENS_T) < 1e-6:
            f.material_index = 1
    y = mm(60.0)
    for axis in ((0, 0, 1), (-1, 0, 0)):
        mesh.lathe(bm, [(mm(9.0), mm(8.5)), (mm(25.0), mm(8.5)), (mm(26.0), mm(7.5)), (mm(26.0), 0)],
                   (0, y, 0), axis, 16)
    a = math.radians(30.0)
    rib = [(mm(6.0), mm(10.0)), (mm(19.0), mm(10.0))]
    for k in range(3):
        t = mm(20.0 + k * 3.6)
        rib += [(t, mm(11.5)), (t + mm(1.8), mm(11.0))]
    rib += [(mm(31.0), mm(11.0)), (mm(31.0), 0)]
    mesh.lathe(bm, rib, (0, mm(77.0), 0), (math.sin(a), 0, math.cos(a)), 16)


def _ring(bm):
    t0, t1 = RING_T
    y0, y1 = FOOT_Y
    low, high = -FOOT - mm(0.5), -mm(17.0)
    sec = [(-FOOT_HALF, low), (FOOT_HALF, low), (FOOT_HALF, high - mm(1.0)),
           (mm(9.0), high + mm(1.0)), (-mm(9.0), high + mm(1.0)), (-FOOT_HALF, high - mm(1.0))]
    mesh.extrude_y(bm, sec, y0, y1)
    mesh.lathe(bm, [(0, mm(15.6)), (0, mm(19.0)), (t1 - t0, mm(19.0)), (t1 - t0, mm(15.6))],
               (0, t0, 0), (0, 1, 0), SEGS, closed=True)
    mesh.box(bm, (-mm(23.5), t0 + mm(4.0), -mm(19.0)), (-mm(15.0), t1 - mm(4.0), -mm(9.0)))
    for y in (y0 + mm(6.0), y1 - mm(6.0)):
        z = -FOOT + mm(4.5)
        mesh.cylinder(bm, (mm(10.0), y, z), (mm(11.6), y, z), mm(2.8), 10)


def place(collection, prefix, at, parent=None):
    r = fitted(prefix + "_M68Riser", collection, _ring, material("Anodised"), at, parent)
    finish(r, mm(0.4), segments=1, angle=40)
    s = fitted(prefix + "_SightM68", collection, _body, [material("Anodised"), material("Lens")],
               at, parent)
    finish(s, mm(0.4), segments=1, angle=60)
    return s
