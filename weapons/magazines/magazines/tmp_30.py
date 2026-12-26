"""The Steyr TMP's 30-round 9 mm magazine: a thick-walled plastic box, straight, narrower towards the front, with
three sunk panels down each side. The round counts are on its left and peep holes on its right.
Origin: the middle of its back edge where it leaves the grip. Its front is towards -Y."""
from mathutils import Matrix

from weapon_kit import markings, mesh, slivers, wear
from weapon_kit.maker import Maker
from weapon_kit.markings import Decal
from weapon_kit.pistol import magazine as box
from weapon_kit.pistol import round9
from weapon_kit.shapes import across, crease

mm = mesh.mm_

SET, PREFIX, COLLECTION = "TMPMag30", "TMPMAG", "Mag_TMP"
FINISH = "TMPPolymer"
DEPTH, HALF = mm(35.4), mm(12.0)
LIPS, FOOT = mm(119.5), -mm(78.6)
COLUMN = box.Column(-DEPTH, 0.0, 0.0, 0.0)
# (height, taken off all round in mm)
BODY = ((FOOT, 1.6), (FOOT + mm(0.6), 0.6), (FOOT + mm(1.8), 0.0), (LIPS - mm(10), 0.0), (LIPS - mm(2.4), 0.2), (LIPS - mm(0.8), 0.9), (LIPS, 1.9))
ROUND_X, TOP_ROUND = mm(5.0), LIPS - mm(5.3)
ROUNDS = ((1, 0.0), (-1, 4.6))  # side (1 is the left), how far below the top round

# the sunk panels: their outline and floor along the side, and how each runs down it, all in mm
PANEL, FLOOR, SUNK = (-26.8, -17.6), (-25.0, -19.4), 1.5
PANELS = ((0.4, -17.2), (-19.6, -37.2), (-39.8, -57.4))
SLOPE = 1.6
HOLES = ((-12.4, 0.6), (-11.9, -24.6))  # (along, height)
HOLE_R = mm(1.25)
COUNTS = (("25", -14.0, 0.6), ("30", -14.0, -24.4))
DIGIT = mm(3.7)
WINDOW = (-mm(17.4), -mm(32), mm(8), mm(40))


def _plan(e, z):
    """The box's section with `e` taken off all round."""
    h = HALF - e
    line = [(h, -e, mm(2.2)), (-h, -e, mm(2.2)), (-h, -DEPTH + mm(8.4), mm(1.5)), (-h + mm(3.1), -DEPTH + e, mm(2.8)), (h - mm(3.1), -DEPTH + e, mm(2.8)), (h, -DEPTH + mm(8.4), mm(1.5))]
    return [(x, y, z) for x, y in mesh.fillet(line, 0.0, steps=(3, 3, 1, 3, 3, 1))]


def _body(bm):
    mesh.loft(bm, [_plan(mm(e), z) for z, e in BODY])


def _room(bm):
    """Between the lips, and wider below them where the two columns of rounds lie."""
    rings = []
    for up, wide in ((-24.0, 1.0), (-3.6, 1.0), (-0.8, 0.74), (5.0, 0.74)):
        rings.append([(x * wide, y, z) for x, y, z in _plan(mm(1.9), LIPS + mm(up))])
    mesh.loft(bm, rings)


def _throat(bm):
    box.throat(bm, COLUMN, LIPS, mm(8.0), mm(20))


def _sides(bm):
    _throat(bm)
    for s in (1, -1):
        for top, foot in PANELS:
            rings = []
            for x, (y0, y1), k in ((HALF + mm(0.6), PANEL, 0.0), (HALF, PANEL, 0.0), (HALF - mm(SUNK), FLOOR, SLOPE)):
                z0, z1 = mm(foot + k), mm(top - k)
                rings.append([(s * x, mm(y0), z0), (s * x, mm(y1), z0), (s * x, mm(y1), z1), (s * x, mm(y0), z1)])
            mesh.loft(bm, rings)
    for y, z in HOLES:
        across(bm, (mm(y), mm(z)), HOLE_R, -HALF + mm(3.0), -HALF - mm(2), 14)


def _rounds(bm):
    for side, drop in ROUNDS:
        round9.build(bm, (side * ROUND_X, -mm(2.7), TOP_ROUND - mm(drop)), 2.0, 0, 1, segs=12)
    for y, z in HOLES:  # the cases behind the peep holes
        across(bm, (mm(y), mm(z)), HOLE_R + mm(0.4), -HALF + mm(4.4), -HALF + mm(1.6), 8)


_made = []


def decal():
    if not _made:
        d = Decal(FINISH + "Counts", WINDOW)
        for text, y, z in COUNTS:
            d.text([text], mm(y), mm(z) + DIGIT / 2, height=DIGIT, spacing=1.05)
        _made.append(d)
    return _made[0]


def images():
    return [decal().name]


def _counts(g, co):
    p, n = markings.xyz(g, co), markings.normal(g)
    return markings.project(g, decal(), p["Y"], p["Z"], g.ramp(n["X"], 0.9, 0.97))


def paint(g, co, m, col, rough, w):
    m["rub"] = wear.edges(g, co, m, mm(0.6), 0.5)
    col = g.mixc(g.math("MULTIPLY", _counts(g, co), 0.8), col, (0.008, 0.008, 0.008))
    return col, rough, g.math("MULTIPLY", m["rub"], 0.7), None


def height(g, co):
    return g.math("MULTIPLY", _counts(g, co), -0.8)


def place(at, mat, prefix=PREFIX, collection=COLLECTION):
    """`at` is the matrix of the origin."""
    make = Maker(prefix, collection)
    body = make("Mag30", _body, mat(FINISH), 0.3, angle=40, segments=1, first=(_room,), cut=_sides)
    slivers.clear(body)
    rounds = make("Rounds", _rounds, [mat("Brass"), mat("Copper")], 0.1, angle=179, segments=1, parent=body)
    crease(rounds, 40)
    body.location = Matrix(at).to_translation()
    return body
