"""The UMP45's 25-round polymer magazine: .45, straight, with a window strip up each side."""
import math

from mathutils import Matrix

from weapon_kit import mesh
from weapon_kit.scene import finish, part
from weapon_kit.settle import settle

from . import round45

mm = mesh.mm_

COLLECTION = "Mag_UMP45"
BEVEL_ANGLE = 50.0
DEPTH, HALF, WALL = mm(40.2), mm(13.2), mm(1.6)
CAP_Z, LIPS_Z = mm(43.0), mm(51.0)
LIP_OUT, LIP_IN = mm(9.6), mm(4.4)
FLOOR_Z, PLATE_Z = -mm(191.0), -mm(175.0)

# the strip: its middle's distance forward of the back, width, top and bottom
STRIP = (mm(17.0), mm(5.6), mm(3.0), -mm(109.0))
RELIEF = (mm(3.4), mm(0.7))  # the shallow surround the strip is let into
POCKET_X = mm(1.5)

ROUND_BASE_Y = -mm(3.2)
_R = round45.DIAMETER / 2
STACK_X = HALF - WALL - _R
STEP = math.sqrt((round45.DIAMETER + mm(0.1)) ** 2 - (2 * STACK_X) ** 2)
TOP = (mm(2.2), LIPS_Z - mm(0.6) - _R)
NEXT = (-STACK_X, TOP[1] - math.sqrt(round45.DIAMETER ** 2 - (TOP[0] + STACK_X) ** 2))


def _section(grow=0.0, front=0.0):
    """Across the body, back to front: the front edge is drawn in."""
    h, d = HALF + grow, DEPTH + grow + front
    side = [(h - mm(0.4), grow, mm(2.2)), (h, -mm(6), 0.0), (h, -DEPTH + mm(6.4), mm(1.0)),
            (h - mm(1.5), -DEPTH + mm(5.4), mm(1.0)), (h - mm(2.4), -d, mm(3.0))]
    return mesh.fillet(side + [(-x, y, r) for x, y, r in reversed(side)], 0.0, segs=3)


def _body(bm):
    ring = _section()
    mesh.loft(bm, [[(x, y, z) for x, y in ring] for z in (PLATE_Z - mm(1), CAP_Z)])
    foot = _section(mm(1.1), mm(1.6))
    tight = _section(-mm(0.2), mm(0.8))

    def at(section, z):
        return [(x, y, z) for x, y in section]
    mesh.loft(bm, [at(_section(mm(0.2)), PLATE_Z + mm(1.5)), at(foot, PLATE_Z),
                   at(foot, FLOOR_Z + mm(1.6)), at(tight, FLOOR_Z)])
    lips = [(-mm(2.5), CAP_Z - mm(1), mm(1)), (-mm(2.5), LIPS_Z, mm(2)),
            (-mm(25), LIPS_Z, mm(3)), (-mm(32), CAP_Z - mm(1), mm(1))]
    for side in (1, -1):
        x0, x1 = sorted((side * LIP_IN, side * LIP_OUT))
        mesh.slab(bm, lips, x0, x1, mm(1.0), steps=1)


def _strip(grow, top=0.0):
    y, w, z1, z0 = STRIP
    half = w / 2 + grow
    r = half * 0.98
    return mesh.fillet([(-y - half, z0 - grow), (-y + half, z0 - grow), (-y + half, z1 + grow),
                        (-y - half, z1 + grow)], r, segs=3)


def _strip_cuts(bm):
    for side in (1, -1):
        mesh.prism(bm, _strip(0.0), *sorted((side * POCKET_X, side * (HALF + mm(3)))))
        mesh.prism(bm, _strip(RELIEF[0] / 2), *sorted((side * (HALF - RELIEF[1]),
                                                       side * (HALF + mm(4)))))


def _rounds(bm):
    for (x, z), arc, sides in ((TOP, (-125.0, 125.0), 10), (NEXT, (-55.0, 60.0), 5)):
        round45.build(bm, (x, ROUND_BASE_Y, z), (0, -1, 0), (0, 0, 1), 0, 1, sides=sides, arc=arc)
    y, w, _, bottom = STRIP
    a = (y + ROUND_BASE_Y - w / 2 - mm(0.6)) * 1000
    k, z = 1, NEXT[1]
    while z > bottom - _R:
        z -= STEP
        side = 1 if k % 2 else -1
        k += 1
        if z < STRIP[2] + _R:
            round45.build(bm, (side * STACK_X, ROUND_BASE_Y, z), (0, -1, 0), (side, 0, 0), 0, 1,
                          sides=8, arc=(-100.0, 100.0), start=a, end=a + w * 1000 + 1.2)


def place(collection, origin, tilt, body_mat, brass_mat, copper_mat, prefix="UMP45"):
    """The origin is the back edge where it leaves the well; `tilt` leans the foot forward, in
    degrees. It is made upright at the scene's origin and then moved, so the cuts come out the
    same here as on every gun and the saved UVs fit."""
    body = part(prefix + "_Mag25", collection, _body, body_mat)
    finish(body, mm(0.35), angle=BEVEL_ANGLE, segments=1, cut=_strip_cuts)
    settle(body)
    rounds = part(prefix + "_Rounds", collection, _rounds, [brass_mat, copper_mat], parent=body)
    lean = Matrix.Rotation(math.radians(-tilt), 4, "X")
    for ob in (body, rounds):
        ob.data.transform(lean)
    body.location = origin
    return body
