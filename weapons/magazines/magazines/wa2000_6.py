"""The Walther WA 2000's six-round steel magazine for the 7.62 mm NATO: a short straight box whose lower half,
the part that shows under the stock, stands a little proud behind a curved step.

The part that shows is read from the rifle's right side picture, but the box is 3 mm longer than it looks there,
because the shared round would not fit otherwise. Its width is worked out from two staggered rows of rounds, and
the part inside the rifle is judged.

Origin: the back edge where it leaves the stock, on the middle plane. Its front is towards -Y."""
import math

from mathutils import Matrix

from weapon_kit import mesh, wear
from weapon_kit.maker import Maker
from weapon_kit.shapes import crease

from . import round762

mm = mesh.mm_

SET, PREFIX, COLLECTION = "WA2000Mag6", "WA2000MAG", "Mag_WA2000_6"
FINISH = "WA2000Steel"
DEPTH, HALF, WALL = 73.4, 12.4, 0.9
TOP, FOOT = mm(45.8), -mm(37.4)
# half the section, back to front: (half width, distance from the back edge)
SECTION = [(10.2, 0.0), (11.8, 0.5), (HALF, 1.7), (HALF, 66.5), (11.6, 69.6), (9.8, 72.2), (7.2, DEPTH)]
STEP = 1.25  # how far the lower half stands out
# the step's line and the lower half's outline: (forward of the back edge, down from the origin, corner radius)
CASING = [(1.6, 2.6, 0), (26.0, 2.8, 24), (45.0, 11.6, 60), (57.0, 23.6, 50), (63.6, 29.4, 6), (68.6, 30.0, 0), (68.6, 38.55, 0), (1.6, 38.55, 0)]
PLATE = [(-3.4, 37.0, 0.5), (71.6, 37.0, 0.6), (71.6, 39.7, 0.6), (-3.4, 39.7, 0.5)]
SOLE = [(-0.6, 39.2, 0), (70.6, 39.2, 0), (70.6, 41.4, 1.2), (66.0, 43.2, 1.0), (3.8, 42.7, 1.5)]
LIP_OUT, LIP_IN = mm(11.4), mm(5.2)
_R = round762.DIAMETER / 2
LIPS_TOP = mm(58.4)
FIRST = (mm(2.4), LIPS_TOP - mm(0.6) - _R)
_NEXT_X = -mm(HALF - WALL) + _R
NEXT = (_NEXT_X, FIRST[1] - math.sqrt(round762.DIAMETER ** 2 - (FIRST[0] - _NEXT_X) ** 2))


def _ring(z):
    side = [(mm(x), -mm(d), z) for x, d in SECTION]
    return side + [(-x, y, v) for x, y, v in reversed(side)]


def _side(points):
    return [(-mm(d), -mm(s), mm(r)) for d, s, r in points]


def _body(bm):
    mesh.loft(bm, [_ring(z) for z in (TOP, FOOT)])
    mesh.slab(bm, _side(CASING), -mm(HALF + STEP), mm(HALF + STEP), mm(0.6), steps=1, segs=16)
    mesh.slab(bm, _side(PLATE), -mm(HALF + 2.6), mm(HALF + 2.6), mm(0.5), steps=1)
    mesh.slab(bm, _side(SOLE), -mm(HALF + 1.3), mm(HALF + 1.3), mm(0.8), steps=1)
    lips = _side([(1.2, -44.6, 0), (1.2, -58.4, 1.5), (42.0, -58.4, 4), (55.2, -44.6, 0)])
    for side in (1, -1):
        x0, x1 = sorted((side * LIP_IN, side * LIP_OUT))
        mesh.slab(bm, lips, x0, x1, mm(1.4), steps=2)


def _rounds(bm):
    for (x, z), arc, sides in ((FIRST, (-130.0, 130.0), 14), (NEXT, (-60.0, 60.0), 7)):
        round762.build(bm, (x, -mm(1.5), z), (0, -1, 0), (0, 0, 1), 0, 1, sides=sides, arc=arc)


def paint(g, co, m, col, rough, w):
    m["rub"] = wear.edges(g, co, m, mm(0.6), 0.55)
    return col, rough, g.math("MULTIPLY", m["rub"], 0.75), None


def place(matrix, material, collection=COLLECTION, prefix=PREFIX):
    """Made at the scene's origin and then moved, so the saved UVs fit it on every gun."""
    made = Maker(prefix, collection)
    body = crease(made("Mag6", _body, material(FINISH), 0.2, angle=179, segments=1), 34)
    made("Rounds", _rounds, [material("Brass"), material("Copper")], 0.05, angle=179, segments=1, parent=body)
    body.location = Matrix(matrix).to_translation()
    return body
