"""The TEC-9's 32-round 9 mm magazine: a long, plain, straight box with a strip up its lower front.
Origin: the middle of its back edge where it leaves the housing. Its front is towards -Y."""
from mathutils import Matrix

from weapon_kit import mesh, wear
from weapon_kit.maker import Maker
from weapon_kit.pistol import magazine as box
from weapon_kit.pistol import round9
from weapon_kit.shapes import crease

mm = mesh.mm_

SET, PREFIX, COLLECTION = "TEC9Mag32", "TEC9MAG", "Mag_TEC9"
FINISH = "TEC9Steel"
DEPTH, HALF = mm(33.0), mm(11.2)
LIPS, FOOT = mm(73.7), -mm(144.6)
COLUMN = box.Column(-DEPTH, 0.0, 0.0, 0.0)
# (height, half width, front inset, back inset, front and back corner radii in mm)
BODY = ((FOOT, 11.2, 0.0, 0.0, 3.0, 2.2), (LIPS - mm(11), 11.2, 0.0, 0.0, 3.0, 2.2), (LIPS - mm(2.6), 11.0, 0.2, 0.0, 3.0, 2.2),
        (LIPS - mm(1.0), 10.2, 0.6, 0.0, 2.8, 2.0), (LIPS, 9.2, 1.2, 0.3, 2.4, 1.6))
ROUND_X, TOP_ROUND = mm(5.0), LIPS - mm(5.4)
# side (1 is the left), how far below the top round
ROUNDS = ((1, 0.0), (-1, 4.6))


def _body(bm):
    box.body(bm, COLUMN, [(z, *(mm(v) for v in rest)) for z, *rest in BODY], corner=3)


def _room(bm):
    """Between the lips, and wider below them where the two columns of rounds lie."""
    top, foot = LIPS + mm(5), LIPS - mm(24)
    half = [(mm(7.5), top), (mm(7.5), LIPS - mm(0.8)), (mm(10.2), LIPS - mm(3.6)), (mm(10.2), foot)]
    mesh.extrude_y(bm, half + [(-x, z) for x, z in reversed(half)], -DEPTH + mm(1.6), -mm(1.7))


def _throat(bm):
    box.throat(bm, COLUMN, LIPS, mm(8.0), mm(19))


def _strip(bm):
    """The stiffening strip up the lower front."""
    y = -DEPTH
    mesh.slab(bm, [(y - mm(1.3), FOOT + mm(1.2)), (y + mm(0.6), FOOT + mm(1.2)), (y + mm(0.6), FOOT + mm(58.0)), (y - mm(1.3), FOOT + mm(57.4))],
              -mm(7.0), mm(7.0), mm(0.3), steps=1)


def _plate(bm):
    """The floor plate with a tab turned down at each end."""
    box.floorplate(bm, -DEPTH - mm(2.6), mm(1.0), mm(10.4), lambda y: FOOT + mm(0.6), lambda y: FOOT - mm(1.5), mm(1.4), mm(1.0), mm(0.5), 2)
    for y0, y1, drop in ((-DEPTH - mm(1.7), -DEPTH - mm(0.3), 4.6), (-mm(1.0), mm(0.4), 3.7)):
        mesh.box(bm, (-mm(5.0), y0, FOOT - mm(drop)), (mm(5.0), y1, FOOT - mm(1.2)))


def _rounds(bm):
    for side, drop in ROUNDS:
        round9.build(bm, (side * ROUND_X, -mm(2.0), TOP_ROUND - mm(drop)), 2.0, 0, 1, segs=12)


def paint(g, co, m, col, rough, w):
    m["rub"] = wear.edges(g, co, m, mm(0.6), 0.6)
    return col, rough, g.math("MULTIPLY", m["rub"], 0.75), None


def place(at, mat, prefix=PREFIX, collection=COLLECTION):
    """`at` is the matrix of the origin."""
    make = Maker(prefix, collection)
    body = make("Mag32", _body, mat(FINISH), 0.3, angle=40, segments=1, first=(_room,), cut=_throat)
    fittings = make("Fittings", _strip_and_plate, mat(FINISH), 0.2, angle=50, segments=1, parent=body)
    rounds = make("Rounds", _rounds, [mat("Brass"), mat("Copper")], 0.1, angle=179, segments=1, parent=body)
    crease(rounds, 40)
    body.location = Matrix(at).to_translation()
    return fittings.parent


def _strip_and_plate(bm):
    _strip(bm)
    _plate(bm)
