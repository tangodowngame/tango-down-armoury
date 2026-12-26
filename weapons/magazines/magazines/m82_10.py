"""The Barrett M82's ten-round steel magazine for the .50 BMG: a deep box whose floor slopes up to the
front, with one broad channel pressed into each side.

Its outline is read from the rifle's right side picture. Its width is worked out from ten rounds in two
staggered rows. The part inside the rifle is judged.

Origin: the back edge where it leaves the housing, on the middle plane. Its front is towards -Y."""
import math

from mathutils import Matrix, Vector

from weapon_kit import mesh, wear
from weapon_kit.maker import Maker
from weapon_kit.shapes import crease

from . import round50

mm = mesh.mm_

SET, PREFIX, COLLECTION = "M82Mag10", "M82MAG", "Mag_M82_10"
FINISH = "M82Steel"
LEAN = 1.9  # degrees: its foot stands a little forward of its top
DEPTH, HALF, WALL = 144.8, 20.0, 1.2
TOP, FOOT_BACK, FOOT_FRONT = -mm(65.0), mm(77.4), mm(56.6)
# half the section, back to front: (half width, distance from the back edge)
SECTION = [(15.0, 0.0), (18.6, 0.9), (HALF, 3.0), (HALF, 9.0), (18.6, 10.6), (18.6, 47.0), (HALF, 48.6), (HALF, 71.0), (17.6, 73.6), (17.6, 90.6), (HALF, 93.2),
           (HALF, 131.0), (18.6, 132.6), (18.6, 139.4), (17.0, 143.0), (13.6, DEPTH)]
LIP, LIP_OUT, LIP_IN = mm(9.9), mm(18.6), mm(8.6)
TABS = ((23.0, 47.0), (109.0, 125.0))  # the floor plate's two pressed tongues, from the back
_down = Vector((-math.sin(math.radians(LEAN)), -math.cos(math.radians(LEAN))))
_ahead = Vector((-math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))))
_R = round50.DIAMETER / 2
LIPS_TOP = -TOP + LIP
FIRST = (mm(4.0), LIPS_TOP - mm(0.8) - _R)
_NEXT_X = -mm(HALF - WALL) + _R
NEXT = (_NEXT_X, FIRST[1] - math.sqrt(round50.DIAMETER ** 2 - (FIRST[0] - _NEXT_X) ** 2))


def at(s, d):
    """(y, z) at s below the origin and d in front of the back edge."""
    return tuple(_down * s + _ahead * d)


def _ring(s, grow=0.0, plain=False, tilt=0.0):
    middle, side = mm(DEPTH) / 2, []
    for x, d in SECTION:
        if plain and 6.0 < d < DEPTH - 14.5:
            x = HALF
        d = mm(d)
        side.append((mm(x) + grow, *at(s + tilt * d / mm(DEPTH), d + grow * (1 if d > middle else -1))))
    return side + [(-x, y, z) for x, y, z in reversed(side)]


def _body(bm):
    slope = FOOT_FRONT - FOOT_BACK
    mesh.loft(bm, [_ring(s, plain=s < -mm(29), tilt=slope if s > mm(40) else 0.0)
                   for s in (TOP, -mm(30), -mm(26), FOOT_BACK - mm(3.4), FOOT_BACK - mm(1.8))])
    # the floor plate's rim, and the tongues that lock it
    mesh.loft(bm, [_ring(FOOT_BACK - s, g, True, slope) for s, g in ((mm(2.2), -mm(0.5)), (mm(1.6), mm(0.5)), (mm(0.4), mm(0.5)), (0.0, 0.0))])
    for a, b in TABS:
        foot = [FOOT_BACK + slope * mm(d) / mm(DEPTH) for d in (a, b)]
        mesh.slab(bm, [(*at(foot[0] - mm(0.4), mm(a)), 0), (*at(foot[0] + mm(1.9), mm(a)), 0), (*at(foot[1] + mm(1.9), mm(b)), 0), (*at(foot[1] - mm(0.4), mm(b)), 0)],
                  -mm(13), mm(13), 0.0)
    lips = [(*at(TOP + mm(1), mm(3)), 0), (*at(TOP - LIP, mm(3)), mm(2)), (*at(TOP - LIP, mm(76)), mm(8)), (*at(TOP + mm(1), mm(92)), 0)]
    for side in (1, -1):
        x0, x1 = sorted((side * LIP_IN, side * LIP_OUT))
        mesh.slab(bm, lips, x0, x1, mm(2.4), steps=2)


def _rounds(bm):
    head = at(TOP - LIP / 2, mm(3.0))[0]
    for (x, z), arc, sides in ((FIRST, (-130.0, 130.0), 16), (NEXT, (-70.0, 70.0), 8)):
        round50.build(bm, (x, head, z), (0, -1, 0), (0, 0, 1), 0, 1, sides=sides, arc=arc)


def paint(g, co, m, col, rough, w):
    m["rub"] = wear.edges(g, co, m, mm(0.7), 0.6)
    return col, rough, g.math("MULTIPLY", m["rub"], 0.75), None


def place(matrix, material, collection=COLLECTION, prefix=PREFIX):
    """Made at the scene's origin and then moved, so the saved UVs fit it on every gun."""
    made = Maker(prefix, collection)
    body = crease(made("Mag10", _body, material(FINISH), 0.2, angle=179, segments=1), 34)
    made("Rounds", _rounds, [material("Brass"), material("Copper")], 0.05, angle=179, segments=1, parent=body)
    body.location = Matrix(matrix).to_translation()
    return body
