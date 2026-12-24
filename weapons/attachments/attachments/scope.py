"""A 4x24 telescopic sight, sized after the Hensoldt Fero Z24, and the two rings that hold it.

Its length, tube, end diameters and height come from the Z24's manual and dealers' listings. No
picture was used, so the turrets' shapes and the rings are guesses.

Origin: the middle of the front rim, on the optical axis, tube along +Y. The rings' feet stand
FOOT below the axis and are 2 * FOOT_HALF wide: a gun's mount offers a flat bar there, long
enough for both.
"""
from weapon_kit import mesh
from weapon_kit.scene import finish

from .placing import fitted
from .shading import material

mm = mesh.mm_

SET = "Scope4x24"
LENGTH = mm(223.0)
FOOT = mm(20.7)
FOOT_HALF = mm(10.5)
TUBE_R, END_R = mm(13.5), mm(16.25)
RINGS = ((mm(62.0), mm(80.0)), (mm(138.0), mm(156.0)))
MIDDLE = mm(109.0)
RING_R = mm(17.2)
TURRETS = mm(107.0)
LENS_T = (mm(5.0), mm(217.0))
SEGS = 28


def _body(bm):
    t0, t1 = LENS_T
    prof = [(t0, 0), (t0, mm(13.4)), (0, mm(14.4)), (0, mm(15.6)), (mm(0.7), END_R),
            (mm(37.0), END_R), (mm(38.0), mm(15.6)), (mm(49.0), TUBE_R), (mm(89.0), TUBE_R),
            (mm(91.0), mm(15.6)), (mm(123.0), mm(15.6)), (mm(125.0), TUBE_R),
            (mm(166.0), TUBE_R), (mm(172.0), mm(15.6)), (mm(173.0), END_R), (mm(182.0), END_R),
            (mm(183.0), mm(15.3)), (mm(185.5), mm(15.3)), (mm(186.5), END_R), (mm(221.5), END_R),
            (LENGTH, mm(15.0)), (LENGTH, mm(12.6)), (t1, mm(11.6)), (t1, 0)]
    mesh.lathe(bm, prof, (0, 0, 0), (0, 1, 0), SEGS)
    for f in bm.faces:
        ys = [v.co.y for v in f.verts]
        if max(ys) - min(ys) < 1e-7 and min(abs(ys[0] - t) for t in LENS_T) < 1e-6:
            f.material_index = 1
    _turret(bm, (0, 0, 1), mm(22.3), mm(10.5))
    _turret(bm, (-1, 0, 0), mm(27.0), mm(10.5))
    _turret(bm, (1, 0, 0), mm(19.5), mm(8.5))


def _turret(bm, axis, top, r):
    """A collar out of the saddle and its cap, stepped, with a dished top."""
    mesh.lathe(bm, [(mm(8.0), r - mm(0.8)), (top - mm(5.0), r - mm(0.8)), (top - mm(4.6), r),
                    (top - mm(0.7), r), (top, r - mm(0.7)), (top, r - mm(2.4)),
                    (top - mm(0.8), r - mm(3.0)), (top - mm(0.8), 0)], (0, TURRETS, 0), axis, 18)


def _rings(bm):
    for t0, t1 in RINGS:
        mesh.lathe(bm, [(0, TUBE_R - mm(0.1)), (0, RING_R), (t1 - t0, RING_R),
                        (t1 - t0, TUBE_R - mm(0.1))], (0, t0, 0), (0, 1, 0), SEGS, closed=True)
        low, high = -FOOT, -mm(16.0)
        foot = [(-FOOT_HALF, low), (FOOT_HALF, low), (FOOT_HALF, low + mm(3.4)),
                (mm(8.6), high + mm(1.0)), (-mm(8.6), high + mm(1.0)), (-FOOT_HALF, low + mm(3.4))]
        mesh.extrude_y(bm, foot, t0 + mm(1.5), t1 - mm(1.5))
        mid = (t0 + t1) / 2
        for side in (1, -1):
            x0, x1 = sorted((side * mm(14.6), side * mm(21.4)))
            mesh.box(bm, (x0, t0 + mm(2.0), -mm(3.8)), (x1, t1 - mm(2.0), mm(3.4)))
            for y in (mid - mm(3.8), mid + mm(3.8)):
                mesh.cylinder(bm, (side * mm(18.9), y, mm(3.0)), (side * mm(18.9), y, mm(5.4)),
                              mm(2.0), 10)


def place(collection, prefix, at, parent=None):
    r = fitted(prefix + "_Scope4x24Rings", collection, _rings, material("Anodised"), at, parent)
    finish(r, mm(0.4), segments=1, angle=40)
    s = fitted(prefix + "_Scope4x24", collection, _body, [material("Anodised"), material("Lens")],
               at, parent)
    finish(s, mm(0.25), segments=1, angle=60)
    return s
