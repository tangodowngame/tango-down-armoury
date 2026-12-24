"""A vertical foregrip that clamps on a rail under the handguard.

Origin: the middle of the clamp, on the rail's top face, which looks down here; the grip
hangs along -Z.
"""
from mathutils import Matrix

from weapon_kit import mesh, rail
from weapon_kit.scene import finish

from .cans import _turned
from .placing import fitted
from .shading import material

mm = mesh.mm_

SET = "Foregrip"
LENGTH = mm(108.0)
CLAMP = mm(34.0)  # along the rail
SEGS = 24
DOWN = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # -Y to -Z
RIBS = tuple(mm(66.0 + 5.4 * k) for k in range(5))


def _clamp(bm):
    """Wraps the rail with jaws under its edges."""
    lip, edge = rail.HALF + mm(0.4), rail.EDGE
    wall, foot = mm(15.0), -mm(7.0)
    sec = [(mm(10.0), foot - mm(4.0)), (wall - mm(1.0), foot), (wall, foot + mm(2.0)),
           (wall, edge + mm(1.4)), (wall - mm(2.4), edge + mm(3.0)),
           (rail.TOP_HALF + mm(1.0), edge + mm(3.0)), (lip, edge + mm(0.4)), (lip, -mm(0.4))]
    mesh.extrude_y(bm, sec + [(-x, z) for x, z in reversed(sec)], -CLAMP / 2, CLAMP / 2)
    for side in (1, -1):
        mesh.lathe(bm, [(-mm(1), 0), (-mm(1), mm(4.0)), (mm(2.6), mm(4.0)), (mm(2.6), mm(2.0)),
                        (mm(1.2), mm(2.0)), (mm(1.2), 0)],
                   (side * wall, 0, -mm(2.0)), (side, 0, 0), 12)


def _grip(bm):
    rings = [(mm(8.0), mm(15.2)), (mm(12.0), mm(14.6)), (mm(17.0), mm(12.8)),
             (mm(24.0), mm(11.8)), (mm(34.0), mm(12.2)), (mm(46.0), mm(13.6)),
             (mm(56.0), mm(14.6)), (RIBS[0] - mm(2.0), mm(14.8))]
    for t in RIBS:
        rings += [(t - mm(1.2), mm(14.8)), (t - mm(0.5), mm(13.6)), (t + mm(0.5), mm(13.6)),
                  (t + mm(1.2), mm(14.8))]
    cap = RIBS[-1] + mm(4.0)
    rings += [(cap, mm(14.6)), (cap + mm(0.6), mm(13.8)), (cap + mm(1.4), mm(13.8)),
              (cap + mm(2.0), mm(14.4), mm(1.8), 3), (LENGTH - mm(2.0), mm(13.8), mm(1.8), 3),
              (LENGTH, mm(12.0)), (LENGTH, mm(8.0)), (LENGTH - mm(2.0), mm(7.0))]
    with mesh.transformed(bm, DOWN):
        _turned(bm, rings, SEGS)


def place(collection, prefix, at, parent=None):
    clamp = fitted(prefix + "_ForegripClamp", collection, _clamp, material("GripBlack"), at, parent)
    finish(clamp, mm(0.5), segments=1, angle=40)
    grip = fitted(prefix + "_Foregrip", collection, _grip, material("GripBlack"), at, clamp)
    finish(grip, mm(0.3), segments=1, angle=40)
    grip.modifiers.remove(grip.modifiers["Bevel"])
    grip.data.set_sharp_from_angle(angle=0.6)
    return clamp
